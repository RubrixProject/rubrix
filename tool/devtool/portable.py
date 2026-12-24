"""graphics-check: builds one file for computers that have none of our tools, and that learn nothing about ours."""
from __future__ import annotations

import json
import os
import shutil
import struct
from pathlib import Path

from . import core
from .core import Report, Stop, Workspace

NAME = "graphics-check"
TARGET = "x86_64-pc-windows-msvc"
# Part of every Windows 10 and 11, and `api-ms-win-*` too. Everything else would have to come with the program.
SYSTEM = {"advapi32", "dxgi", "kernel32", "ntdll", "oleaut32", "setupapi", "user32", "userenv"}
TEXTS = ("COPYING", "COPYRIGHT", "LICENCE", "LICENSE", "NOTICE", "UNLICENSE")


def graphics_check(ws: Workspace, options, report: Report) -> None:
    if not core.WINDOWS:
        raise Stop(NAME, "measures Windows computers, and can only be built on one", code=core.ENVIRONMENT)
    engine, folder = ws.named("engine"), ws.build / NAME
    folder.mkdir(parents=True, exist_ok=True)
    texts = folder / "licences.txt"
    metadata = core.run(["cargo", "metadata", "--format-version", "1", "--filter-platform", TARGET], engine.path, check=True)
    collected = licences(json.loads(metadata.stdout), NAME)
    if not texts.exists() or texts.read_text(encoding="utf-8") != collected:  # a new date would build the program again
        texts.write_text(collected, encoding="utf-8", newline="\n")
    source = core.git(engine.path, "rev-parse", "HEAD")[:12] + "-changed" * bool(core.git(engine.path, "status", "--porcelain"))
    env = {"CARGO_ENCODED_RUSTFLAGS": "\x1f".join(flags(ws)), "LICENCES": str(texts), "SOURCE_REVISION": source}
    if not core.step(ws, report, "engine", f"build {NAME}", ["cargo", "build", "--release", "--package", NAME, "--features", "licences"], engine.path, env):
        return
    built, program = ws.build / "cargo/release" / f"{NAME}.exe", folder / f"{NAME}.exe"
    data = built.read_bytes()
    for name in sorted(needs(data) - SYSTEM):
        if not name.startswith("api-ms-win-"):
            report.fail(NAME, f"it needs {name}.dll, which other computers may not have", "link it statically. If every Windows 10 has it, add it to SYSTEM in workspace/tool/devtool/portable.py")
    for place in tells(data, [Path.home(), ws.main_root, ws.root]):
        report.fail(NAME, f"it contains the name of a folder on this computer: {place}", "find the text in the program, and leave the folder out")
    if report.problems:
        return
    # A copy at once: the next normal build replaces the program with one for this computer only.
    shutil.copyfile(built, program)
    report.data["program"] = {"file": core.relative(ws, program), "bytes": len(data), "source": source}
    report.line(f"{core.relative(ws, program)} has {core.gigabytes(len(data))} and needs nothing but Windows 10 or 11")


def flags(ws: Workspace) -> list[str]:
    """For rustc: the C runtime goes into the program, and names of folders on this computer do not."""
    registry = Path(os.environ.get("CARGO_HOME") or Path.home() / ".cargo") / "registry/src"
    places = [(Path.home(), "~"), (registry, "registry"), (ws.root, ".")]  # the last one that fits wins
    return ["-Ctarget-feature=+crt-static", *(f"--remap-path-prefix={place}={name}" for place, name in places)]


def needs(program: bytes) -> set[str]:
    """The libraries that Windows loads before the program starts, from its import table."""
    number = lambda at, kind="<I": struct.unpack_from(kind, program, at)[0]  # noqa: E731
    header = number(0x3C) + 4
    optional = header + 20
    sections = optional + number(header + 16, "<H")

    def place(address: int) -> int:
        for at in range(sections, sections + 40 * number(header + 2, "<H"), 40):
            size, begins, where = (number(at + n) for n in (16, 12, 20))
            if begins <= address < begins + size:
                return address - begins + where
        raise Stop(NAME, "the build made no usable program")

    found, entry = set(), place(number(optional + 120))
    while name := number(entry + 12):
        start = place(name)
        found.add(program[start : program.index(b"\0", start)].decode("ascii").lower().removesuffix(".dll"))
        entry += 20
    return found


def tells(program: bytes, places: list[Path]) -> list[str]:
    program = program.lower()
    texts = sorted({text for place in places for text in (str(place), place.as_posix())})
    return [text for text in texts if any(text.encode(code).lower() in program for code in ("utf-8", "utf-16-le"))]


def licences(metadata: dict, package: str) -> str:
    """What the licences of libraries ask for: their texts, each one once, for everything that is inside `package`."""
    packages = {p["id"]: p for p in metadata["packages"]}
    uses = {n["id"]: [d["pkg"] for d in n["deps"] if any(k["kind"] is None for k in d["dep_kinds"])] for n in metadata["resolve"]["nodes"]}
    inside, waiting = set(), [i for i, p in packages.items() if p["name"] == package]
    while waiting:
        this = waiting.pop()
        # Macros run while we build. Nothing of them is in the program.
        if this not in inside and not any("proc-macro" in t["kind"] for t in packages[this]["targets"]):
            inside.add(this)
            waiting += uses[this]
    found = lambda p: sorted(f for f in Path(p["manifest_path"]).parent.iterdir() if f.is_file() and f.name.upper().startswith(TEXTS))  # noqa: E731
    # Our own crates count when they contain something with a licence of its own, such as a font.
    libraries = sorted((p["name"], p["version"], p["license"] or "", files) for p in map(packages.get, inside) if (files := found(p)) or p["source"])
    texts: dict[str, tuple[str, list]] = {}
    for name, _, _, files in libraries:
        for file in files:
            text = file.read_text(encoding="utf-8", errors="replace").strip()
            who = texts.setdefault(" ".join(text.split()), (text, []))[1]
            who.extend([name] * (name not in who))
    parts = ["This program contains the Rust standard library (MIT or Apache-2.0) and these libraries:\n\n" + "\n".join(f"{name} {version}: {licence}" for name, version, licence, _ in libraries)]
    parts += [f"For {', '.join(who)}:\n\n{text}" for text, who in sorted(texts.values(), key=lambda t: (-len(t[1]), t[1]))]
    return f"\n\n{'-' * 80}\n\n".join(parts) + "\n"


def bundle(ws: Workspace, options, report: Report) -> None:
    """Trusted binaries are delivered together, separately from any game."""
    if not core.WINDOWS:
        raise Stop("bundle", "player isolation is only implemented on Windows", code=core.ENVIRONMENT)
    env = {"CARGO_ENCODED_RUSTFLAGS": "\x1f".join(flags(ws))}
    out = ws.build / "Rubrix"
    runtime = out / "runtimes" / "1-0.4-0"
    runtime.mkdir(exist_ok=True, parents=True)
    for repo, names, crates, folder in (
        ("engine", ["game-host", "player", "run-game", "session"], ["game-host", "player", "headless", "server"], runtime),
        ("launcher", ["rubrix", "rubrix-launcher"], ["launcher"], out),
    ):
        root = ws.named(repo).path
        bins = [arg for name in names for arg in ("--bin", name)]
        if not core.step(ws, report, repo, "portable programs", ["cargo", "build", "--locked", "--release", "--workspace", "--target", TARGET, *bins], root, env):
            return
        meta = core.run(["cargo", "metadata", "--locked", "--format-version", "1", "--filter-platform", TARGET], root, check=True)
        for crate in crates:
            (folder / f"{crate}-licences.txt").write_text(licences(json.loads(meta.stdout), crate), encoding="utf-8")
        for name in names:
            exe = ws.build / "cargo" / TARGET / "release" / (name + ".exe")
            data = exe.read_bytes()
            if tells(data, [Path.home(), ws.main_root, ws.root]):
                return report.fail(name, "contains a private build path", "check the path remapping")
            external = [dll for dll in needs(data) if dll.startswith(("vcruntime", "msvcp", "ucrtbased"))]
            if external:
                return report.fail(name, f"needs {external}", "link the runtime statically")
            shutil.copyfile(exe, folder / exe.name)
            report.line(f"{name} {len(data)} bytes")
    root = ws.named("launcher").path
    shutil.copyfile(root / "crates/launcher/art/LICENSE-HankenGrotesk.txt", out / "HankenGrotesk.txt")
    for item in ["README.md", "LICENSING.md", "File associations.ps1"]:
        shutil.copyfile(root / item, out / item)
    report.data["folder"] = core.relative(ws, out)
    report.line(f"Ready in {core.relative(ws, out)}")


def native(ws: Workspace, options, report: Report) -> None:
    """Trusted source only. Never accept a crate, type or script chosen by a project."""
    import re
    import tomllib
    if not core.WINDOWS:
        raise Stop("native", "Windows only", code=core.ENVIRONMENT)
    project = Path(options.project).resolve()
    studio = ws.named("studio").path
    if not core.step(ws, report, "studio", "build kit", ["cargo", "build", "--release", "--workspace", "--bin", "kit"], studio):
        return
    kit = ws.build / "cargo/release/kit.exe"
    scene = json.loads(core.run([kit, "--json", project, "build", str(options.scene)], studio, check=True).stdout)
    if scene["custom_game"] != bool(options.game_crate) or bool(options.game_type) != bool(options.game_crate):
        raise Stop("native", "custom games require both --game-crate and --game-type, default games require neither")
    source = Path(options.game_crate).resolve() if options.game_crate else ws.named("sdk").path / "samples/explorer"
    kind = options.game_type or "Explorer"
    if not re.fullmatch(r"[a-zA-Z_][a-zA-Z_0-9]*", kind):
        raise Stop("native", "expected the name of a public Game type")
    name = tomllib.loads((source / "Cargo.toml").read_text(encoding="utf-8"))["package"]["name"]
    crates = ws.named("engine").path / "crates"
    folder = ws.build / "native"
    work = folder / "source"
    work.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(crates.parent / "rust-toolchain.toml", work / "rust-toolchain.toml")
    path = lambda place: json.dumps(place.as_posix(), ensure_ascii=False)
    manifest = f"""[workspace]
resolver = "3"
[package]
name = "standalone"
version = "0.1.0"
edition = "2024"
publish = false
[[bin]]
name = "game"
path = "main.rs"
[dependencies]
game = {{ package = {json.dumps(name)}, path = {path(source)} }}
native-player = {{ path = {path(crates / "native-player")} }}
[patch.crates-io]
rstar = {{ path = {path(crates / "rstar")} }}
triple_buffer = {{ path = {path(crates / "triple-buffer")} }}
"""
    (work / "Cargo.toml").write_text(manifest, encoding="utf-8")
    main = (crates / "native-player/main.rs.in").read_text(encoding="utf-8")
    (work / "main.rs").write_text(main.replace("GAME_TYPE", kind), encoding="utf-8")
    (work / "argument.txt").write_text(scene["argument"], encoding="utf-8")
    shutil.copyfile(project / scene["file"], work / "scene.level")
    shutil.copyfile(crates.parent / "Cargo.lock", work / "Cargo.lock")
    native_flags = flags(ws)
    if not source.is_relative_to(ws.root):
        native_flags.append(f"--remap-path-prefix={source}=game")
    env = {"CARGO_ENCODED_RUSTFLAGS": "\x1f".join(native_flags)}
    if not core.step(ws, report, "engine", "compile trusted game", ["cargo", "build", "--release", "--target", TARGET], work, env):
        return
    meta = core.run(["cargo", "metadata", "--format-version", "1", "--filter-platform", TARGET], work, check=True)
    out = folder / scene["hash"][:12]
    out.mkdir(exist_ok=True)
    exe = ws.build / "cargo" / TARGET / "release/game.exe"
    if tells(exe.read_bytes(), [Path.home(), ws.root, source]):
        return report.fail("native", "private path in program", "check the path remapping")
    shutil.copyfile(exe, out / "game.exe")
    (out / "licences.txt").write_text(licences(json.loads(meta.stdout), "standalone"), encoding="utf-8")
    shutil.copyfile(crates.parent / "LICENSING.md", out / "LICENSING.md")
    report.data["folder"] = core.relative(ws, out)
    report.line(f"Standalone game (no sandbox) in {core.relative(ws, out)}")
