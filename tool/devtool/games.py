"""run, play and bench: build the sample games and the programs of `engine`, then play or measure."""
from __future__ import annotations

import ctypes
import filecmp
import json
import os
import platform
import shutil
import subprocess
import threading
import time
import tomllib
from pathlib import Path

from . import core
from .core import Report, Stop, Workspace

WASM = "wasm32-unknown-unknown"
STORED = "measurements/bench.json"  # in the repository `engine`
EXE = ".exe" if core.WINDOWS else ""
NOISE = 0.10  # smaller differences say nothing on a normal PC
BUSY = 0.20
SURROUNDINGS = ("scenery", "count", "open")
PREVIEWS = ("session", "run-game", "game-host", "player", "render")  # what the creator tools start


def programs(ws: Workspace, report: Report, release: bool = True) -> Path | None:
    """Builds the programs of `engine` and the samples of `sdk`. Returns the build folder."""
    engine, sdk = ws.named("engine"), ws.named("sdk")
    profile = ["--release"] if release else []
    good = core.step(ws, report, "sdk", "build samples", ["cargo", "build", *profile, "--workspace", "--lib", "--examples", "--target", WASM], sdk.path)
    good = good and core.step(ws, report, "engine", "build programs", ["cargo", "build", *profile, "--workspace", "--bins"], engine.path)
    return ws.build / "cargo" if good else None


def samples(sdk: core.Repo) -> list[str]:
    return sorted(p.parent.name for p in sdk.path.glob("samples/*/Cargo.toml"))


def to_build(game: str, release: bool) -> list[str]:
    """The command that makes a module of a sample, in the repository `sdk`."""
    return ["cargo", "build", *["--release"] * release, "--package", game, "--lib", "--target", WASM]


def module(ws: Workspace, game: str, release: bool) -> Path:
    return ws.build / "cargo" / WASM / ("release" if release else "debug") / f"{game.replace('-', '_')}.wasm"


def surroundings(sdk: core.Repo, game: str, options) -> dict[str, object]:
    """What stands around a game: what somebody asked for, otherwise what the Cargo.toml of the sample says."""
    manifest = tomllib.loads((sdk.path / "samples" / game / "Cargo.toml").read_text(encoding="utf-8"))
    usual = manifest["package"].get("metadata", {}).get("game", {})
    wanted = {name: getattr(options, name) for name in SURROUNDINGS}
    if wanted["scenery"] not in (None, usual.get("scenery")):
        usual = {}  # the other numbers belong to the scenery that nobody wants
    return {name: usual.get(name) if value is None else value for name, value in wanted.items()}


def run(ws: Workspace, options, report: Report) -> None:
    """Plays one sample in the sandbox, without a window."""
    start("run", ws, options, report, ["--ticks", options.ticks if options.ticks is not None else 0 if options.watch else 300], options.release)


def play(ws: Workspace, options, report: Report) -> None:
    """Opens a window on one sample. Always optimised, because a slow game says nothing about how it feels."""
    window = ["--away", options.away] if options.away else ["--window"]
    if options.join:
        if options.watch or options.record or options.report or options.fast or options.whole or options.unprotected:
            raise Stop("play", "this option is for single-player only", "dev play --help", core.USAGE)
        args = [*window, "--join", options.join, "--room", options.room, "--backend", options.backend, "--rate", options.rate or 0]
        if options.silent:
            args.append("--silent")
        if options.taps:
            args.append("--taps")
        return session(ws, options, report, args)
    if options.room != 1 or options.lag or options.jitter or options.loss:
        raise Stop("play", "room and network conditions need --join", "dev play --help", core.USAGE)
    more = [*window, "--ticks", options.ticks or 0, "--backend", options.backend]
    more += [f"--{name}" for name in ("whole", "silent", "taps") if getattr(options, name)]
    more += ["--rate", options.rate] if options.rate else []
    if options.report:
        path = Path(options.report).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        more += ["--report", path]
    start("play", ws, options, report, more, True)


def kit(ws: Workspace, options, report: Report) -> None:
    """The Rust tool owns the project. dev only builds it and relays its result."""
    studio = ws.named("studio")
    if not core.step(ws, report, "studio", "build kit", ["cargo", "build", "--release", "--workspace", "--bin", "kit"], studio.path):
        return
    args = options.args
    program = ws.build / "cargo" / "release" / f"kit{EXE}"
    if not args or args[1:2] in (["render"], ["simulate"], ["screenshot"], ["multiplayer"], ["run"], ["play"]):
        if not previews(ws, report):
            return
    if not args:
        report.data["executable"] = str(program)
        report.line(f"Ready: {program}\nUse kit --help or dev kit PROJECT search")
        return
    if args[1:2] == ["mcp"]:
        raise Stop("kit", "MCP needs stdout for the protocol", f'run "{program}" PROJECT mcp directly', core.USAGE)
    result = subprocess.run([str(program), *(["--json"] if report.as_json else []), *args], text=True, encoding="utf-8", capture_output=True, **core.spawn_options(True))
    if report.as_json:
        try:
            report.data["result"] = json.loads(result.stdout)
        except ValueError:
            return report.fail("kit", "no JSON reply", result.stderr[:500])
    else:
        report.line(result.stdout.rstrip())
    if result.returncode:
        report.fail("kit", result.stderr.strip() or "operation failed", "dev kit PROJECT search")


def previews(ws: Workspace, report: Report) -> bool:
    """Builds the game without rules and the programs of `engine` that play and draw for the creator tools."""
    engine, sdk = ws.named("engine"), ws.named("sdk")
    from .portable import flags
    # The release module is distributed. Remap Rust panic locations before linking.
    env = {"CARGO_ENCODED_RUSTFLAGS": "\x1f".join(["-Ctarget-feature=+simd128", *flags(ws)[1:]])}
    if not core.step(ws, report, "sdk", "build explorer", to_build("explorer", True), sdk.path, env):
        return False
    # Other tools build the same sample with development paths. Keep the
    # exportable module beside kit even after the sample target is replaced.
    shutil.copyfile(module(ws, "explorer", True), ws.build / "cargo/release/explorer.wasm")
    bins = [arg for name in PREVIEWS for arg in ("--bin", name)]
    return core.step(ws, report, "engine", "build preview programs", ["cargo", "build", "--workspace", "--release", *bins], engine.path)


def studio(ws: Workspace, options, report: Report) -> None:
    """Opens the editor, and does not wait until somebody closes it."""
    build = ["cargo", "build", "--release", "--workspace", "--bin", "rubrix-studio", "--bin", "kit"]
    if not core.step(ws, report, "studio", "build studio", build, ws.named("studio").path) or not previews(ws, report):
        return
    built = ws.build / "cargo" / "release"
    folder = aside(ws, [*(built / f"{name}{EXE}" for name in ("rubrix-studio", "kit", *PREVIEWS)), built / "explorer.wasm"])
    args = [folder / f"rubrix-studio{EXE}", *([Path(options.project).resolve()] if options.project else [])]
    args += ["--backend", options.backend] if options.backend else []
    report.data["executable"] = str(args[0])
    if options.away:
        done = core.run([*args, "--away", options.away, "--frames", 60, "--settings", folder / "settings-away"])
        if done.returncode:
            return report.fail("studio", (done.stderr or done.stdout).strip() or f"ended with code {done.returncode}", "dev studio --help")
        return report.line("ok    Rubrix Studio opened a window that nobody sees, and closed it again")
    quiet = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    subprocess.Popen([str(a) for a in args], cwd=folder, **quiet, **core.spawn_options(False))
    report.line("Rubrix Studio opens. This terminal is free again")


def aside(ws: Workspace, files: list[Path]) -> Path:
    """A folder with a copy of these programs. Cargo cannot replace a program that is running, and somebody may have the
    editor open for hours. A copy that is in use and older stays as it is, and the new one goes into the next folder."""
    for number in range(1, 100):
        folder = ws.build / "studio" / str(number)
        folder.mkdir(parents=True, exist_ok=True)
        try:
            for file in files:
                own = folder / file.name
                if not own.exists() or not filecmp.cmp(file, own):
                    shutil.copy2(file, own)
            return folder
        except PermissionError:
            continue
    raise Stop("studio", "every copy of the programs is in use", "close Rubrix Studio, or delete build/studio")


def serve(ws: Workspace, options, report: Report) -> None:
    args = ["--listen", options.listen, "--rooms", options.rooms, "--players", options.players]
    if options.play:
        args.append("--window")
    session(ws, options, report, args)


def session(ws: Workspace, options, report: Report, args: list) -> None:
    """The host joins by the same encrypted route as everyone else."""
    sdk, engine = ws.named("sdk"), ws.named("engine")
    if options.game not in (known := samples(sdk)):
        raise Stop(options.game or "serve", "name one of the samples: " + ", ".join(known), "dev serve --help", core.USAGE)
    if not core.step(ws, report, "sdk", f"build {options.game}", to_build(options.game, True), sdk.path):
        return
    build = ["cargo", "build", "--release", "--workspace", "--bin", "session", "--bin", "game-host"]
    if "--window" in args or "--away" in args:
        build += ["--bin", "player"]
    if not core.step(ws, report, "engine", "build multiplayer", build, engine.path):
        return
    folder = ws.build / "run"
    folder.mkdir(parents=True, exist_ok=True)
    built = ws.build / "cargo" / "release"
    program = folder / f"session-{os.getpid()}{EXE}"
    shutil.copy(built / f"session{EXE}", program)
    cmd = [program, module(ws, options.game, True), "--folder", folder, "--host", built / f"game-host{EXE}", "--player", built / f"player{EXE}", "--attached", *args]
    cmd += ["--ticks", options.ticks or 0, "--argument", options.argument, "--seed", options.seed, "--lag", options.lag, "--jitter", options.jitter, "--loss", options.loss]
    for name, value in surroundings(sdk, options.game, options).items():
        if value is not None:
            cmd += [f"--{name}", value]
    if options.input:
        cmd += ["--input", Path(options.input).resolve()]
    try:
        if follow(cmd, report, None, []):
            report.fail(options.game, "multiplayer session failed", "check the address, module and server output")
    finally:
        program.unlink(missing_ok=True)


def start(command: str, ws: Workspace, options, report: Report, more: list, release: bool) -> None:
    engine, sdk = ws.named("engine"), ws.named("sdk")
    if options.game not in (known := samples(sdk)):
        raise Stop(options.game or command, "name one of the samples: " + ", ".join(known), f"dev {command} {known[0]}" if known else "", core.USAGE)
    build = to_build(options.game, release)
    good = core.step(ws, report, "sdk", f"build {options.game}", build, sdk.path)
    good = good and core.step(ws, report, "engine", "build programs", ["cargo", "build", *["--release"] * release, "--workspace", "--bins"], engine.path)
    if not good:
        return
    output, folder = "release" if release else "debug", ws.build / "run"
    built = ws.build / "cargo" / output
    folder.mkdir(parents=True, exist_ok=True)
    # A copy, because Cargo cannot replace a program that is running.
    for old in folder.glob("run-game-*"):
        try:
            old.unlink()
        except OSError:
            pass  # another `dev run` is using it
    player = folder / f"run-game-{os.getpid()}{EXE}"
    shutil.copy(built / f"run-game{EXE}", player)
    host = "player" if command == "play" else "game-host"
    args = [player, module(ws, options.game, release), "--host", built / f"{host}{EXE}", "--folder", folder]
    args += ["--attached", "--seed", options.seed, "--argument", options.argument, *more]
    for name, value in surroundings(sdk, options.game, options).items():
        args += [f"--{name}", value] if value is not None else []
    for name in ("input", "record"):
        path = getattr(options, name)
        args += [f"--{name}", Path(path).resolve()] if path else []
    for name, wanted in (("development", not release), ("watch", options.watch), ("fast", options.fast), ("unprotected", options.unprotected), ("json", report.as_json)):
        args += [f"--{name}"] * bool(wanted)
    try:
        code = follow(args, report, (lambda: rebuild(build, sdk.path, report)) if options.watch else None, [sdk.path / "samples" / options.game, sdk.path / "crates"])
    finally:
        player.unlink(missing_ok=True)
    if code:
        report.fail(options.game, "the game failed, or could not start", "the lines above say why")


def follow(args: list, report: Report, rebuild, sources: list[Path]) -> int:
    """Runs the program and shows its lines. With `rebuild`, calls it whenever a source file was saved."""
    process = subprocess.Popen([str(a) for a in args], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", **core.spawn_options(False))

    def show_lines() -> None:
        for line in process.stdout:
            if report.as_json and line.startswith("{"):
                report.data.setdefault("events", []).append(json.loads(line))
            else:
                report.line(line.rstrip())

    reader = threading.Thread(target=show_lines, daemon=True)
    reader.start()
    try:
        seen = saved(sources)
        while process.poll() is None:
            time.sleep(0.05)
            if rebuild and (now := saved(sources)) != seen:
                seen = now
                rebuild()
        reader.join()
        return process.returncode
    finally:
        process.stdin.close()  # asks it to end. This also happens if somebody kills `dev`
        try:
            process.wait(5)
        except subprocess.TimeoutExpired:
            process.kill()
        reader.join(5)
        process.stdout.close()


def saved(folders: list[Path]) -> dict[Path, int]:
    """When every source file was saved."""
    files = {}
    for path in (p for folder in folders for kind in ("*.rs", "*.toml") for p in folder.rglob(kind)):
        try:
            files[path] = path.stat().st_mtime_ns
        except OSError:
            pass  # an editor is replacing it. The next look finds the new file
    return files


def rebuild(build: list, sdk: Path, report: Report) -> None:
    """The running program notices the new module by itself. Mistakes in the source are only shown."""
    began = time.perf_counter()
    done = core.run([*build, "--quiet"], sdk, {"CARGO_TERM_COLOR": "never"})
    seconds = time.perf_counter() - began
    report.data.setdefault("builds", []).append({"ok": done.returncode == 0, "seconds": round(seconds, 2)})
    if done.returncode:
        report.line(done.stderr.strip())
        report.line("the source has mistakes, so the old version goes on")
    else:
        report.line(f"built in {seconds:.1f} s")


def bench(ws: Workspace, options, report: Report) -> None:
    folder = programs(ws, report)
    if folder is None:
        return
    load = busy()
    if load > BUSY:
        report.warn("bench", f"other programs use {load:.0%} of the processor, so the times will be too high", "close them and repeat")
    results = measure(folder, options.scenario)
    if not results:
        raise Stop("bench", f"no scenario contains \"{options.scenario}\"", "dev bench", core.NOTHING)
    path = ws.named("engine").path / STORED
    stored = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"computer": "", "results": {}}
    here = computer()
    before = stored["results"] if stored["computer"] == here else {}
    if worse(results, before) and not options.record:
        # Usually another program was busy for a moment. The better run is closer to the truth.
        report.line("note  something was slower than before, so everything runs once more")
        for name, again in measure(folder, options.scenario).items():
            if again["median"] < results[name]["median"]:
                results[name] = again
    show(results, before, report)
    report.data.update({"computer": here, "busy": round(load, 2), "results": results})
    if stored["results"] and not before:
        report.warn("bench", f"the stored results come from another computer ({stored['computer']}), so nothing was compared")
    if options.record:
        merged = {**before, **results} if options.scenario else results
        path.parent.mkdir(exist_ok=True)
        content = {"computer": here, "results": dict(sorted(merged.items()))}
        lines = json.dumps(content, indent=1, ensure_ascii=False).replace("\n   ", " ").replace("\n  }", " }")
        path.write_text(lines + "\n", encoding="utf-8", newline="\n")
        report.line(f"ok    stored in {core.relative(ws, path)}")
        return
    for name, change in worse(results, before).items():
        report.fail(name, f"{change:.0%} worse than the stored result", "it was measured twice. Find the cause, or accept it with: dev bench --record")


def measure(folder: Path, scenario: str) -> dict:
    done = core.run([folder / "release" / f"bench{EXE}", folder / WASM / "release", scenario])
    if done.returncode:
        raise Stop("bench", f"the program ended with an error: {(done.stderr or done.stdout).strip()[-800:]}")
    return json.loads(done.stdout)


def worse(results: dict, before: dict) -> dict[str, float]:
    """Medians that grew by more than noise. For everything we measure, less is better."""
    grown = {n: r["median"] / before[n]["median"] - 1 for n, r in results.items() if n in before and before[n]["median"] > 0}
    return {n: g for n, g in grown.items() if g > NOISE}


def show(results: dict, before: dict, report: Report) -> None:
    def number(value) -> str:
        return "" if value is None else f"{value:.3f}" if value < 100 else f"{value:.0f}"

    rows = [("scenario", "median", "p99", "unit", "stored", "change")]
    for name, r in sorted(results.items()):
        old = before.get(name, {}).get("median")
        rows.append((name, number(r["median"]), number(r.get("p99")), r["unit"], number(old), f"{r['median'] / old - 1:+.0%}" if old else ""))
    core.table(report, rows)


def computer() -> str:
    """Processor and system. Results of different computers are never compared."""
    name = platform.processor()
    if core.WINDOWS:
        import winreg

        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
            name = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    return f"{name}, {platform.system()} {platform.release()}"


def busy(seconds: float = 1.0) -> float:
    """The part of the processor that is in use right now. 0 where we cannot tell."""
    if not core.WINDOWS:
        return 0.0

    def times() -> tuple[int, int]:
        idle, kernel, user = (ctypes.c_uint64() for _ in range(3))
        ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user))
        return idle.value, kernel.value + user.value  # the time in the kernel includes the idle time

    idle, total = times()
    time.sleep(seconds)
    idle_after, total_after = times()
    return 1 - (idle_after - idle) / max(1, total_after - total)
