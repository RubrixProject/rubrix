"""Drawing scenes, models and games into files."""
import shutil
import unittest
from pathlib import Path

from support import HERE, REPO, SandboxTest, tearDownModule  # noqa: F401

# Stands for the real program: writes down what it was asked to do.
RENDER = """fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let after = |name: &str| args.iter().position(|a| a == name).map(|i| args[i + 1].clone());
    if args[0].is_empty() {
        eprintln!("There are: cube");
        std::process::exit(2);
    }
    let mut text = format!("{} on {}, {}", args[0], after("--backend").unwrap(), after("--size").unwrap());
    if let (Some(count), Some(seed)) = (after("--count"), after("--seed")) {
        text += &format!(", {count} objects, seed {seed}");
    }
    if let (Some(pace), Some(detail), Some(turn)) = (after("--pace"), after("--detail"), after("--turn")) {
        text += &format!(", every {pace} ms, detail {detail}, turned by {turn}");
    }
    if let (Some(from), Some(eye), Some(look)) = (after("--from"), after("--eye"), after("--look")) {
        text += &format!(", after {from} s, seen from {eye} towards {look}");
    }
    if args[0].ends_with(".wasm") {
        let found = |path: &str| if std::path::Path::new(path).exists() { "found" } else { "missing" };
        text = format!("game {}, host {}", found(&args[0]), found(&after("--host").unwrap()));
        let asked = ["--argument", "--ticks", "--every", "--scenery", "--series"].map(|name| after(name).unwrap_or("-".into()));
        text += &format!(", {}, {}", asked.join(" "), if args.iter().any(|a| a == "--again") { "again" } else { "once" });
    }
    if args[0] == "broken" {
        eprintln!("the card failed");
        std::process::exit(1);
    }
    std::fs::write(after("--out").unwrap(), &text).unwrap();
    if args.iter().any(|a| a == "--json") {
        println!("{{\\"text\\": \\"{text}\\"}}");
    } else {
        println!("{text}");
    }
}
"""


class Pictures(SandboxTest):
    def prepare(self, *repos: str) -> None:
        """An `engine` with programs that only say what they were asked to do."""
        manifest = (self.box.root / "workspace/workspace.toml").read_text(encoding="utf-8")
        self.box.write("workspace/workspace.toml", manifest + "".join(REPO.format(name=n, state="active", kind="rust", purpose="pictures", depends_on="[]") for n in repos))
        self.assertFinds("missing from the checkout", "render", "cube", code=3)
        for name in repos:
            (self.box.root / name).mkdir()
            self.box.git(name, "init", "-q")
            shutil.copy(HERE / "templates/rust/Cargo.toml", self.box.root / name)
        self.assertGood("bootstrap")
        self.box.crate("engine", "pictures", RENDER, main=True)
        self.box.write("engine/crates/pictures/src/host.rs", "fn main() {}\n")
        programs = "".join(f'[[bin]]\nname = "{name}"\npath = "src/{file}.rs"\n\n' for name, file in (("render", "main"), ("player", "host")))
        self.box.replace("engine/crates/pictures/Cargo.toml", "[lints]", programs + "[lints]")
        (self.box.root / "build/pictures").mkdir(parents=True)

    def test_a_sample_game_is_built_and_drawn(self):
        self.prepare("engine", "sdk")
        self.box.crate("sdk", "tiny-game", "pub fn value() -> u32 {\n    1\n}\n")
        self.box.replace("sdk/crates/tiny-game/Cargo.toml", "[lints]", '[lib]\ncrate-type = ["cdylib"]\n\n[lints]')
        (self.box.root / "sdk/crates").rename(self.box.root / "sdk/samples")
        self.box.replace("sdk/Cargo.toml", "crates/*", "samples/*")

        self.assertIn("game found, host found, - - - - -, once", self.assertGood("render", "tiny-game"))
        self.assertTrue((self.box.root / "build/pictures/tiny-game-dx12.png").exists())
        said = self.assertGood("render", "tiny-game", "--argument", "units=5", "--ticks", "7", "--every", "3", "--scenery", "none", "--series", "4", "--again")
        self.assertIn("game found, host found, units=5 7 3 none 4, again", said)
        # Whatever is no game is a scene.
        self.assertIn("cube on dx12", self.assertGood("render", "cube"))
        self.assertFinds("one of these games in sdk/samples: tiny-game", "render", code=2)
        self.box.write("sdk/samples/tiny-game/src/lib.rs", "mistake\n")
        self.assertFinds("build tiny-game failed", "render", "tiny-game")

    def test_render_builds_the_program_and_keeps_the_picture(self):
        self.prepare("engine")
        self.assertIn("cube on warp, 1280x720", self.assertGood("render", "cube", "--backend", "warp"))
        self.assertEqual((self.box.root / "build/pictures/cube-warp.png").read_text(), "cube on warp, 1280x720")
        code, data = self.box.json("render", "cube", "--size", "64x64", "--out", "mine.png")
        self.assertEqual((code, data["render"]), (0, {"text": "cube on dx12, 64x64"}))
        self.assertTrue((self.box.root / "mine.png").exists())
        self.assertIn("cube on dx12, 1280x720, 70 objects, seed 3", self.assertGood("render", "cube", "--count", "70", "--seed", "3"))

        said = self.assertGood("render", "cube", "--from", "2", "--eye", "-3", "1.7", "20", "--look", "0", "1", "-5")
        self.assertIn("after 2.0 s, seen from -3.0,1.7,20.0 towards 0.0,1.0,-5.0", said)
        self.assertFinds("expected 3 arguments", "render", "cube", "--eye", "1", "2", code=2)

        # A file is found from the folder where somebody typed its name, and gives the picture its name.
        said = self.assertGood("render", "models/my chair.glb", "--pace", "4", "--detail", "0.5", "--turn", "-20")
        self.assertIn("my chair.glb on dx12", said)
        self.assertIn("every 4.0 ms, detail 0.5, turned by -20.0", said)
        self.assertTrue(Path(said.split(" on dx12")[0].strip().splitlines()[-1]).is_absolute(), said)
        self.assertTrue((self.box.root / "build/pictures/my chair-dx12.png").exists())

        self.assertFinds("the card failed", "render", "broken", code=1)
        self.assertFinds("There are: cube", "render", code=2)
        self.box.write("engine/crates/pictures/src/main.rs", "mistake\n")
        self.assertFinds("build render failed", "render", "cube")


if __name__ == "__main__":
    unittest.main()
