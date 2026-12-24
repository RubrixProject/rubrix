"""bootstrap and doctor: set up a checkout, and find out what is wrong with one."""
from __future__ import annotations

import os
import re
import shutil
from pathlib import Path

from . import core, disk
from .core import Report, Repo, Stop, Workspace

GIT_SETTINGS = {"core.hooksPath": "../workspace/hooks", "core.autocrlf": "false", "core.longpaths": "true"}


# ---- Files that exist once here and are copied to where tools expect them ----

def root_files(ws: Workspace) -> list[Path]:
    return [p for p in (ws.dir / "root").rglob("*") if p.is_file()]


def managed_files(ws: Workspace, repo: Repo) -> dict[str, str]:
    """Files that are the same in every repository, with their content."""
    sources = [ws.dir / "templates" / "managed"] + ([ws.dir / "templates" / "managed-rust"] if repo.kind == "rust" else [])
    found = {}
    for source in sources:
        for path in sorted(p for p in source.rglob("*") if p.is_file()):
            found[path.relative_to(source).as_posix()] = fill(path.read_text(encoding="utf-8"), ws, repo)
    return found


def fill(text: str, ws: Workspace, repo: Repo) -> str:
    tools = ws.manifest["toolchain"]
    values = {"name": repo.name, "purpose": repo.purpose, "licence": repo.licence, "rust": tools["rust"], "components": ", ".join(f'"{c}"' for c in tools["components"]),
              "rust_minor": ".".join(tools["rust"].split(".")[:2]), "uses": ", ".join(repo.depends_on) or "no other repository"}
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], text)


def install_root(ws: Workspace, report: Report, only_check: bool = False) -> None:
    for source in root_files(ws):
        name = source.relative_to(ws.dir / "root")
        put(ws.root / name, source.read_text(encoding="utf-8"), name.as_posix(), f"workspace/root/{name.as_posix()}", report, only_check)


def install_managed(ws: Workspace, report: Report, only_check: bool = False) -> None:
    for repo in ws.present("active"):
        if not ws.task or repo.name in ws.task["repos"]:
            for name, text in managed_files(ws, repo).items():
                put(repo.path / name, text, f"{repo.name}/{name}", "workspace/templates", report, only_check)


def put(path: Path, text: str, name: str, origin: str, report: Report, only_check: bool) -> None:
    newline = "\r\n" if path.suffix == ".cmd" else "\n"
    wanted = text.replace("\r\n", "\n").replace("\n", newline).encode()
    if path.exists() and path.read_bytes() == wanted:
        return
    if only_check:
        return report.fail(name, "missing" if not path.exists() else f"differs from its source in {origin}", "edit the source, then: dev bootstrap")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(wanted)
    if wanted.startswith(b"#!"):
        path.chmod(0o755)
    report.line(f"wrote {name}")


# ---- bootstrap ----

def bootstrap(ws: Workspace, options, report: Report) -> None:
    if not options.check:
        clone_missing(ws, report)
    install_root(ws, report, options.check)
    install_managed(ws, report, options.check)
    for repo in ws.present():
        configure_git(ws, repo, report, options.check)
    toolchain(ws, report, options.install and not options.check)
    if report.code == core.OK:
        report.line("ok    this checkout is set up. Next: dev doctor")


def clone_missing(ws: Workspace, report: Report) -> None:
    missing = [r for r in ws.repos.values() if r.state == "active" and not r.exists]
    if not missing:
        return
    org = ws.manifest["github"].get("org")
    if not org:
        raise Stop(missing[0].name, "missing, and workspace.toml names no GitHub organisation to clone it from", "copy the repository here, or fill in [github] org", core.ENVIRONMENT)
    for repo in missing:
        core.run(["git", "clone", "-q", f"{ws.manifest['github']['base_url']}/{org}/{repo.name}", repo.path], check=True)
        report.line(f"cloned {repo.name}")


def configure_git(ws: Workspace, repo: Repo, report: Report, only_check: bool) -> None:
    wanted = dict(GIT_SETTINGS)
    if ws.local.get("commit_email"):
        wanted["user.email"] = ws.local["commit_email"]
    current = dict(l.split("=", 1) for l in core.git(repo.path, "config", "--local", "--list").splitlines() if "=" in l)
    for key, value in wanted.items():
        if current.get(key.lower()) != value:
            if only_check:
                report.fail(repo.name, f"Git setting {key} is not {'your configured address' if key == 'user.email' else value}", "dev bootstrap")
            else:
                core.git(repo.path, "config", "--local", key, value)
                report.line(f"set {key} in {repo.name}")


def toolchain(ws: Workspace, report: Report, install: bool) -> None:
    wanted = ws.manifest["toolchain"]
    command = ["rustup", "toolchain", "install", wanted["rust"], "--profile", "minimal", "--no-self-update", *[a for c in wanted["components"] for a in ("-c", c)], *[a for t in wanted["targets"] for a in ("-t", t)]]
    if install:
        core.step(ws, report, "toolchain", "install", command, ws.dir)
    root = core.run(["rustc", f"+{wanted['rust']}", "--print", "sysroot"], env={"RUSTUP_AUTO_INSTALL": "0"})
    if root.returncode:
        return report.fail("toolchain", f"Rust {wanted['rust']} is not installed", "dev bootstrap --install", core.ENVIRONMENT)
    sysroot = Path(root.stdout.strip())
    for tool in ("rustfmt", "cargo-clippy"):
        if not any((sysroot / "bin").glob(f"{tool}*")):
            report.fail("toolchain", f"{tool} is missing", "dev bootstrap --install", core.ENVIRONMENT)
    for target in wanted["targets"]:
        if not (sysroot / "lib" / "rustlib" / target / "lib").exists():
            report.warn("toolchain", f"the compile target {target} is missing. Game modules need it", "dev bootstrap --install   (downloads it through rustup)")


# ---- doctor ----

def doctor(ws: Workspace, options, report: Report) -> None:
    before = len(report.problems)
    toolchain(ws, report, False)
    linker(report)
    structure(ws, report)
    install_root(ws, report, only_check=True)
    install_managed(ws, report, only_check=True)
    for repo in ws.present():
        configure_git(ws, repo, report, only_check=True)
    addresses(ws, report)
    disk.warnings(ws, report, {n: disk.total(p) for n, p in disk.builds(ws).items()})
    found = len(report.problems) - before
    if not found:
        report.line("ok    tools, layout, shared files, Git settings and storage look right")
    elif report.code == core.OK:
        report.line(f"ok    usable, with {found} warning{'s' if found > 1 else ''}")


def linker(report: Report) -> None:
    if core.WINDOWS:
        finder = Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
        found = finder.exists() and core.run([finder, "-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationPath"]).stdout.strip()
        if not found:
            report.fail("linker", "the Visual Studio C++ build tools were not found", "install 'Build Tools for Visual Studio' with the C++ workload", core.ENVIRONMENT)
    elif not shutil.which("cc"):
        report.fail("linker", "no C compiler found", "install gcc or clang", core.ENVIRONMENT)


def structure(ws: Workspace, report: Report) -> None:
    """Every repository stands alone, and nothing is tracked twice."""
    if (ws.root / ".git").exists():
        report.fail("layout", "the folder that holds the repositories must not be a repository itself", f"look at {ws.root.name}/.git before removing anything")
    for repo in ws.repos.values():
        if repo.state == "planned":
            if repo.path.exists():
                report.fail(repo.name, "exists, but workspace.toml still calls it planned", "set its state to active")
        elif not repo.exists:
            if repo.state == "active":  # a local one exists on one computer only
                report.fail(repo.name, "missing from this checkout", "dev bootstrap", core.ENVIRONMENT)
        else:
            top = Path(core.git(repo.path, "rev-parse", "--show-toplevel")).resolve()
            if top != repo.path.resolve():
                report.fail(repo.name, "is tracked by a repository around it", f"git -C {repo.name} rev-parse --show-toplevel")
            for inner in repo.path.glob("*/**/.git"):
                report.fail(repo.name, f"holds another repository: {inner.parent.relative_to(repo.path).as_posix()}", "move it next to the others")
            if repo.state == "local" and core.git(repo.path, "remote"):
                report.fail(repo.name, "is local only, but has a remote", f"git -C {repo.name} remote remove <name>")
    known = {r.path.name for r in ws.repos.values()}
    for path in ws.root.iterdir():
        if path.is_dir() and (path / ".git").exists() and path.name not in known:
            report.fail(path.name, "is a repository that workspace.toml does not know", "add it to workspace.toml, or move it elsewhere")


def addresses(ws: Workspace, report: Report) -> None:
    """Commits become public one day, together with the address inside them."""
    for repo in ws.present("active"):
        if not core.git(repo.path, "config", "user.email", check=False).endswith("noreply.github.com"):
            return report.warn("git", "commits here would contain a private e-mail address", 'put commit_email = "<id>+<login>@users.noreply.github.com" into dev.local.toml, then: dev bootstrap')
