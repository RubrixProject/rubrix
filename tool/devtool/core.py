"""Shared parts: the checkout, the manifest, running programs, and reporting results."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

WINDOWS = os.name == "nt"

# Exit codes, the same for every command.
OK, FAILED, USAGE, ENVIRONMENT, NOTHING, PLANNED = 0, 1, 2, 3, 4, 5


def say(text: str) -> None:
    """Prints. If nobody reads any more, as after `| head`, the work goes on without words."""
    try:
        print(text, flush=True)
    except OSError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())


class Stop(Exception):
    """Ends a command with a clear reason, an exit code and the next command to try."""

    def __init__(self, subject: str, cause: str, next_step: str = "", code: int = FAILED):
        super().__init__(cause)
        self.subject, self.cause, self.next_step, self.code = subject, cause, next_step, code


@dataclass
class Report:
    """Collects what a command found. Prints lines for people, or one JSON object with --json."""

    as_json: bool = False
    data: dict = field(default_factory=dict)
    problems: list = field(default_factory=list)
    code: int = OK

    def line(self, text: str = "") -> None:
        if not self.as_json:
            say(text)

    def _problem(self, level: str, subject: str, cause: str, next_step: str) -> None:
        self.problems.append({"level": level, "subject": subject, "cause": cause, "next": next_step})
        self.line(f"{level.upper():5} {subject}: {cause}")
        if next_step:
            self.line(f"      next: {next_step}")

    def fail(self, subject: str, cause: str, next_step: str = "", code: int = FAILED) -> None:
        self.code = self.code or code
        self._problem("fail", subject, cause, next_step)

    def warn(self, subject: str, cause: str, next_step: str = "") -> None:
        self._problem("warn", subject, cause, next_step)

    def finish(self, command: str) -> int:
        if self.as_json:
            say(json.dumps({"command": command, "ok": self.code == OK, "exit_code": self.code, "problems": self.problems, **self.data}, indent=2))
        return self.code


@dataclass
class Repo:
    name: str
    path: Path
    state: str = "active"
    kind: str = "rust"
    purpose: str = ""
    licence: str = ""
    depends_on: list = field(default_factory=list)
    large_files: list = field(default_factory=list)
    starts: str = ""

    @property
    def exists(self) -> bool:
        return (self.path / ".git").exists()


class Workspace:
    """One checkout: the main one, or a task checkout under tasks/. Both have the same shape."""

    def __init__(self, repo_dir: Path):
        self.dir = repo_dir.resolve()
        self.root = self.dir.parent
        self.manifest = read_toml(self.dir / "workspace.toml")
        self.repos = {name: Repo(name=name, path=self.root / name, **entry) for name, entry in self.manifest["repos"].items()}
        task_file = self.root / "task.json"
        self.task = json.loads(task_file.read_text(encoding="utf-8")) if task_file.exists() else None
        self.main_root = self.root.parent.parent if self.task else self.root
        local = self.main_root / "dev.local.toml"
        self.local = read_toml(local) if local.exists() else {}
        self.build = self.root / "build"
        self.logs = self.build / "logs"
        self.default_branch = self.manifest["github"].get("default_branch", "main")

    def storage(self) -> dict:
        return {**self.manifest["storage"], **self.local.get("storage", {})}

    def port_base(self) -> int:
        ports = self.manifest["ports"]
        return ports["base"] + ports["per_checkout"] * (self.task or {}).get("slot", 0)

    def build_env(self) -> dict:
        """Two checkouts that build at once share the processor and the memory."""
        jobs = self.local.get("jobs") or (max(2, (os.cpu_count() or 4) // 2) if self.task else 0)
        return {"DEV_PORT_BASE": str(self.port_base()), **({"CARGO_BUILD_JOBS": str(jobs)} if jobs else {})}

    def present(self, *states: str) -> list[Repo]:
        return [r for r in self.repos.values() if r.state in (states or ("active", "local")) and r.exists]

    def pick(self, names: list[str], states: tuple = ("active", "local")) -> list[Repo]:
        """Repositories by name. Without names: the one we stand in, else all of them."""
        if names:
            return [self.named(n) for n in names]
        here = Path.cwd().resolve()
        for repo in self.present(*states):
            if here == repo.path or repo.path in here.parents:
                return [repo]
        return self.present(*states)

    def named(self, name: str) -> Repo:
        name = name.replace("\\", "/").strip("/").split("/")[-1]
        repo = self.repos.get(name)
        if repo is None:
            raise Stop(name, "there is no repository with this name", "dev repos", USAGE)
        if repo.state == "planned":
            raise Stop(name, f"this repository is planned ({repo.starts}) and does not exist yet", "read workspace/handbook/repositories.md", PLANNED)
        if not repo.exists and repo.state == "local":
            raise Stop(name, "is private, never uploaded, and not on this computer", "", ENVIRONMENT)
        if not repo.exists:
            raise Stop(name, "this repository is missing from the checkout", "dev bootstrap", ENVIRONMENT)
        return repo


def read_toml(path: Path) -> dict:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        raise Stop(path.name, f"not valid TOML: {e}", f"open {path}") from None


def quiet_children() -> None:
    """Crashing test programs must not open Windows error dialogs. Children inherit this setting."""
    if WINDOWS:
        import ctypes

        ctypes.windll.kernel32.SetErrorMode(0x0001 | 0x0002 | 0x8000)


def spawn_options(background: bool) -> dict:
    """No console windows. Long work runs below normal priority, so the computer stays usable."""
    if WINDOWS:
        return {"creationflags": subprocess.CREATE_NO_WINDOW | (subprocess.BELOW_NORMAL_PRIORITY_CLASS if background else 0)}
    return {"preexec_fn": (lambda: os.nice(5))} if background else {}


def run(args: list, cwd: Path | None = None, env: dict | None = None, check: bool = False) -> subprocess.CompletedProcess:
    """Short helper programs. Captures text output."""
    try:
        done = subprocess.run([str(a) for a in args], cwd=cwd, env={**os.environ, **(env or {})}, capture_output=True, text=True, encoding="utf-8", errors="replace", **spawn_options(False))
    except FileNotFoundError:
        raise Stop(str(args[0]), "this program is not installed or not on PATH", "dev doctor", ENVIRONMENT) from None
    if check and done.returncode:
        raise Stop(Path(str(cwd or ".")).name, f"`{' '.join(map(str, args))}` failed: {(done.stderr or done.stdout).strip()[-600:]}", "dev doctor")
    return done


def git(repo: Path, *args: str, check: bool = True) -> str:
    return run(["git", "-C", repo, *args], check=check).stdout.strip()


def each(items, work) -> list:
    """Runs `work` for every item at the same time and keeps the order. For short, waiting-heavy work."""
    items = list(items)
    if len(items) < 2:
        return [work(i) for i in items]
    with ThreadPoolExecutor(min(8, len(items))) as pool:
        return list(pool.map(work, items))


def stop_tree(process: subprocess.Popen) -> None:
    if WINDOWS:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
    else:
        process.kill()


def step(ws: Workspace, report: Report, subject: str, name: str, args: list, cwd: Path, env: dict | None = None, timeout: int = 0) -> bool:
    """One long step, such as a cargo call. Full output goes to a log file, only failures are printed."""
    ws.logs.mkdir(parents=True, exist_ok=True)
    log = ws.logs / f"{subject.replace('/', '-')}-{name.replace(' ', '-')}.log"
    started = time.perf_counter()
    timed_out = False
    with open(log, "w", encoding="utf-8", errors="replace") as out:
        out.write(f"# in {cwd.name}: {' '.join(map(str, args))}\n")
        out.flush()
        try:
            process = subprocess.Popen([str(a) for a in args], cwd=cwd, env={**os.environ, "CARGO_TERM_COLOR": "never", **ws.build_env(), **(env or {})}, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, **spawn_options(True))
        except FileNotFoundError:
            raise Stop(str(args[0]), "this program is not installed or not on PATH", "dev doctor", ENVIRONMENT) from None
        try:
            process.wait(timeout or None)
        except subprocess.TimeoutExpired:
            timed_out = True
            stop_tree(process)
            process.wait()
    seconds = time.perf_counter() - started
    ok = process.returncode == 0 and not timed_out
    report.data.setdefault("steps", []).append({"subject": subject, "step": name, "ok": ok, "seconds": round(seconds, 2), "log": relative(ws, log)})
    if ok:
        report.line(f"ok    {subject}: {name} ({seconds:.1f} s)")
        return True
    cause = f"{name} stopped after {timeout} s without finishing" if timed_out else f"{name} failed after {seconds:.1f} s"
    report.fail(subject, cause, f"read {relative(ws, log)}, or run: {' '.join(map(str, args))}")
    for text in excerpt(log):
        report.line(f"      | {text}")
    return False


def excerpt(log: Path, limit: int = 40) -> list[str]:
    """The useful part of a failed log: from the first error on, else the end."""
    lines = [t.rstrip() for t in log.read_text(encoding="utf-8", errors="replace").splitlines()[1:]]
    starts = ("error", "Diff in", "FAIL", "ERROR", "Traceback")
    if any("warnings are denied" in t for t in lines):
        starts += ("warning",)
    first = next((i for i, t in enumerate(lines) if t.startswith(starts) or "panicked at" in t), None)
    return lines[-limit:] if first is None else lines[first : first + limit]


def relative(ws: Workspace, path: Path) -> str:
    try:
        return path.relative_to(ws.root).as_posix()
    except ValueError:
        return path.as_posix()


def gigabytes(size: float) -> str:
    return f"{size / 1e9:.2f} GB" if size >= 1e8 else f"{size / 1e6:.1f} MB" if size >= 1e6 else f"{size / 1e3:.0f} KB"


def table(report: Report, rows: list[tuple], indent: str = "") -> None:
    if rows:
        widths = [max(len(str(r[i])) for r in rows) for i in range(len(rows[0]))]
        for row in rows:
            report.line(indent + "  ".join(str(c).ljust(w) for c, w in zip(row, widths)).rstrip())


def console() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
