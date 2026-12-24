"""lock: which revisions of the repositories are known to work together (workspace.lock)."""
from __future__ import annotations

from . import core
from .core import Report, Stop, Workspace, read_toml

HEADER = """# Revisions of the other repositories that work together with this revision of `workspace`.
# Written by `dev lock write`. Get them all at once with `dev task new <name> --at-lock`.
"""


def members(ws: Workspace) -> list:
    return [r for r in ws.present("active") if r.path.resolve() != ws.dir]


def read(ws: Workspace) -> dict[str, str]:
    path = ws.dir / "workspace.lock"
    return read_toml(path).get("revisions", {}) if path.exists() else {}


def lock(ws: Workspace, options, report: Report) -> None:
    if options.action == "check":
        return compare(ws, report)
    if ws.task:
        raise Stop("lock", "record revisions from the main checkout, after merging", f"cd {ws.main_root.name}", core.USAGE)
    found = {}
    for repo in members(ws):
        branch = core.git(repo.path, "rev-parse", "--abbrev-ref", "HEAD")
        if branch != ws.default_branch:
            raise Stop(repo.name, f"is on branch {branch}, but only {ws.default_branch} is recorded", f"merge it, or: git -C {repo.name} switch {ws.default_branch}")
        if core.git(repo.path, "status", "--porcelain"):
            raise Stop(repo.name, "has uncommitted changes", f"git -C {repo.name} status")
        found[repo.name] = core.git(repo.path, "rev-parse", "HEAD")
    text = HEADER + "\n[revisions]\n" + "".join(f'{n} = "{r}"\n' for n, r in found.items())
    (ws.dir / "workspace.lock").write_text(text, encoding="utf-8", newline="\n")
    report.data["revisions"] = found
    report.line(f"Recorded {len(found)} revisions in workspace/workspace.lock. Commit it in the workspace repository.")


def compare(ws: Workspace, report: Report) -> None:
    recorded = read(ws)
    if not recorded:
        return report.warn("lock", "no revisions are recorded yet", "dev lock write")
    different = {}
    for repo in members(ws):
        now = core.git(repo.path, "rev-parse", "--verify", "-q", "HEAD", check=False)
        then = recorded.get(repo.name)
        if not now:
            different[repo.name] = {"recorded": then, "now": None}
            report.line(f"{repo.name}: no commits yet")
            continue
        if now != then:
            different[repo.name] = {"recorded": then, "now": now}
            count = core.git(repo.path, "rev-list", "--count", f"{then}..HEAD", check=False) if then else ""
            report.line(f"{repo.name}: {count or 'unknown number of'} commits after the recorded revision")
    report.data["different"] = different
    if not different:
        report.line("ok    all repositories are at the recorded revisions")
