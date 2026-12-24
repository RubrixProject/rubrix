"""render: draws scenes, models and sample games into files, without a window."""
from __future__ import annotations

import json
from pathlib import Path

from . import core, games
from .core import Report, Workspace

MODELS = (".glb", ".gltf")
VALUES = ("count", "seed", "frames", "pace", "series", "from", "eye", "look", "detail", "turn", "argument", "input", "ticks", "every", *games.SURROUNDINGS)


def render(ws: Workspace, options, report: Report) -> None:
    engine = ws.named("engine")
    build, built = ["cargo", "build", *["--release"] * options.release], ws.build / "cargo" / ("release" if options.release else "debug")
    subject, name, more = options.scene, options.scene, []
    # Without the SDK there are only scenes and models.
    sdk = ws.repos.get("sdk")
    samples = games.samples(sdk) if sdk else []
    if name in samples:
        if not core.step(ws, report, "sdk", f"build {name}", games.to_build(name, options.release), sdk.path):
            return
        subject = games.module(ws, name, options.release)
        more = ["--host", built / f"player{games.EXE}", "--folder", ws.build / "run/pictures", *["--again"] * options.again]
    elif name.lower().endswith(MODELS):
        subject = Path(name).resolve()
        name = subject.stem
    if not core.step(ws, report, "engine", "build render", [*build, "--workspace", "--bin", "render", "--bin", "player"], engine.path):
        return
    out = Path(options.out).resolve() if options.out else ws.build / "pictures" / f"{name}-{options.backend}.png"
    args = [built / f"render{games.EXE}", subject, "--backend", options.backend, "--size", options.size, "--out", out, *more]
    wanted = {option: getattr(options, option) for option in VALUES}
    if subject != options.scene and name in samples:
        wanted |= games.surroundings(sdk, name, options)
    for option, value in wanted.items():
        if value is not None:
            args += [f"--{option}", ",".join(map(str, value)) if isinstance(value, list) else value]
    args += ["--json"] * report.as_json
    done = core.run(args)
    if done.returncode:
        why = (done.stderr or done.stdout).strip()[-2000:]
        if done.returncode == 2 and samples:
            why += "\n\nOr name one of these games in sdk/samples: " + ", ".join(samples)
        report.fail(options.scene or "render", why, "", core.USAGE if done.returncode == 2 else core.FAILED)
    elif report.as_json:
        report.data["render"] = json.loads(done.stdout)
    else:
        report.line(done.stdout.strip())
