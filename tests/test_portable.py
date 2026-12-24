"""The program for other computers: one file that needs nothing and tells nothing about this computer."""
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from support import HERE, HIDDEN, REPO, SandboxTest, tearDownModule  # noqa: F401

sys.path.insert(0, str(HERE / "tool"))
from devtool.portable import licences, tells  # noqa: E402

PROGRAM = """fn main() {
    println!("made from {}", option_env!("SOURCE_REVISION").unwrap_or("nothing"));
    println!("with {}", tells::place());
    print!("{}", include_str!(env!("LICENCES")));
}
"""
# What `cargo metadata` says, as far as we look at it. "used" and "macros" are in the program or run while it is built.
USES = {"program": [("used", None), ("macros", None), ("tested", "dev")], "used": [("below", None)], "macros": [("hidden", None)]}


class Portable(SandboxTest):
    def prepare(self) -> None:
        manifest = (self.box.root / "workspace/workspace.toml").read_text(encoding="utf-8")
        self.box.write("workspace/workspace.toml", manifest + REPO.format(name="engine", state="active", kind="rust", purpose="x", depends_on='["base"]'))
        (self.box.root / "engine").mkdir()
        self.box.git("engine", "init", "-q")
        shutil.copy(HERE / "templates/rust/Cargo.toml", self.box.root / "engine")
        self.assertGood("bootstrap")
        # The compiler puts the whole path of a file of another repository into the program.
        self.box.crate("base", "tells", "pub fn place() -> &'static str {\n    file!()\n}\n")
        self.box.crate("engine", "graphics-check", PROGRAM, {"tells": 'path = "../base/crates/tells", version = "0.1.0"'}, main=True)
        self.box.replace("engine/crates/graphics-check/Cargo.toml", "[lints]", "[features]\nlicences = []\n\n[lints]")
        self.box.commit("engine", "Start")

    @unittest.skipUnless(HIDDEN, "it measures Windows computers")
    def test_the_file_is_built_and_examined(self):
        self.prepare()
        file = self.box.root / "build/graphics-check/graphics-check.exe"
        said = lambda: subprocess.run([file], capture_output=True, text=True, **HIDDEN).stdout  # noqa: E731
        # Cargo writes its lock file, which is a change until somebody commits it.
        self.assertIn("needs nothing but Windows", self.assertGood("graphics-check"))
        revision = self.box.git("engine", "rev-parse", "HEAD")[:12]
        self.assertIn(f"made from {revision}-changed\nwith .\\base\\crates\\tells\\src\\lib.rs\nThis program contains the Rust standard library", said())
        self.box.commit("engine", "Lock")
        code, data = self.box.json("graphics-check")
        self.assertEqual((code, data["program"]["file"], data["program"]["bytes"]), (0, "build/graphics-check/graphics-check.exe", file.stat().st_size))
        self.assertIn(f"made from {data['program']['source']}\n", said())
        self.assertNotIn("changed", said())

        # Whatever is wrong with the next one, the good file stays.
        good, source = file.read_bytes(), "engine/crates/graphics-check/src/main.rs"
        self.box.write(source, PROGRAM.replace("nothing", '").len(), env!("CARGO_MANIFEST_DIR"), ("').replace("made from {}", "made from {} {} {}"))
        self.assertFinds("contains the name of a folder on this computer", "graphics-check")
        foreign = '#![allow(unsafe_code)]\n#[link(name = "comctl32")]\nunsafe extern "system" {\n    fn InitCommonControls();\n}\n'
        call = "    // SAFETY: it has no conditions.\n    unsafe { InitCommonControls() };\n}\n"
        self.box.write(source, foreign + PROGRAM.removesuffix("}\n") + call)
        self.assertFinds("it needs comctl32.dll, which other computers may not have", "graphics-check")
        self.box.write(source, "mistake\n")
        self.assertFinds("build graphics-check failed", "graphics-check")
        self.assertEqual(file.read_bytes(), good)

    def test_names_of_folders_are_found_in_every_form(self):
        for text in ("D:/People/Somebody", "d:\\people\\SOMEBODY\\file"):
            for code in ("utf-8", "utf-16-le"):
                self.assertEqual(len(tells(b"\x01" + text.encode(code), [Path("D:/People/Somebody")])), 1, (text, code))
        self.assertEqual(tells(b"D:/People/Someone", [Path("D:/People/Somebody")]), [])

    def test_licences_of_everything_inside_are_collected_once(self):
        folder = self.box.top / "libraries"
        packages, nodes = [], []
        for name in ("program", "used", "below", "macros", "hidden", "tested"):  # the first two are ours, and one contains a font
            (folder / name).mkdir(parents=True)
            kind = "proc-macro" if name == "macros" else "lib"
            packages.append({"id": name, "name": name, "version": "1.0.0", "license": "MIT", "source": None if name in ("program", "used") else "registry", "manifest_path": str(folder / name / "Cargo.toml"), "targets": [{"kind": [kind]}]})
            nodes.append({"id": name, "deps": [{"pkg": other, "dep_kinds": [{"kind": kind}]} for other, kind in USES.get(name, [])]})
            if name != "program":
                (folder / name / "LICENSE-MIT").write_text(f"Do what you want,\n{'but' if name in ('used', 'below') else 'or'} say who made it.", encoding="utf-8")
        (folder / "below" / "NOTICE").write_text("Made by somebody.", encoding="utf-8")
        text = licences({"packages": packages, "resolve": {"nodes": nodes}}, "program")
        self.assertIn("these libraries:\n\nbelow 1.0.0: MIT\nused 1.0.0: MIT\n\n---", text)
        self.assertIn("For below, used:\n\nDo what you want,\nbut say who made it.\n", text)
        self.assertIn("For below:\n\nMade by somebody.\n", text)
        self.assertEqual((text.count("For "), "macros" in text, "tested" in text, "hidden" in text), (2, False, False, False))


if __name__ == "__main__":
    unittest.main()
