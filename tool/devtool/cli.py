"""Command line of the `dev` tool."""
from __future__ import annotations

import argparse
import importlib
from pathlib import Path

from . import core

# name: (module, function, group, one-line help)
COMMANDS = {
    "status": ("status", "status", "Daily", "phase, branches and uncommitted changes"),
    "check": ("cargo", "check", "Daily", "fast checks for what changed: files, formatting, lints"),
    "test": ("cargo", "test", "Daily", "tests for what changed"),
    "build": ("cargo", "build", "Daily", "build a repository"),
    "fmt": ("cargo", "fmt", "Daily", "format the code"),
    "run": ("games", "run", "Daily", "play a sample game in the sandbox, without a window"),
    "native": ("portable", "native", "Rare", "compile a trusted game as a standalone Windows program"),
    "bundle": ("portable", "bundle", "Daily", "build a portable Windows player and independent host"),
    "kit": ("games", "kit", "Daily", "build the authoring tools, or run kit PROJECT COMMAND"),
    "studio": ("games", "studio", "Daily", "open Rubrix Studio, the editor. Only for people"),
    "serve": ("games", "serve", "Daily", "host a game on loopback or LAN, optionally with simulated players"),
    "play": ("games", "play", "Daily", "play a sample game in a window, with keyboard and mouse or a gamepad"),
    "render": ("pictures", "render", "Daily", "draw a scene, a model or a sample game into a file, without a window"),
    "bench": ("games", "bench", "Daily", "measure speed and compare with the stored results"),
    "repos": ("status", "repos", "Workspace", "list repositories, their purpose and components"),
    "doctor": ("setup", "doctor", "Workspace", "find problems with tools, layout and settings"),
    "bootstrap": ("setup", "bootstrap", "Workspace", "set up or repair this checkout"),
    "task": ("task", "task", "Workspace", "separate checkouts for working in parallel"),
    "deps": ("deps", "deps", "Workspace", "dependency rules: versions, licences, repository borders"),
    "lock": ("lock", "lock", "Workspace", "record or compare the set of revisions that work together"),
    "verify": ("cargo", "verify", "Workspace", "complete validation before a milestone or release (slow)"),
    "disk": ("disk", "disk", "Storage", "what uses disk space, and what can go"),
    "clean": ("disk", "clean", "Storage", "delete generated files, only inside build/ folders"),
    "graphics-check": ("portable", "graphics_check", "Rare", "build one file that says how fast another computer draws"),
    "repo": ("newrepo", "repo", "Rare", "create a repository that is planned in workspace.toml"),
    "github": ("github", "github", "Rare", "connect the repositories to a GitHub organisation"),
    "hook": ("hygiene", "hook", "", "called by the Git hooks"),
}

# Reserved names. They fail on purpose until the phase that builds them.
PLANNED = {
    "package": ("development packages", "Phase 7"),
    "release": ("public releases", "the first public release"),
}


def parser(command: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog=f"dev {command}", description=COMMANDS[command][3])
    p.add_argument("--json", action="store_true", help="print one JSON object instead of text")
    add = p.add_argument
    if command in ("check", "test", "build", "fmt", "deps"):
        add("repos", nargs="*", help="repository names. Default: the one you are in, else all")
    if command in ("check", "test"):
        add("--all", action="store_true", help="everything, not only what changed")
        add("--dependents", action="store_true", help="also components in other repositories that use what changed")
        add("--base", default="", help="compare with this revision instead of the main branch")
        add("--plan", action="store_true", help="only show what would run")
    if command == "test":
        add("--suite", choices=["slow", "gpu", "interactive"], help="run this group of ignored tests instead of the normal ones")
        add("--timeout", type=int, default=600, help="stop a test run after this many seconds (default 600)")
    if command == "deps":
        add("--advisories", action="store_true", help="also compare with the public list of known vulnerabilities (downloads 4 MB)")
    if command == "build":
        add("--release", action="store_true", help="optimised build")
        add("-p", "--package", action="append", default=[], help="only this crate")
    if command == "native":
        add("project", help="a trusted Studio project")
        add("--scene", type=int, default=1)
        add("--game-crate", help="explicit local path of trusted game source for a custom module")
        add("--game-type", help="public Rust type implementing Game")
    if command == "kit":
        add("args", nargs=argparse.REMAINDER, help="optional PROJECT and kit arguments. Use --json before PROJECT")
    if command == "studio":
        add("project", nargs="?", default="", help="folder of a project. Without it, the first page")
        add("--backend", choices=["dx12", "vulkan"], default="", help="how to draw. Default: whichever works")
        add("--away", metavar="WxH", help="for tests: a window of this size outside of every monitor, for one second")
    if command in ("run", "play"):
        add("game", nargs="?", default="", help="name of a folder in sdk/samples")
        add("--watch", action="store_true", help="build and load the game again whenever its source is saved. It keeps its state")
        never = "never" if command == "play" else "300, with --watch 0"
        add("--ticks", type=int, help=f"end after so many ticks, 0 for never. Default: {never}")
        add("--argument", default="", help="given to the game when it starts, for example units=5000")
        add("--seed", type=int, default=0, help="source of all randomness in the game")
        add("--fast", action="store_true", help="do not wait between ticks")
        add("--unprotected", action="store_true", help="without the sandbox. The only way on systems other than Windows. Only for your own games")
        add("--record", metavar="FILE", help="write down what the player does, to play it again exactly")
    if command == "run":
        add("--release", action="store_true", help="optimised, and without the checks that find endless loops")
    if command == "serve":
        add("game", nargs="?", default="", help="name of a folder in sdk/samples")
        add("--listen", default="127.0.0.1:0", help="local IP:port, default loopback and an unused port")
        add("--rooms", type=int, default=1, help="independent games sharing this address")
        add("--players", type=int, default=0, help="simulated players, up to 64, split across the rooms")
        add("--play", action="store_true", help="also join as a person, with a window")
        add("--ticks", type=int, default=0, help="end after this many server ticks, 0 for never")
        add("--argument", default="", help="start argument for the game")
        add("--seed", type=int, default=0, help="seed for game and network simulation")
    if command in ("serve","play"):
        add("--lag", type=int, default=0, help="simulated round trip in ms on loopback")
        add("--jitter", type=int, default=0, help="random variation per direction in ms")
        add("--loss", type=int, default=0, help="simulated loss percentage in each direction")
    if command == "play":
        add("--join", help="IP:port#fingerprint from dev serve")
        add("--room", type=int, default=1, help="which game at that address")
        add("--backend", choices=["dx12", "vulkan", "warp"], default="dx12", help="warp works without a graphics card (default dx12)")
        add("--whole", action="store_true", help="begin without a frame, in the size of the monitor")
        add("--silent", action="store_true", help="without sound")
        add("--report", metavar="FILE", help="write down what happens to the window")
        add("--rate", type=int, metavar="N", help="at most so many pictures in a second. Default: as many as the monitor wants")
        add("--taps", action="store_true", help="for tests: press a key now and then, and say how soon that is seen in a picture")
        add("--away", metavar="WxH", help="for tests: a window of this size outside of every monitor, which never takes the focus")
    if command in ("run", "play", "serve", "render"):
        add("--input", metavar="FILE", help="for games: what the player does, written with --record")
        add("--scenery", metavar="SCENE", help="for games: what stands around it, or none. Default: what the game says, otherwise a floor")
        add("--count", type=int, help="number of objects, for scenes that can have more or fewer")
        add("--open", type=float, metavar="METRES", help="for games: how much room the scenery leaves in the middle (default 60)")
    if command == "render":
        add("scene", nargs="?", default="", help="a scene, a .glb or .gltf file, or a folder in sdk/samples. Leave it out to see the choices")
        add("--backend", choices=["dx12", "vulkan", "warp"], default="dx12", help="warp works without a graphics card (default dx12)")
        add("--size", default="1280x720", help="pixels of the picture (default 1280x720)")
        add("--seed", type=int, help="source of all randomness (default 1)")
        add("--frames", type=int, help="frames to draw and to measure. Default 120, with warp 3")
        add("--pace", type=float, help="milliseconds from one frame to the next, as in a game. Default: as fast as possible")
        add("--series", type=int, metavar="N", help="keep N frames, spread over the whole time. Default: only the last one")
        add("--from", type=float, metavar="SECONDS", help="where the camera is on its way when the first frame is drawn (default 0)")
        add("--eye", type=float, nargs=3, metavar=("X", "Y", "Z"), help="a camera that stands still here, in metres")
        add("--look", type=float, nargs=3, metavar=("X", "Y", "Z"), help="and looks there. Default: the middle of the scene")
        add("--detail", type=float, help="how many pixels a distant thing may be wrong (default 1)")
        add("--turn", type=float, help="for models: degrees, from which side (default 30)")
        add("--argument", help="for games: given to the game when it starts, for example units=5000")
        add("--ticks", type=int, help="for games: ticks before the first frame (default 60)")
        add("--every", type=int, metavar="N", help="for games: a tick before every n-th frame (default 2)")
        add("--again", action="store_true", help="for games: measure the second start. The very first one compiles more")
        add("--out", default="", help="file for the picture. Default: build/pictures/<scene>-<backend>.png")
        add("--release", action="store_true", help="optimised. Only then the times of the processor mean something")
    if command == "bench":
        add("scenario", nargs="?", default="", help="only scenarios whose name contains this, for example \"arena 5000\"")
        add("--record", action="store_true", help="store the results in engine/measurements, to compare with later")
    if command == "bootstrap":
        add("--install", action="store_true", help="also let rustup download the pinned toolchain and targets")
        add("--check", action="store_true", help="only report what is out of date")
    if command == "disk":
        add("--caches", action="store_true", help="also measure Cargo's and rustup's shared folders")
    if command == "clean":
        add("what", nargs="?", default="", choices=["", "incremental", "debug", "release", "wasm", "logs", "all"], help="leave out to see the choices")
        add("--yes", action="store_true", help="really delete. Without it, only show the size")
    if command == "lock":
        add("action", nargs="?", default="check", choices=["check", "write"])
    if command == "task":
        add("action", nargs="?", default="list", choices=["list", "new", "remove"])
        add("name", nargs="?", default="", help="short name, also used for the branches")
        add("--repos", default="", help="repositories you will change, separated by commas")
        add("--at-lock", action="store_true", help="use the revisions recorded in workspace.lock")
        add("--discard", action="store_true", help="with remove: also throw away unsaved or unmerged work")
    if command == "repo":
        add("action", choices=["new"])
        add("name")
    if command == "github":
        add("action", nargs="?", default="plan", choices=["plan", "apply"])
        add("--org", default="", help="organisation name. Never guessed")
    if command == "hook":
        add("name", choices=["pre-commit", "commit-msg"])
        add("file", nargs="?", default="")
    return p


def overview() -> None:
    print("dev - one set of commands for every repository here\n\nusage: dev <command> [options]      dev <command> --help\n")
    widest = max(map(len, [*COMMANDS, *PLANNED]))
    for group in ("Daily", "Workspace", "Storage", "Rare"):
        print(group)
        for name, (_, _, g, text) in COMMANDS.items():
            if g == group:
                print(f"  {name:{widest}} {text}")
    print("\nPlanned, not available yet")
    for name, (text, phase) in PLANNED.items():
        print(f"  {name:{widest}} {text} ({phase})")
    print("\nExit codes: 0 good, 1 problem found, 2 wrong usage, 3 missing tool or repository, 4 nothing to do, 5 planned")


def main(argv: list[str]) -> int:
    core.console()
    if not argv or argv[0] in ("-h", "--help", "help"):
        overview()
        return core.OK
    command, rest = argv[0], argv[1:]
    report = core.Report(as_json="--json" in rest)
    if command in PLANNED:
        text, phase = PLANNED[command]
        report.fail(command, f"not available yet. Planned for {phase}: {text}", "read workspace/handbook/roadmap.md", core.PLANNED)
        return report.finish(command)
    if command not in COMMANDS:
        report.fail(command, "unknown command", "dev --help", core.USAGE)
        return report.finish(command)
    options = parser(command).parse_args(rest)
    module, function, *_ = COMMANDS[command]
    core.quiet_children()
    try:
        ws = core.Workspace(Path(__file__).resolve().parents[2])
        getattr(importlib.import_module(f"devtool.{module}"), function)(ws, options, report)
    except core.Stop as s:
        report.fail(s.subject, s.cause, s.next_step, s.code)
    except KeyboardInterrupt:
        report.fail(command, "interrupted")
    return report.finish(command)
