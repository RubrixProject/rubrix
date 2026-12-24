"""check, test, build, fmt and verify: works out what changed and runs only that."""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

from . import core, hygiene
from .core import Repo, Report, Stop, Workspace

# A change in one of these files can affect every crate of the repository.
REPO_WIDE = {"Cargo.toml", "Cargo.lock", "rust-toolchain.toml", "clippy.toml", "rustfmt.toml", "deps.toml"}
NO_CODE = (".md", ".txt")


@dataclass
class Crate:
    name: str
    repo: str
    dir: Path
    targets: list = field(default_factory=list)  # extra compile targets, from [package.metadata.dev]
    uses: list = field(default_factory=list)  # folders of crates it depends on through a path

    @property
    def id(self) -> str:
        return f"{self.repo}/{self.name}"


def crates(repo: Repo) -> list[Crate]:
    if repo.kind != "rust" or not (repo.path / "Cargo.toml").exists():
        return []
    done = core.run(["cargo", "metadata", "--no-deps", "--offline", "--format-version", "1"], cwd=repo.path)
    if done.returncode:
        raise Stop(repo.name, f"cargo cannot read this repository: {done.stderr.strip()[-500:]}", f"cd {repo.name}; cargo metadata --no-deps", core.ENVIRONMENT if "toolchain" in done.stderr else core.FAILED)
    found = []
    for p in json.loads(done.stdout)["packages"]:
        extra = ((p.get("metadata") or {}).get("dev") or {}).get("targets", [])
        uses = [Path(d["path"]).resolve() for d in p["dependencies"] if d.get("path")]
        found.append(Crate(p["name"], repo.name, Path(p["manifest_path"]).resolve().parent, extra, uses))
    return found


def changed_files(ws: Workspace, repo: Repo, base: str = "") -> list[str]:
    """Files that differ from the main branch: committed on this branch, uncommitted, and new ones."""
    if core.run(["git", "-C", repo.path, "rev-parse", "--verify", "-q", "HEAD"]).returncode:
        start = ""  # no commit yet: every file counts
    elif base:
        start = core.git(repo.path, "rev-parse", "--verify", f"{base}^{{commit}}")
    else:
        start = core.git(repo.path, "merge-base", ws.default_branch, "HEAD", check=False) or "HEAD"
    listed = core.git(repo.path, "diff", "--name-only", "-z", start) if start else core.git(repo.path, "ls-files", "-z")
    new = core.git(repo.path, "ls-files", "-o", "--exclude-standard", "-z")
    return sorted({f for f in (listed + "\0" + new).split("\0") if f})


def touched(repo: Repo, all_crates: list[Crate], files: list[str]) -> list[Crate]:
    code = [f for f in files if not f.endswith(NO_CODE)]
    if any(f in REPO_WIDE or f.startswith(".cargo/") for f in code):
        return all_crates
    found = {}
    for f in code:
        path = repo.path.resolve() / f
        owners = [c for c in all_crates if c.dir in path.parents]
        if owners:
            owner = max(owners, key=lambda c: len(c.dir.parts))
            found[owner.name] = owner
    return list(found.values())


def with_users(start: list[Crate], pool: list[Crate]) -> list[Crate]:
    """The given crates and everything in `pool` that uses them, directly or not."""
    result = {c.id: c for c in start}
    grew = True
    while grew:
        dirs = {c.dir for c in result.values()}
        more = [c for c in pool if c.id not in result and any(d in dirs for d in c.uses)]
        result.update({c.id: c for c in more})
        grew = bool(more)
    return list(result.values())


def plan(ws: Workspace, options, report: Report) -> dict[str, dict]:
    """For every repository: the changed files and the crates to look at."""
    chosen = ws.pick(options.repos)
    everywhere = [r for r in ws.present("active") if r.kind == "rust"]
    # Reading all repositories costs little, and tells us who else uses a changed crate.
    known = dict(zip([r.name for r in everywhere], core.each(everywhere, crates)))
    pool = [c for cs in known.values() for c in cs]
    result = {}
    for repo in chosen:
        files = [] if options.all else changed_files(ws, repo, options.base)
        own = known.get(repo.name, [])
        first = own if options.all else touched(repo, own, files)
        inside = with_users(first, own)
        outside = [c for c in with_users(inside, pool) if c.repo != repo.name]
        result[repo.name] = {"repo": repo, "files": files, "crates": inside, "has_crates": bool(own), "users": outside}
    outside = {c.id: c for r in result.values() for c in r["users"] if c.repo not in result or c not in result[c.repo]["crates"]}
    if options.dependents:
        for c in outside.values():
            entry = result.setdefault(c.repo, {"repo": ws.repos[c.repo], "files": [], "crates": [], "has_crates": True, "users": []})
            entry["crates"].append(c)
    elif outside:
        report.line(f"note  other repositories use what changed: {', '.join(sorted(outside))}. Add --dependents before you commit an interface change")
    report.data["plan"] = {n: {"changed_files": len(r["files"]), "crates": [c.name for c in r["crates"]]} for n, r in result.items()}
    report.data["other_users"] = sorted(outside)
    return result


def packages(found: list[Crate]) -> list[str]:
    return [a for c in found for a in ("-p", c.name)]


def by_target(found: list[Crate]) -> dict[str, list[Crate]]:
    result: dict[str, list[Crate]] = {}
    for c in found:
        for t in c.targets:
            result.setdefault(t, []).append(c)
    return result


def lint(ws: Workspace, report: Report, repo: Repo, found: list[Crate], locked: bool = False) -> None:
    if not found:
        return
    lock = ["--locked"] if locked else []
    env = {"CARGO_BUILD_WARNINGS": "deny"}  # unlike -D warnings, this does not force rebuilds
    good = core.step(ws, report, repo.name, "format", ["cargo", "fmt", "--check", *packages(found)], repo.path)
    good = core.step(ws, report, repo.name, "clippy", ["cargo", "clippy", *lock, "--all-targets", *packages(found)], repo.path, env) and good
    for target, some in by_target(found).items():
        if good:
            core.step(ws, report, repo.name, f"clippy {target}", ["cargo", "clippy", *lock, "--target", target, *packages(some)], repo.path, env)


def run_tests(ws: Workspace, report: Report, repo: Repo, found: list[Crate], suite: str | None, timeout: int, locked: bool = False) -> bool:
    """True when this repository has tests that were started."""
    if repo.kind == "python" and (repo.path / "tests").is_dir():
        if suite:
            return False
        # Every test file is a program of its own, so they run at the same time.
        files = sorted((repo.path / "tests").glob("test_*.py"))
        core.each(files, lambda f: core.step(ws, report, repo.name, f.stem.replace("_", " "), [sys.executable, "-B", f.relative_to(repo.path)], repo.path, timeout=timeout))
        return bool(files)
    if not found:
        return False
    chosen = ["--", "--ignored", f"{suite}::"] if suite else []
    core.step(ws, report, repo.name, f"{suite} tests" if suite else "tests", ["cargo", "test", *(["--locked"] if locked else []), *packages(found), *chosen], repo.path, timeout=timeout)
    return True


def check(ws: Workspace, options, report: Report) -> None:
    from . import deps

    planned = plan(ws, options, report)
    if options.plan:
        return show(planned, report)
    if options.all or any(f.endswith(("Cargo.toml", "Cargo.lock", "deps.toml", "workspace.toml")) for e in planned.values() for f in e["files"]):
        deps.examine(ws, ws.present("active"), report)
    for name, entry in planned.items():
        repo, before = entry["repo"], len(report.problems)
        count = hygiene.check_repo(ws, repo, report)
        if repo.kind == "python":
            hygiene.compile_python(repo, report)
        lint(ws, report, repo, entry["crates"])
        if entry["crates"] or len(report.problems) > before:
            continue
        reason = "" if repo.kind != "rust" else "no crates exist yet, so nothing was compiled" if not entry["has_crates"] else "no code changed, so nothing was compiled"
        report.line(f"ok    {name}: {count} files" + (f". Note: {reason}" if reason else ""))


def test(ws: Workspace, options, report: Report) -> None:
    planned = plan(ws, options, report)
    if options.plan:
        return show(planned, report)
    ran = False
    for name, entry in planned.items():
        python_changed = entry["repo"].kind == "python" and (options.all or any(f.endswith((".py", ".toml")) or "templates/" in f for f in entry["files"]))
        if entry["crates"] or python_changed:
            ran = run_tests(ws, report, entry["repo"], entry["crates"], options.suite, options.timeout) or ran
    if not ran and not report.problems:
        rust = [e for e in planned.values() if e["repo"].kind == "rust"]
        if rust and not any(e["has_crates"] for e in rust):
            report.fail("test", "nothing was tested: no crates exist here yet", "", core.NOTHING)
        else:
            report.fail("test", "nothing was tested: no code changed", "dev test --all", core.NOTHING)


def show(planned: dict, report: Report) -> None:
    for name, entry in planned.items():
        report.line(f"{name}: {len(entry['files'])} changed files, crates: {', '.join(c.name for c in entry['crates']) or 'none'}")


def build(ws: Workspace, options, report: Report) -> None:
    built = False
    for repo in ws.pick(options.repos):
        found = [c for c in crates(repo) if not options.package or c.name in options.package]
        profile = ["--release"] if options.release else []
        if found:
            built = True
            core.step(ws, report, repo.name, "build", ["cargo", "build", *profile, *packages(found)], repo.path)
            for target, some in by_target(found).items():
                core.step(ws, report, repo.name, f"build {target}", ["cargo", "build", *profile, "--target", target, *packages(some)], repo.path)
    if not built:
        report.fail("build", "nothing to build: no matching crates exist", "dev repos", core.NOTHING)


def fmt(ws: Workspace, options, report: Report) -> None:
    done = [core.step(ws, report, r.name, "format", ["cargo", "fmt", "--all"], r.path) for r in ws.pick(options.repos) if crates(r)]
    if not done:
        report.fail("fmt", "nothing to format: no crates exist here", "dev repos", core.NOTHING)


def verify(ws: Workspace, options, report: Report) -> None:
    """Everything, on purpose slow. For milestones and releases, not for daily work."""
    from . import advisories, deps, lock, setup

    setup.structure(ws, report)
    # The license audit and the engine's graph tests run offline for all
    # targets. A host build alone only downloads the host's dependencies.
    for repo in ws.present("active"):
        if repo.kind == "rust" and (repo.path / "Cargo.lock").is_file():
            if not core.step(ws, report, repo.name, "fetch locked dependencies",
                             ["cargo", "fetch", "--locked"], repo.path, timeout=600):
                return
    deps.examine(ws, ws.present("active"), report)
    try:
        advisories.examine(ws, [r for r in ws.present("active") if r.kind == "rust"], report)
    except core.Stop as s:
        report.warn(s.subject, s.cause, s.next_step)  # everything else works without a network
    for repo in ws.present():
        before = len(report.problems)
        count = hygiene.check_repo(ws, repo, report)
        if len(report.problems) == before:
            report.line(f"ok    {repo.name}: {count} files")
        if repo.kind == "python":
            hygiene.compile_python(repo, report)
        found = crates(repo)
        lint(ws, report, repo, found, locked=True)
        run_tests(ws, report, repo, found, None, 1800, locked=True)
    lock.compare(ws, report)
