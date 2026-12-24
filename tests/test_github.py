"""The connection to a GitHub organisation, against a stand-in."""
import json
import os
import unittest

from support import SandboxTest, tearDownModule  # noqa: F401

FAKE_GH = """import json, os, subprocess, sys
a, state = sys.argv[1:], os.environ["FAKE_GH"]
world = json.load(open(state))
world["calls"].append(a)
if a[0] == "api" and a[1].startswith("user/memberships"):
    print(json.dumps({"role": world["role"], "state": "active"}))
elif a[:2] == ["repo", "list"]:
    print(json.dumps(world["repos"]))
elif a[:2] == ["repo", "create"]:
    name = a[2].split("/")[1]
    world["repos"].append({"name": name, "visibility": "PRIVATE" if "--private" in a else "PUBLIC"})
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", os.path.join(world["remote"], a[2] + ".git")], check=True)
json.dump(world, open(state, "w"))
"""


class GitHub(SandboxTest):
    """Uses a stand-in for the `gh` program and a folder instead of github.com."""

    def setUp(self):
        super().setUp()
        folder = self.box.top / "bin"
        folder.mkdir()
        (folder / "fake_gh.py").write_text(FAKE_GH, encoding="utf-8")
        self.state = self.box.top / "world.json"
        self.world(role="admin", repos=[])
        self.box.env.update(FAKE_GH=str(self.state), FAKE_GH_PROGRAM=str(folder / "fake_gh.py"))
        # The tool starts "gh" directly, so the stand-in is put in front of it inside the copied tool.
        self.box.replace("workspace/tool/devtool/github.py", 'core.run(["gh", *args])', 'core.run([__import__("sys").executable, __import__("os").environ["FAKE_GH_PROGRAM"], *args])')
        self.box.commit("workspace", "Use a stand-in")

    def world(self, **values):
        self.state.write_text(json.dumps({"remote": str(self.box.top / "remote"), "calls": [], **values}), encoding="utf-8")

    def calls(self, *start):
        return [c for c in json.loads(self.state.read_text())["calls"] if c[: len(start)] == list(start)]

    def test_never_guesses_and_never_changes_anything_while_planning(self):
        self.assertFinds("never guesses", "github", "plan", code=2)
        self.assertIn("Nothing was changed", self.assertGood("github", "plan", "--org", "ours"))
        self.assertEqual(self.calls("repo", "create"), [])
        self.assertEqual(self.box.git("base", "remote"), "")

    def test_refuses_the_wrong_place(self):
        self.world(role="member", repos=[])
        self.assertFinds("not an active owner", "github", "apply", "--org", "ours")
        self.world(role="admin", repos=[{"name": "somebody-elses", "visibility": "PRIVATE"}])
        self.assertFinds("wrong organisation", "github", "apply", "--org", "ours")
        self.world(role="admin", repos=[{"name": "base", "visibility": "PUBLIC"}])
        self.assertFinds("not private", "github", "apply", "--org", "ours")
        self.assertEqual(self.box.git("base", "remote"), "")

    def test_refuses_a_private_address_in_the_history(self):
        self.box.git("base", "-c", "user.email=me@example.org", "commit", "-q", "-s", "--allow-empty", "-m", "Oops")
        self.assertFinds("private e-mail address", "github", "apply", "--org", "ours")
        self.assertNotIn("base", [c[2].split("/")[1] for c in self.calls("repo", "create")])

    def test_apply_is_private_repeatable_and_leaves_local_repositories_alone(self):
        for _ in range(2):
            self.assertGood("github", "apply", "--org", "ours")
        created = self.calls("repo", "create")
        self.assertEqual([c[2] for c in created], ["ours/workspace", "ours/base", "ours/app"])
        self.assertTrue(all("--private" in c for c in created))
        self.assertEqual(len([c for c in self.calls("api", "-X", "PUT") if "enabled=false" in c]), 6)
        remote = self.box.top / "remote" / "ours" / "base.git"
        self.assertTrue(os.path.isdir(remote))
        self.assertEqual(self.box.git("base", "rev-parse", "origin/main"), self.box.git("base", "rev-parse", "HEAD"))
        self.assertEqual(self.box.git("notes", "remote"), "")


if __name__ == "__main__":
    unittest.main()
