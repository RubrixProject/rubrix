"""task: a second, complete checkout for work that runs in parallel.

tasks/<name>/ has the same shape as the main folder, so relative paths, AGENTS.md and `dev` work
the same way. It gets its own build folder, because Cargo confuses two checkouts of one
repository that share one (D-0022).
"""
from __future__ import annotations

import json
import re

from . import core, disk, lock, setup
from .core import Report, Stop, Workspace


def task(ws: Workspace, options, report: Report) -> None:
    if ws.task:
        raise Stop("task", f"you are inside task {ws.task['name']}", "run this from the main checkout", core.USAGE)
    {"list": show, "new": new, "remove": remove}[options.action](ws, options, report)


def existing(ws: Workspace) -> list[dict]:
    return [json.loads(f.read_text(encoding="utf-8")) for f in sorted((ws.root / "tasks").glob("*/task.json"))]


def show(ws: Workspace, options, report: Report) -> None:
    tasks = existing(ws)
    report.data["tasks"] = tasks
    if not tasks:
        return report.line("No task checkouts. Create one: dev task new <name> --repos engine")
    rows = [("task", "changes", "ports from", "generated files")]
    for t in tasks:
        base = ws.manifest["ports"]["base"] + ws.manifest["ports"]["per_checkout"] * t["slot"]
        rows.append((t["name"], ", ".join(t["repos"]) or "nothing", base, core.gigabytes(disk.total(ws.root / "tasks" / t["name"] / "build"))))
    core.table(report, rows)


def new(ws: Workspace, options, report: Report) -> None:
    name = options.name
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,30}", name):
        raise Stop("task", "a task needs a short name of small letters, digits and hyphens", "dev task new lod-culling --repos engine", core.USAGE)
    folder = ws.root / "tasks" / name
    if folder.exists():
        raise Stop(name, "a task with this name exists", "dev task list", core.USAGE)
    writable = [ws.named(n).name for n in options.repos.split(",") if n]
    locked = lock.read(ws) if options.at_lock else {}
    if options.at_lock and not locked:
        raise Stop("lock", "no revisions are recorded yet", "dev lock write")
    if not writable and not options.at_lock:
        raise Stop("task", "name the repositories you will change", f"dev task new {name} --repos engine,contracts", core.USAGE)
    slots = {t["slot"] for t in existing(ws)}
    info = {"name": name, "slot": next(i for i in range(1, 1000) if i not in slots), "repos": writable}
    folder.mkdir(parents=True)
    for repo in ws.present("active"):
        start = locked.get(repo.name) or ws.default_branch
        branch = ["-b", name] if repo.name in writable else ["--detach"]
        core.git(repo.path, "worktree", "add", "-q", *branch, str(folder / repo.name), start)
    (folder / "task.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    inside = Workspace(folder / ws.dir.name)
    setup.install_root(inside, core.Report(as_json=True))
    report.data["task"] = {**info, "folder": core.relative(ws, folder), "port_base": inside.port_base()}
    report.line(f"Created tasks/{name}. Start the session there, or in tasks/{name}/{(writable or ['workspace'])[0]}.")
    report.line(f"  branch '{name}' in: {', '.join(writable) or 'none'}. The other repositories are for reading.")
    report.line(f"  ports from {inside.port_base()}. Uncommitted work in the main checkout is not included.")


def remove(ws: Workspace, options, report: Report) -> None:
    folder = ws.root / "tasks" / options.name
    if not options.name or not (folder / "task.json").exists():
        raise Stop(options.name or "task", "no task with this name", "dev task list", core.USAGE)
    info = json.loads((folder / "task.json").read_text(encoding="utf-8"))
    repos = [r for r in ws.present("active") if (folder / r.name / ".git").exists()]
    if not options.discard:
        for repo in repos:
            copy = folder / repo.name
            if core.git(copy, "status", "--porcelain"):
                raise Stop(f"{options.name}/{repo.name}", "has uncommitted changes", "commit them, or add --discard to throw them away")
            if core.run(["git", "-C", copy, "merge-base", "--is-ancestor", "HEAD", ws.default_branch]).returncode:
                raise Stop(f"{options.name}/{repo.name}", f"has commits that are not in {ws.default_branch}", f"git -C {repo.name} merge {options.name}   or add --discard")
        extra = [p.name for p in folder.iterdir() if p.name not in {*ws.repos, "build", "task.json", ".cargo", *(f.name for f in setup.root_files(ws))}]
        if extra:
            raise Stop(options.name, f"holds files that no tool created: {', '.join(extra)}", "move them, or add --discard")
    if (folder / "build").exists():
        disk.remove_generated(ws, folder / "build")
    for repo in repos:
        core.git(repo.path, "worktree", "remove", "--force", str(folder / repo.name))
        if repo.name in info["repos"]:
            core.git(repo.path, "branch", "-D" if options.discard else "-d", options.name, check=False)
    disk.shutil.rmtree(folder, ignore_errors=True)
    if folder.exists():
        raise Stop(options.name, "some files are still open", f"close programs that use tasks/{options.name}, then delete the folder")
    report.line(f"Removed task {options.name}.")
