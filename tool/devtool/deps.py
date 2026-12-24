"""deps: borders between repositories, one version per dependency, allowed licences."""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import core
from .core import Repo, Report, Workspace, read_toml


def deps(ws: Workspace, options, report: Report) -> None:
    chosen = [r for r in ws.pick(options.repos, ("active",)) if r.kind == "rust"]
    examine(ws, chosen, report)
    if options.advisories:
        from . import advisories

        advisories.examine(ws, chosen, report)
    if not report.problems:
        report.line(f"ok    dependency rules hold in: {', '.join(r.name for r in chosen) or 'no Rust repositories'}")


def examine(ws: Workspace, repos: list[Repo], report: Report) -> None:
    repos = [r for r in repos if r.kind == "rust"]
    order(ws, report)
    catalogue = read_toml(ws.dir / "deps.toml")
    policy = catalogue.pop("policy")
    conventions = read_toml(ws.dir / "templates" / "rust" / "Cargo.toml")
    for repo in repos:
        manifest = read_toml(repo.path / "Cargo.toml").get("workspace", {})
        shared_settings(repo, manifest, conventions["workspace"], report)
        approved(ws, repo, manifest.get("dependencies", {}), catalogue, report)
        for toml in sorted(repo.path.rglob("Cargo.toml")):
            if toml.parent != repo.path:
                member(ws, repo, toml, report)
        licences(repo, policy, report)
    same_versions(repos, report)


def order(ws: Workspace, report: Report) -> None:
    """depends_on must not form a circle."""
    done: list = []

    def visit(name: str, trail: tuple) -> None:
        if name in trail:
            report.fail("workspace.toml", f"repositories depend on each other in a circle: {' -> '.join((*trail, name))}", "remove one depends_on entry")
        elif name not in done:
            for other in ws.repos[name].depends_on:
                visit(other, (*trail, name))
            done.append(name)

    for name in ws.repos:
        visit(name, ())


def shared_settings(repo: Repo, manifest: dict, wanted: dict, report: Report) -> None:
    for key in ("resolver", "package", "lints"):
        if manifest.get(key) != wanted[key]:
            report.fail(f"{repo.name}/Cargo.toml", f"[workspace.{key}] differs from the shared settings" if key != "resolver" else "resolver differs from the shared settings", "copy it from workspace/templates/rust/Cargo.toml")


def approved(ws: Workspace, repo: Repo, listed: dict, catalogue: dict, report: Report) -> None:
    for name, spec in listed.items():
        spec = {"version": spec} if isinstance(spec, str) else spec
        where = f"{repo.name}/Cargo.toml"
        if "path" in spec:
            goal = (repo.path / spec["path"]).resolve()
            if Path(spec["path"]).is_absolute():
                report.fail(where, f"{name}: absolute path", "use a relative path such as ../contracts/crates/<name>")
            elif repo.path.resolve() not in goal.parents:
                owner = next((r for r in ws.repos.values() if r.path.resolve() in goal.parents), None)
                if owner is None or owner.name not in repo.depends_on:
                    report.fail(where, f"{name}: {repo.name} may not depend on {owner.name if owner else goal}", f"allowed: {', '.join(repo.depends_on) or 'nothing'}. The rule is in workspace.toml")
                if "version" not in spec:
                    report.fail(where, f"{name}: a dependency on another repository needs a version next to the path", f'{name} = {{ path = "{spec["path"]}", version = "0.1.0" }}')
            continue
        entry = catalogue.get(spec.get("package", name))
        if entry is None:
            report.fail(where, f"{name} is not in the shared list of dependencies", "add it to workspace/deps.toml first, with a reason")
        elif spec.get("version") != entry["version"]:
            report.fail(where, f"{name} {spec.get('version')} differs from the approved {entry['version']}", "change it here, or change workspace/deps.toml and every repository together")
        elif not entry["version"].startswith("="):
            report.fail("workspace/deps.toml", f"{name} is in use, so it needs an exact version", f'version = "={entry["version"]}..."')


def member(ws: Workspace, repo: Repo, toml: Path, report: Report) -> None:
    """Crates take versions, lints and paths from the root manifest, so there is one place to look."""
    manifest, where = read_toml(toml), f"{repo.name}/{toml.relative_to(repo.path).as_posix()}"
    if "package" not in manifest:
        return
    if manifest.get("lints", {}).get("workspace") is not True:
        report.fail(where, "does not use the shared lints", "add [lints] workspace = true")
    if manifest["package"].get("publish") != {"workspace": True} and manifest["package"].get("publish") is not False:
        report.fail(where, "could be published by accident", "add publish.workspace = true to [package]")
    tables = [manifest, *manifest.get("target", {}).values()]
    for table in tables:
        for kind in ("dependencies", "dev-dependencies", "build-dependencies"):
            for name, spec in table.get(kind, {}).items():
                if not (isinstance(spec, dict) and spec.get("workspace")):
                    report.fail(where, f"{name} is declared here instead of in the repository's root Cargo.toml", f"use {name}.workspace = true")


def locked(repo: Repo) -> dict[tuple, set]:
    """(crate, compatible release line) -> versions in Cargo.lock, for crates from a registry."""
    path = repo.path / "Cargo.lock"
    found: dict[tuple, set] = {}
    for p in read_toml(path).get("package", []) if path.exists() else []:
        if p.get("source"):
            major, minor, patch = re.match(r"(\d+)\.(\d+)\.(\d+)", p["version"]).groups()
            found.setdefault((p["name"], major if major != "0" else f"0.{minor}" if minor != "0" else f"0.0.{patch}"), set()).add(p["version"])
    return found


def same_versions(repos: list[Repo], report: Report) -> None:
    """Different versions compile twice and use twice the space."""
    seen: dict[tuple, dict[str, list]] = {}
    for repo in repos:
        for key, versions in locked(repo).items():
            for v in versions:
                seen.setdefault(key, {}).setdefault(v, []).append(repo.name)
    for (name, _), versions in sorted(seen.items()):
        if len(versions) > 1:
            newest = max(versions, key=lambda v: [int(x) for x in re.findall(r"\d+", v)[:3]])
            behind = sorted({r for v, rs in versions.items() if v != newest for r in rs})
            report.warn("Cargo.lock", f"{name} has versions {', '.join(sorted(versions))}, so it is compiled more than once", f"in {', '.join(behind)}: cargo update -p {name} --precise {newest}")


def licences(repo: Repo, policy: dict, report: Report) -> None:
    if not locked(repo):
        return
    done = core.run(["cargo", "metadata", "--offline", "--locked", "--format-version", "1"], cwd=repo.path)
    if done.returncode:
        return report.warn(repo.name, "could not read the licences of the dependencies without a network", f"cd {repo.name}; cargo fetch")
    allowed = set(policy["allowed_licences"])
    for p in json.loads(done.stdout)["packages"]:
        if p.get("source") and not acceptable(p.get("license") or "", allowed):
            report.fail(repo.name, f"{p['name']} {p['version']} has the licence '{p.get('license') or 'not stated'}'", "choose another crate, or extend the policy in workspace/deps.toml with a reason")


def acceptable(expression: str, allowed: set) -> bool:
    """Good enough for real crate licences: OR needs one allowed side, AND needs both."""
    text = expression.replace("/", " OR ").strip()
    tokens = re.findall(r"\(|\)|[^\s()]+(?: WITH [^\s()]+)?", text)

    def either(i: int) -> tuple[bool, int]:
        value, i = both(i)
        while i < len(tokens) and tokens[i] == "OR":
            other, i = both(i + 1)
            value = value or other
        return value, i

    def both(i: int) -> tuple[bool, int]:
        value, i = one(i)
        while i < len(tokens) and tokens[i] == "AND":
            other, i = one(i + 1)
            value = value and other
        return value, i

    def one(i: int) -> tuple[bool, int]:
        if i >= len(tokens):
            return False, i
        if tokens[i] == "(":
            value, i = either(i + 1)
            return value, i + 1
        return tokens[i] in allowed, i + 1

    return either(0)[0]
