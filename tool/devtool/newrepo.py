"""repo new: turns a repository that is planned in workspace.toml into a real one."""
from __future__ import annotations

import re

from . import core, setup
from .core import Report, Stop, Workspace


def repo(ws: Workspace, options, report: Report) -> None:
    entry = ws.repos.get(options.name)
    if entry is None:
        raise Stop(options.name, "describe the repository in workspace.toml first, with state = \"planned\"", "read workspace/handbook/repositories.md", core.USAGE)
    if entry.path.exists():
        raise Stop(options.name, "this folder exists already", "dev repos", core.USAGE)
    if ws.task:
        raise Stop(options.name, "create repositories from the main checkout", "", core.USAGE)
    entry.path.mkdir()
    core.git(entry.path, "init", "-q", "-b", ws.default_branch)
    for source in (ws.dir / "templates" / "seed", *([ws.dir / "templates" / "rust"] if entry.kind == "rust" else [])):
        for path in (p for p in source.rglob("*") if p.is_file()):
            goal = entry.path / path.relative_to(source)
            goal.parent.mkdir(parents=True, exist_ok=True)
            goal.write_text(setup.fill(path.read_text(encoding="utf-8"), ws, entry), encoding="utf-8", newline="\n")
    manifest = ws.dir / "workspace.toml"
    text = manifest.read_text(encoding="utf-8")
    changed = re.sub(rf'(\[repos\.{re.escape(options.name)}\]\nstate = )"planned"', r'\1"active"', text)
    manifest.write_text(changed, encoding="utf-8", newline="\n")
    entry.state = "active"
    setup.install_managed(ws, core.Report(as_json=True))
    setup.configure_git(ws, entry, core.Report(as_json=True), False)
    report.line(f"Created {options.name}/ and marked it active. Nothing is committed yet.")
    report.line(f"  1. Move its design notes from workspace/handbook/planned/{options.name}.md to {options.name}/docs/, if there are any")
    report.line("  2. Fill in README.md, AGENTS.md and STATUS.md, and add it to handbook/README.md")
    report.line(f"  3. dev check {options.name}, then commit in {options.name} and in workspace")
