"""Build folders of several checkouts, and tests that never end. Real cargo runs."""
import re
import subprocess
import unittest

from support import HIDDEN, SandboxTest, tearDownModule  # noqa: F401


class RealBuilds(SandboxTest):
    crates = True

    def output(self, checkout):
        done = subprocess.run([str(self.box.root / checkout / "build/cargo/debug/program")], capture_output=True, text=True, **HIDDEN)
        return done.stdout.strip()

    def test_two_checkouts_never_mix_their_programs(self):
        self.assertGood("build", "app")
        self.assertEqual(self.output("."), "1")
        self.assertGood("task", "new", "other", "--repos", "base")
        self.box.replace("tasks/other/base/crates/leaf/src/lib.rs", "1", "7")
        self.assertGood("build", "app", tool="tasks/other/workspace", where="tasks/other")
        self.assertEqual((self.output("tasks/other"), self.output(".")), ("7", "1"))
        self.assertGood("build", "app")
        self.assertEqual(self.output("."), "1")

    def test_a_hanging_test_is_stopped(self):
        self.box.write("base/crates/leaf/src/lib.rs", "pub fn value() -> u32 {\n    1\n}\n\n#[test]\nfn hangs() {\n    std::thread::sleep(std::time::Duration::from_secs(120));\n}\n")
        self.assertGood("build", "base")
        code, text = self.box.dev("test", "base", "--timeout", "12")
        self.assertEqual(code, 1, text)
        self.assertTrue(re.search(r"stopped after 12 s", text), text)


if __name__ == "__main__":
    unittest.main()
