"""Playing and measuring games."""
import shutil
import subprocess
import sys
import threading
import unittest
from pathlib import Path

from support import HERE, REPO, SandboxTest, tearDownModule  # noqa: F401

sys.path.insert(0, str(HERE / "tool"))
from devtool.core import Report  # noqa: E402
from devtool.games import follow, worse  # noqa: E402

# Stands for the real program: says what it was asked to do.
PLAYER = """fn main() {
    let args: Vec<String> = std::env::args().collect();
    let after = |name: &str| args.iter().position(|a| a == name).map(|i| args[i + 1].clone());
    let has = |name: &str| args.iter().any(|a| a == name);
    let found = std::path::Path::new(&args[1]).exists() && after("--host").is_some_and(|h| std::path::Path::new(&h).exists());
    let text = format!(
        "module {}, {} ticks, {}, {}, {}",
        if found { "found" } else { "missing" },
        after("--ticks").unwrap(),
        if has("--unprotected") { "open" } else { "sandbox" },
        after("--away").unwrap_or(if has("--window") { "window" } else { "no window" }.into())
            + if has("--silent") { " silent" } else { "" },
        after("--scenery").unwrap_or_default() + after("--count").as_deref().unwrap_or_default(),
    );
    if has("--json") {
        println!("{{\\"text\\": \\"{text}\\"}}");
    } else {
        println!("{text}");
    }
    std::process::exit(i32::from(after("--argument").as_deref() == Some("fail")));
}
"""

# Stands for the editor. With `wait` it stays open until nobody writes to it any more.
STUDIO = """fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args[0] == "wait" {
        std::io::read_to_string(std::io::stdin()).unwrap();
    } else if args[0].ends_with("missing") || args[1..3] != ["--away", "640x400"] {
        eprintln!("no such project");
        std::process::exit(1);
    }
}
"""


class Games(SandboxTest):
    def test_only_clear_regressions_count(self):
        before = {"same": {"median": 1.0}, "noise": {"median": 1.0}, "slow": {"median": 2.0}, "gone": {"median": 1.0}}
        now = {"same": {"median": 1.0}, "noise": {"median": 1.09}, "slow": {"median": 3.0}, "new": {"median": 9.0}}
        self.assertEqual(worse(now, before), {"slow": 0.5})

    def test_without_games_there_is_nothing_to_measure(self):
        self.assertFinds("no repository with this name", "kit", code=2)
        self.assertFinds("no repository with this name", "bench", code=2)
        self.assertFinds("no repository with this name", "run", "tiny", code=2)

    def test_run_builds_a_sample_and_plays_it(self):
        manifest = (self.box.root / "workspace/workspace.toml").read_text(encoding="utf-8")
        self.box.write("workspace/workspace.toml", manifest + "".join(REPO.format(name=n, state="active", kind="rust", purpose="games", depends_on="[]") for n in ("sdk", "engine")))
        for name in ("sdk", "engine"):
            (self.box.root / name).mkdir()
            self.box.git(name, "init", "-q")
            shutil.copy(HERE / "templates/rust/Cargo.toml", self.box.root / name)
        self.assertGood("bootstrap")
        self.box.crate("sdk", "tiny", "pub fn value() -> u32 {\n    1\n}\n")
        self.box.replace("sdk/crates/tiny/Cargo.toml", "[lints]", '[lib]\ncrate-type = ["cdylib"]\n\n[lints]')
        (self.box.root / "sdk/crates").rename(self.box.root / "sdk/samples")
        self.box.replace("sdk/Cargo.toml", "crates/*", "samples/*")
        self.box.crate("engine", "game-host", "fn main() {}\n", main=True)
        self.box.crate("engine", "run-game", PLAYER, main=True)
        self.box.crate("engine", "session", PLAYER, main=True)
        self.assertIn("module found, 8 ticks, sandbox, no window", self.assertGood("serve", "tiny", "--ticks", "8"))
        self.assertFinds("multiplayer session failed", "serve", "tiny", "--argument", "fail")
        self.assertFinds("room and network conditions need --join", "play", "tiny", "--room", "2", code=2)

        text = self.assertGood("run", "tiny", "--ticks", "3")
        self.assertIn("module found, 3 ticks, sandbox, no window,\n", text)
        code, data = self.box.json("run", "tiny", "--unprotected")
        self.assertEqual((code, data["events"]), (0, [{"text": "module found, 300 ticks, open, no window, "}]))
        # What stands around a game is written in its own manifest.
        with (self.box.root / "sdk/samples/tiny/Cargo.toml").open("a", encoding="utf-8") as manifest:
            manifest.write('\n[package.metadata.game]\nscenery = "town"\ncount = 7\n')
        self.box.crate("engine", "player", "fn main() {}\n", main=True)
        self.assertIn("module found, 0 ticks, sandbox, 64x64 silent, town7", self.assertGood("play", "tiny", "--away", "64x64", "--silent"))
        self.assertIn("sandbox, no window, floor\n", self.assertGood("run", "tiny", "--scenery", "floor"))
        self.assertFinds("the game failed", "run", "tiny", "--argument", "fail")
        self.assertFinds("name one of the samples: tiny", "run", "other", code=2)
        self.box.write("sdk/samples/tiny/src/lib.rs", "mistake\n")
        self.assertFinds("build tiny failed", "run", "tiny")

    def test_studio_gets_a_copy_of_everything_it_starts(self):
        manifest = (self.box.root / "workspace/workspace.toml").read_text(encoding="utf-8")
        names = ("sdk", "engine", "studio")
        self.box.write("workspace/workspace.toml", manifest + "".join(REPO.format(name=n, state="active", kind="rust", purpose="games", depends_on="[]") for n in names))
        for name in names:
            (self.box.root / name).mkdir()
            self.box.git(name, "init", "-q")
            shutil.copy(HERE / "templates/rust/Cargo.toml", self.box.root / name)
        self.assertGood("bootstrap")
        self.box.crate("sdk", "explorer", "")
        self.box.replace("sdk/crates/explorer/Cargo.toml", "[lints]", '[lib]\ncrate-type = ["cdylib"]\n\n[lints]')
        for name in ("session", "run-game", "game-host", "player", "render"):
            self.box.crate("engine", name, "fn main() {}\n", main=True)
        self.box.crate("studio", "kit", "fn main() {}\n", main=True)
        self.box.crate("studio", "rubrix-studio", STUDIO, main=True)
        code, data = self.box.json("studio", "island", "--away", "640x400")
        self.assertEqual((code, data["problems"]), (0, []))
        first = Path(data["executable"])
        self.assertEqual(first.parent, self.box.root / "build/studio/1")
        self.assertIn("explorer.wasm", [p.name for p in first.parent.iterdir()])
        self.assertEqual((first.parent / "explorer.wasm").read_bytes(), (self.box.root / "build/cargo/release/explorer.wasm").read_bytes())
        self.assertFinds("no such project", "studio", "missing", "--away", "640x400")
        # Somebody has it open while there is something new.
        self.box.replace("studio/crates/rubrix-studio/src/main.rs", "no such project", "no project")
        with first.open("rb") if sys.platform != "win32" else subprocess.Popen([first, "wait"], stdin=subprocess.PIPE) as open_editor:
            code, data = self.box.json("studio", "island", "--away", "640x400")
            if sys.platform == "win32":
                open_editor.communicate()
                self.assertEqual(Path(data["executable"]).parent, self.box.root / "build/studio/2")
        self.assertEqual(code, 0)

    def test_a_saved_source_builds_again_while_the_game_runs(self):
        source = self.box.write("game/lib.rs", "old")
        # Ends when it is asked to build a second time, or after 20 seconds.
        program = "import sys, time\nprint('playing', flush=True)\nfor _ in range(400):\n    time.sleep(0.05)\n    if open(sys.argv[1]).read() == 'built twice': sys.exit(0)\nsys.exit(9)"
        built = self.box.write("built", "")
        builds = []

        def rebuild():
            builds.append(source.read_text())
            built.write_text("built twice" if len(builds) == 2 else "once")
            source.write_text(f"saved again {len(builds)}") if len(builds) == 1 else None

        report = Report(as_json=True)
        threading.Timer(0.5, lambda: source.write_text("new text")).start()
        self.assertEqual(follow([sys.executable, "-c", program, built], report, rebuild, [source.parent]), 0)
        self.assertEqual(builds, ["new text", "saved again 1"])


if __name__ == "__main__":
    unittest.main()
