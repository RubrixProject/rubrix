"""Hooks, task checkouts, recorded revisions, and new repositories."""
import unittest

from support import SandboxTest, tearDownModule  # noqa: F401


class Hooks(SandboxTest):
    def test_commits_are_checked(self):
        self.box.write("base/a.txt", "good\n")
        self.box.git("base", "add", "-A")
        self.assertIn("no sign-off", self.box.git("base", "commit", "-m", "Add a", ok=False))
        self.box.git("base", "commit", "-q", "-s", "-m", "Add a")
        self.box.write("base/b.txt", "gh" + "p_" + "a" * 36)
        self.box.git("base", "add", "-A")
        self.assertIn("looks like a secret", self.box.git("base", "commit", "-s", "-m", "Add b", ok=False))
        self.assertEqual(self.box.git("base", "log", "-1", "--format=%s"), "Add a")


class Tasks(SandboxTest):
    def test_a_task_is_a_separate_checkout(self):
        self.assertFinds("name the repositories", "task", "new", "one", code=2)
        self.assertGood("task", "new", "one", "--repos", "base")
        self.assertGood("task", "new", "two", "--repos", "base,app")
        inside = {"tool": "tasks/one/workspace", "where": "tasks/one/base"}
        code, data = self.box.json("status", **inside)
        self.assertEqual({r["name"]: r["branch"] for r in data["repos"]}, {"workspace": "(detached)", "base": "one", "app": "(detached)"})
        self.assertEqual([t["slot"] for t in self.box.json("task", "list")[1]["tasks"]], [1, 2])
        self.assertIn("ports from 41100", self.assertGood("status", **inside))
        # The other repositories are for reading.
        self.box.write("tasks/one/app/x.txt", "x")
        self.box.git("../main/tasks/one/app", "add", "-A")
        self.assertIn("did not plan changes", self.box.git("../main/tasks/one/app", "commit", "-s", "-m", "No", ok=False))
        self.assertFinds("uncommitted changes", "task", "remove", "one")
        self.box.git("tasks/one/app", "rm", "-q", "-f", "x.txt")
        # Work must be merged before the checkout can go.
        self.box.write("tasks/one/base/new.txt", "new\n")
        self.box.commit("tasks/one/base", "Add new")
        self.assertFinds("commits that are not in main", "task", "remove", "one")
        self.box.git("base", "merge", "-q", "one")
        self.box.write("tasks/one/mine.txt", "x")
        self.assertFinds("no tool created: mine.txt", "task", "remove", "one")
        (self.box.root / "tasks/one/mine.txt").unlink()
        self.box.write("tasks/one/build/cargo/x", "x")
        self.assertGood("task", "remove", "one")
        self.assertFalse((self.box.root / "tasks/one").exists())
        self.assertTrue((self.box.root / "base/new.txt").exists())
        self.assertNotIn("one", self.box.git("base", "branch", "--list", "one"))
        self.assertGood("task", "remove", "two", "--discard")

    def test_recorded_revisions_can_be_restored(self):
        self.assertIn("no revisions are recorded", self.assertGood("lock"))
        self.box.write("base/loose.txt", "x")
        self.assertFinds("uncommitted changes", "lock", "write")
        self.box.commit("base", "Add loose")
        self.assertGood("lock", "write")
        then = self.box.git("base", "rev-parse", "HEAD")
        self.box.write("base/later.txt", "x")
        self.box.commit("base", "Add later")
        self.assertIn("base: 1 commits after", self.assertGood("lock", "check"))
        self.assertGood("task", "new", "old", "--at-lock")
        self.assertEqual(self.box.git("tasks/old/base", "rev-parse", "HEAD"), then)
        self.assertFalse((self.box.root / "tasks/old/base/later.txt").exists())
        self.assertGood("task", "remove", "old")


class NewRepository(SandboxTest):
    def test_a_planned_repository_becomes_real(self):
        self.assertFinds("describe the repository", "repo", "new", "unknown", code=2)
        self.assertGood("repo", "new", "later")
        self.assertGood("check", "later")
        self.assertGood("doctor")
        self.assertGood("deps", "later")
        self.assertIn('[repos.later]\nstate = "active"', (self.box.root / "workspace/workspace.toml").read_text(encoding="utf-8"))
        self.assertFinds("exists already", "repo", "new", "later", code=2)


if __name__ == "__main__":
    unittest.main()
