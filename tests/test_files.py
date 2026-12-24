"""File checks, shared files, layout, cleaning, and commands that must refuse to pretend."""
import unittest

from support import SandboxTest, tearDownModule  # noqa: F401


class Honest(SandboxTest):
    def test_commands_that_cannot_do_their_job_fail(self):
        self.assertFinds("not available yet", "package", code=5)
        self.assertFinds("unknown command", "nonsense", code=2)
        self.assertFinds("nothing was tested", "test", "base", code=4)
        self.assertFinds("nothing to build", "build", code=4)
        self.assertFinds("planned", "check", "later", code=5)
        self.assertFinds("no repository with this name", "check", "typo", code=2)

    def test_json_says_the_same_as_the_exit_code(self):
        code, data = self.box.json("status")
        self.assertEqual((code, data["exit_code"], data["ok"], data["phase"]), (0, 0, True, "testing"))
        self.assertEqual([r["name"] for r in data["repos"]], ["workspace", "base", "app", "notes"])
        code, data = self.box.json("package")
        self.assertEqual((code, data["exit_code"], data["ok"]), (5, 5, False))


class Files(SandboxTest):
    def test_finds_what_must_not_be_committed(self):
        self.assertGood("check", "--all")
        cases = {
            "secret": ("a.txt", "token gh" + "p_" + "a" * 36),
            "user folder": ("b.txt", "see C:" + "\\Users\\somebody\\file"),
            "must not be in Git": ("c.pem", "x"),
            "larger than": ("d.txt", "x" * 1_100_000),
            "link goes nowhere": ("e.md", "[a](missing.md)"),
            "leaves the repository": ("f.md", "[a](../app/README.md)"),
            "no heading for #nope": ("g.md", "# Title\n[a](#nope)"),
            "does not exist": ("h.md", "`app/docs/missing.md`"),
            "D-9999": ("i.md", "see D-9999"),
        }
        for needle, (name, text) in cases.items():
            with self.subTest(needle):
                path = self.box.write(f"base/{name}", text)
                self.assertFinds(needle, "check", "base")
                path.unlink()
        self.box.write("base/good.md", "# A title: with signs\n[a](#a-title-with-signs) [b](README.md) `app/README.md` D-0001\n```\n[code](nowhere.md)\n```\n")
        self.assertGood("check", "base")

    def test_ignored_creator_key_is_still_reported(self):
        self.box.write("base/profile/signing.pk8", "dummy")
        self.assertIn("signing.pk8", self.box.git("base", "check-ignore", "profile/signing.pk8"))
        self.assertFinds("must not be in Git", "check", "base")

    def test_unchangeable_files_are_guarded(self):
        self.box.write("notes/report.md", "original")
        self.box.write("notes/SHA256SUMS", "0682c5f2076f099c34cfdd15a9e063849ed437a49677e6fcc5b4198c76575be5 *report.md\n")
        self.assertGood("check", "notes")
        self.box.write("notes/report.md", "changed")
        self.assertFinds("must stay as it was", "check", "notes")

    def test_shared_files_are_repaired(self):
        self.assertGood("bootstrap", "--check")
        self.box.write("base/CLAUDE.md", "something else\n")
        self.box.write("AGENTS.md", "something else\n")
        self.assertFinds("base/CLAUDE.md: differs", "bootstrap", "--check")
        self.assertGood("bootstrap")
        self.assertGood("bootstrap", "--check")


class Layout(SandboxTest):
    def test_doctor_sees_a_wrong_layout(self):
        self.assertGood("doctor")
        self.box.git("app", "init", "-q", "crates/inner")
        self.assertFinds("holds another repository", "doctor")
        self.box.git("app", "init", "-q", str(self.box.root / "stranger"))
        self.assertFinds("does not know", "doctor")
        self.box.git("notes", "remote", "add", "origin", "https://example.org/x")
        self.assertFinds("local only, but has a remote", "doctor")
        self.box.git("app", "init", "-q", str(self.box.root))
        self.assertFinds("must not be a repository itself", "doctor")

    def test_another_computer_has_no_local_repository(self):
        (self.box.root / "notes").rename(self.box.top / "notes")
        self.assertGood("doctor")
        self.assertGood("check")
        self.assertFinds("not on this computer", "check", "notes", code=3)
        (self.box.root / "app").rename(self.box.top / "app")
        self.assertFinds("app: missing from this checkout", "doctor", code=3)
        self.assertFinds("names no GitHub organisation", "bootstrap", code=3)

    def test_clean_deletes_only_build_output(self):
        kept = self.box.write("app/keep.txt", "x")
        self.box.write("build/cargo/debug/incremental/a/b", "x" * 1000)
        self.box.write("build/cargo/debug/deps/c", "x" * 1000)
        self.assertIn("Nothing deleted", self.assertGood("clean"))
        self.assertIn("Would delete", self.assertGood("clean", "incremental"))
        self.assertTrue((self.box.root / "build/cargo/debug/incremental").exists())
        self.assertGood("clean", "incremental", "--yes")
        self.assertFalse((self.box.root / "build/cargo/debug/incremental").exists())
        self.assertTrue((self.box.root / "build/cargo/debug/deps/c").exists())
        self.assertGood("clean", "all", "--yes")
        self.assertFalse((self.box.root / "build").exists())
        self.assertTrue(kept.exists())

    def test_nothing_outside_a_build_folder_can_be_deleted(self):
        import sys

        from support import HERE

        sys.path.insert(0, str(HERE / "tool"))
        from devtool import core, disk

        ws = core.Workspace(self.box.root / "workspace")
        for path in (self.box.root / "app", self.box.root, self.box.root / "build" / ".." / "app"):
            (self.box.root / "build").mkdir(exist_ok=True)
            with self.assertRaises(core.Stop):
                disk.remove_generated(ws, path)
        self.assertTrue((self.box.root / "app" / "README.md").exists())

    def test_disk_reports_and_warns(self):
        self.box.write("build/cargo/debug/x", "x" * 2_000_000)
        code, data = self.box.json("disk")
        self.assertEqual((code, data["generated"]["build"]), (0, 2_000_000))
        self.box.write("dev.local.toml", "[storage]\nbuild_warn = 0.001\n")
        self.assertIn("above the 0.001 GB warning level", self.assertGood("disk"))


if __name__ == "__main__":
    unittest.main()
