"""disk and clean: how much space is used, and how to get it back safely."""
from __future__ import annotations

import os
import shutil
from pathlib import Path

from . import core
from .core import Report, Stop, Workspace, gigabytes


def size(path: Path) -> int:
    """Bytes below a folder. Fast, because Windows returns sizes with the folder listing."""
    if path.is_file():
        return path.stat().st_size
    total, stack = 0, [str(path)]
    while stack:
        try:
            with os.scandir(stack.pop()) as entries:
                for e in entries:
                    if e.is_dir(follow_symlinks=False):
                        stack.append(e.path)
                    else:
                        total += e.stat(follow_symlinks=False).st_size
        except OSError:
            pass
    return total


def parts(path: Path) -> list[Path]:
    return list(path.iterdir()) if path.is_dir() else []


def total(path: Path) -> int:
    return sum(core.each(parts(path), size))


def builds(ws: Workspace) -> dict[str, Path]:
    """Every build folder of this workspace: the main one and one per task."""
    found = {"build": ws.main_root / "build"}
    for t in parts(ws.main_root / "tasks"):
        found[f"tasks/{t.name}/build"] = t / "build"
    return {n: p for n, p in found.items() if p.is_dir()}


def warnings(ws: Workspace, report: Report, sizes: dict[str, int]) -> None:
    limits = ws.storage()
    free = shutil.disk_usage(ws.main_root).free
    for name, used in sizes.items():
        gb, task = used / 1e9, name.startswith("tasks/")
        if task and gb > limits["task_warn"]:
            report.warn(name, f"{gb:.1f} GB, above the {limits['task_warn']} GB limit for a task", f"dev task remove {name.split('/')[1]}   when it is finished")
        elif not task and gb > limits["build_limit"]:
            report.warn(name, f"{gb:.1f} GB, above the {limits['build_limit']} GB limit", "dev clean debug --yes")
        elif not task and gb > limits["build_warn"]:
            report.warn(name, f"{gb:.1f} GB, above the {limits['build_warn']} GB warning level", "dev clean incremental --yes")
    if free / 1e9 < limits["min_free"]:
        report.warn("disk", f"only {free / 1e9:.0f} GB free, less than {limits['min_free']} GB", "dev disk")


def disk(ws: Workspace, options, report: Report) -> None:
    rows, data = [], {"repositories": {}, "generated": {}, "other": {}, "caches": {}}
    main = ws.main_root
    for repo in ws.present():
        git_dir = size(repo.path / ".git")
        files = total(repo.path) - git_dir
        data["repositories"][repo.name] = {"files": files, "history": git_dir}
        rows.append((repo.name, gigabytes(files), f"history {gigabytes(git_dir)}"))
    report.line("Source and documentation")
    core.table(report, rows, "  ")
    report.line("Generated files (safe to delete)")
    rows = []
    for name, path in builds(ws).items():
        data["generated"][name] = total(path)
        rows.append((name, gigabytes(data["generated"][name]), ", ".join(f"{p.name} {gigabytes(size(p))}" for p in sorted(profiles(path)))))
    core.table(report, rows or [("none", "", "")], "  ")
    known = {*ws.repos, "build", "tasks"}
    others = [p for p in parts(main) if p.is_dir() and p.name not in known and not p.name.startswith(".")]
    if others:
        report.line("Other folders here (not managed by dev, never deleted by it)")
        rows = []
        for p in others:
            data["other"][p.name] = total(p)
            biggest = sorted(((size(c), c.name) for c in parts(p) if c.is_dir()), reverse=True)[:3]
            rows.append((p.name, gigabytes(data["other"][p.name]), "largest: " + ", ".join(f"{n} {gigabytes(s)}" for s, n in biggest)))
        core.table(report, rows, "  ")
    if options.caches:
        home = Path.home()
        cargo_home = Path(os.environ.get("CARGO_HOME", home / ".cargo"))
        rustup_home = Path(os.environ.get("RUSTUP_HOME", home / ".rustup"))
        data["caches"] = {"cargo downloads (registry, git)": total(cargo_home / "registry") + total(cargo_home / "git"), "rust toolchains": total(rustup_home / "toolchains")}
        report.line("Shared with your other Rust projects (never touched by dev)")
        core.table(report, [(n, gigabytes(s)) for n, s in data["caches"].items()], "  ")
    usage = shutil.disk_usage(main)
    data["free"] = usage.free
    report.line(f"Free on this drive: {usage.free / 1e9:.0f} of {usage.total / 1e9:.0f} GB")
    report.data.update(data)
    warnings(ws, report, data["generated"])


def profiles(build: Path) -> list[Path]:
    cargo = build / "cargo"
    return [p for p in parts(cargo) if p.is_dir()] if cargo.is_dir() else []


def choices(ws: Workspace) -> dict[str, list[Path]]:
    cargo = ws.build / "cargo"
    dirs = profiles(ws.build)
    nested = [p for d in dirs for p in parts(d) if p.is_dir()]
    return {
        "incremental": [p for p in [*nested, *[c for n in nested for c in parts(n)]] if p.name == "incremental" and p.is_dir()],
        "debug": [cargo / "debug"],
        "release": [cargo / "release"],
        "wasm": [d for d in dirs if d.name.startswith("wasm32")],
        "logs": [ws.logs],
        "all": [ws.build],
    }


def clean(ws: Workspace, options, report: Report) -> None:
    offered = {n: [p for p in ps if p.exists()] for n, ps in choices(ws).items()}
    if not options.what:
        rows = [(f"dev clean {n} --yes", gigabytes(sum(core.each(ps, size)))) for n, ps in offered.items() if ps]
        report.data["choices"] = [r[0] for r in rows]
        report.line("Nothing deleted. Choices in this checkout:" if rows else "Nothing to clean in this checkout.")
        return core.table(report, rows, "  ")
    targets = offered[options.what]
    amount = sum(core.each(targets, size))
    report.data.update(bytes=amount, deleted=False)
    if not targets:
        return report.line(f"Nothing to delete for '{options.what}'.")
    if not options.yes:
        return report.line(f"Would delete {gigabytes(amount)}. Add --yes to do it.")
    for path in targets:
        remove_generated(ws, path)
    report.data["deleted"] = True
    report.line(f"Deleted {gigabytes(amount)}.")


def remove_generated(ws: Workspace, path: Path) -> None:
    """The only place that deletes build output. Refuses everything outside a build folder."""
    allowed = [b.resolve() for b in builds(ws).values()]
    path = path.resolve()
    if not any(path == b or b in path.parents for b in allowed):
        raise Stop(str(path), "refusing to delete something outside a build folder", "dev disk")
    try:
        shutil.rmtree(path)
    except OSError as e:
        raise Stop(core.relative(ws, path), f"could not delete everything: {e.strerror}", "close programs started from build/, then try again") from None
