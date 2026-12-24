"""status and repos: where things stand."""
from __future__ import annotations

import re

from . import cargo, core
from .core import Report, Workspace


def git_state(ws: Workspace, repo) -> dict:
    lines = core.git(repo.path, "status", "--porcelain=v2", "--branch").splitlines()
    head = {l.split(" ", 2)[1]: l.split(" ", 2)[2] for l in lines if l.startswith("# branch.")}
    branch, oid = head.get("branch.head", "?"), head.get("branch.oid", "")
    ahead = behind = 0
    if branch != ws.default_branch and oid != "(initial)":
        counts = core.git(repo.path, "rev-list", "--left-right", "--count", f"{ws.default_branch}...HEAD", check=False).split()
        behind, ahead = map(int, counts) if len(counts) == 2 else (0, 0)
    subject = "" if oid == "(initial)" else core.git(repo.path, "log", "-1", "--format=%s")
    return {"name": repo.name, "branch": branch, "commit": oid[:10], "uncommitted": sum(not l.startswith("#") for l in lines), "ahead_of_main": ahead, "behind_main": behind, "last_commit": subject}


def status(ws: Workspace, options, report: Report) -> None:
    text = (ws.dir / "handbook" / "status.md").read_text(encoding="utf-8")
    phase = re.search(r"^\*\*Active phase:\*\* (.+)$", text, re.M)
    report.data["phase"] = phase.group(1) if phase else "unknown"
    report.data["task"] = ws.task
    report.line(f"Active: {report.data['phase']}")
    if ws.task:
        report.line(f"Task checkout: {ws.task['name']}, changes allowed in {', '.join(ws.task['repos'])}, ports from {ws.port_base()}")
    states = core.each(ws.present(), lambda r: git_state(ws, r))
    report.data["repos"] = states
    rows = [("repository", "branch", "uncommitted", "against main", "last commit")]
    for s in states:
        branch = f"at {s['commit']}" if s["branch"] == "(detached)" else s["branch"]
        rows.append((s["name"], branch, s["uncommitted"] or "-", f"+{s['ahead_of_main']} -{s['behind_main']}" if s["ahead_of_main"] or s["behind_main"] else "-", s["last_commit"][:60]))
    core.table(report, rows)
    for repo in ws.repos.values():
        if repo.state == "active" and not repo.exists:
            report.fail(repo.name, "missing from this checkout", "dev bootstrap", core.ENVIRONMENT)


def repos(ws: Workspace, options, report: Report) -> None:
    listed = []
    for repo in ws.repos.values():
        found = [c.name for c in cargo.crates(repo)] if repo.exists else []
        listed.append({"name": repo.name, "state": repo.state, "exists": repo.exists, "purpose": repo.purpose, "licence": repo.licence, "depends_on": repo.depends_on, "crates": found, "starts": repo.starts})
        state = {"active": "", "local": " (local only, never uploaded)", "planned": f" (planned: {repo.starts})"}[repo.state]
        report.line(f"{repo.name}{state}\n    {repo.purpose}\n    uses: {', '.join(repo.depends_on) or 'nothing'}" + (f"\n    crates: {', '.join(found)}" if found else ""))
    report.data["repos"] = listed
