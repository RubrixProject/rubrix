"""dev check and dev test with real cargo runs."""
import unittest

from support import SandboxTest, tearDownModule  # noqa: F401


class RealCargo(SandboxTest):
    crates = True

    def test_checks_and_tests_find_mistakes(self):
        text = self.assertGood("check", "--all")
        self.assertIn("ok    app: clippy", text)
        self.assertTrue((self.box.root / "build/cargo/debug").is_dir())
        self.assertFalse((self.box.root / "app/target").exists())
        self.box.write("base/crates/leaf/src/lib.rs", "pub fn value() -> u32 {\n    Some(1).unwrap()\n}\n")
        self.assertFinds("unwrap", "check", "base")
        self.box.write("base/crates/leaf/src/lib.rs", "pub fn value() -> u32 { 1 }\n")
        self.assertFinds("base: format failed", "check", "base")
        body = "pub fn value() -> u32 {{\n    1\n}}\n\n#[test]\nfn right() {{\n    assert_eq!(value(), {n});\n}}\n\n#[cfg(test)]\nmod slow {{\n    #[test]\n    #[ignore = \"slow\"]\n    fn waits() {{\n        panic!(\"the slow test ran\");\n    }}\n}}\n"
        self.box.write("base/crates/leaf/src/lib.rs", body.format(n=1))
        self.assertGood("test", "base")
        self.assertFinds("the slow test ran", "test", "base", "--suite", "slow")
        self.box.write("base/crates/leaf/src/lib.rs", body.format(n=2))
        self.assertFinds("base: tests failed", "test", "base")


if __name__ == "__main__":
    unittest.main()
