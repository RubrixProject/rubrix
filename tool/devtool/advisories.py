"""deps --advisories: compares Cargo.lock with the public list of known vulnerabilities.

The complete list is downloaded and compared here, so nobody learns what we use.
"""
from __future__ import annotations

import json
import re
import time
import urllib.request
import zipfile
from pathlib import Path

from . import core
from .core import Repo, Report, Stop, Workspace
from .deps import locked

SOURCE = "https://osv-vulnerabilities.storage.googleapis.com/crates.io/all.zip"
DAY = 24 * 3600
LARGEST = 100_000_000  # it has 4 MB today


def examine(ws: Workspace, repos: list[Repo], report: Report) -> None:
    used: dict[str, dict[str, list[str]]] = {}
    for repo in repos:
        for (name, _), versions in locked(repo).items():
            for version in versions:
                used.setdefault(name, {}).setdefault(version, []).append(repo.name)
    known: dict[str, set] = {}
    count = 0
    # Entries of the Rust project first. Others repeat most of them with less about crates.
    for advisory in sorted(read(download(ws)), key=lambda a: not a["id"].startswith("RUSTSEC")):
        count += 1
        if advisory.get("withdrawn"):
            continue
        names = {advisory["id"], *advisory.get("aliases", [])}
        for affected in advisory.get("affected", []):
            crate = affected["package"]["name"]
            for version in used.get(crate, {}):
                seen = known.setdefault(f"{crate} {version}", set())
                if concerns(affected, version) and not seen & names:
                    seen |= names
                    tell(report, advisory, affected, crate, version, used[crate][version])
    if not any(known.values()):
        report.line(f"ok    no known problem in {sum(map(len, used.values()))} crates ({count} advisories compared)")


def tell(report: Report, advisory: dict, affected: dict, crate: str, version: str, repos: list[str]) -> None:
    kind = (affected.get("database_specific") or {}).get("informational")
    text = f"{version}, used in {', '.join(repos)}: {advisory.get('summary') or 'no summary'} ({advisory['id']})"
    details = f"read https://osv.dev/vulnerability/{advisory['id']}"
    if kind in ("unmaintained", "notice"):
        report.warn(crate, text, details)
    else:
        report.fail(crate, text, f"{details}, then update the version in workspace/deps.toml or Cargo.lock")


def download(ws: Workspace) -> Path:
    """The list, at most a day old."""
    path = ws.build / "advisories" / "crates.zip"
    if path.exists() and time.time() - path.stat().st_mtime < DAY:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    try:
        with urllib.request.urlopen(SOURCE, timeout=30) as answer:
            part.write_bytes(answer.read(LARGEST))
        with zipfile.ZipFile(part) as whole:
            whole.getinfo(whole.namelist()[0])
        part.replace(path)
    except (OSError, zipfile.BadZipFile, IndexError) as e:
        part.unlink(missing_ok=True)
        raise Stop("advisories", f"the list of known vulnerabilities could not be downloaded: {e}", "try again with a network", core.ENVIRONMENT) from None
    return path


def read(path: Path) -> list[dict]:
    with zipfile.ZipFile(path) as whole:
        return [json.loads(whole.read(n)) for n in whole.namelist() if n.endswith(".json")]


def concerns(affected: dict, version: str) -> bool:
    if version in affected.get("versions", []):
        return True
    return any(inside(r.get("events", []), version) for r in affected.get("ranges", []) if r.get("type") == "SEMVER")


def inside(events: list[dict], version: str) -> bool:
    """Events say in which version a problem came and went, oldest first."""
    here, hit = order(version), False
    for event in events:
        if "introduced" in event and here >= order(event["introduced"]):
            hit = True
        if "fixed" in event and here >= order(event["fixed"]):
            hit = False
        if "last_affected" in event and here > order(event["last_affected"]):
            hit = False
    return hit


def order(version: str) -> tuple:
    """Sorts as semantic versions do: 1.0.0-beta.2 < 1.0.0-beta.11 < 1.0.0."""
    core_part, _, early = version.split("+")[0].partition("-")
    numbers = [int(n) for n in re.findall(r"\d+", core_part)[:3]]
    parts = [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in early.split(".")] if early else []
    return (*numbers, *[0] * (3 - len(numbers)), not early, parts)
