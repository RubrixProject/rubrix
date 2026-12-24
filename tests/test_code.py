"""Finding what a change affects, and the dependency rules."""
import sys
import unittest
from unittest.mock import patch

from support import HERE, SandboxTest, tearDownModule  # noqa: F401

sys.path.insert(0, str(HERE / "tool"))
from devtool.advisories import concerns  # noqa: E402
from devtool.deps import acceptable  # noqa: E402


class Affected(SandboxTest):
    crates = True

    def crates_for(self, *args):
        code, data = self.box.json("check", "--plan", *args)
        self.assertEqual(code, 0, data)
        return {n: sorted(p["crates"]) for n, p in data["plan"].items() if p["crates"]}, data["other_users"]

    def test_only_what_changed_and_its_users(self):
        self.assertEqual(self.crates_for(), ({}, []))
        self.box.write("base/crates/leaf/notes.md", "text\n")
        self.assertEqual(self.crates_for(), ({}, []))
        self.box.replace("base/crates/middle/src/lib.rs", "* 2", "* 3")
        self.assertEqual(self.crates_for(), ({"base": ["middle"]}, []))
        self.box.replace("base/crates/leaf/src/lib.rs", "1", "2")
        self.assertEqual(self.crates_for("base"), ({"base": ["leaf", "middle"]}, ["app/program"]))
        self.assertEqual(self.crates_for("base", "--dependents")[0], {"base": ["leaf", "middle"], "app": ["program"]})
        self.box.git("base", "checkout", "-q", "-b", "work")
        self.box.commit("base", "Change leaf")
        self.assertEqual(self.crates_for("base")[0], {"base": ["leaf", "middle"]})  # committed on a branch still counts
        self.box.replace("app/Cargo.toml", "# No crates", "# Any crates")
        self.assertEqual(self.crates_for("app")[0], {"app": ["program"]})

    def test_borders_between_repositories(self):
        self.assertGood("deps")
        self.box.replace("app/Cargo.toml", ', version = "0.1.0" }', " }")
        self.assertFinds("needs a version next to the path", "deps")
        self.box.git("app", "checkout", "-q", "--", ".")
        self.box.replace("base/Cargo.toml", "[workspace.dependencies]\n", '[workspace.dependencies]\nprogram = { path = "../app/crates/program", version = "0.1.0" }\n')
        self.assertFinds("base may not depend on app", "deps")
        self.assertFinds("base may not depend on app", "check", "base")
        self.box.git("base", "checkout", "-q", "--", ".")
        for line, needle in (('unknown = "1"', "not in the shared list"), ('approved = "=1.0.1"', "differs from the approved"), ('loose = "1"', "needs an exact version")):
            self.box.replace("base/Cargo.toml", "[workspace.dependencies]\n", f"[workspace.dependencies]\n{line}\n")
            self.assertFinds(needle, "deps", "base")
            self.box.git("base", "checkout", "-q", "--", ".")
        self.box.replace("base/crates/leaf/Cargo.toml", "[dependencies]\n", '[dependencies]\nmiddle = { path = "../middle" }\n')
        self.assertFinds("declared here instead of", "deps", "base")
        self.box.git("base", "checkout", "-q", "--", ".")
        self.box.replace("base/Cargo.toml", 'unsafe_code = "deny"', 'unsafe_code = "allow"')
        self.assertFinds("[workspace.lints] differs", "deps", "base")
        self.box.replace("workspace/workspace.toml", 'purpose = "base for tests"\nlicence = "MIT"\ndepends_on = []', 'purpose = "base for tests"\nlicence = "MIT"\ndepends_on = ["app"]')
        self.assertFinds("in a circle", "deps")

    def test_different_locked_versions_are_reported(self):
        for repo, version in (("base", "1.2.0"), ("app", "1.10.0")):
            self.box.write(f"{repo}/Cargo.lock", f'version = 4\n\n[[package]]\nname = "outside"\nversion = "{version}"\nsource = "registry+https://github.com/rust-lang/crates.io-index"\n')
        self.assertIn("in base: cargo update -p outside --precise 1.10.0", self.box.dev("deps")[1])


class Verification(SandboxTest):
    def test_fetch_failure_stops_before_offline_audit(self):
        from devtool import cargo, core
        self.box.write("base/Cargo.lock", "version = 4\n")
        ws = core.Workspace(self.box.root / "workspace")
        report = core.Report(as_json=True)
        with patch.object(core, "step", return_value=False) as step, patch("devtool.deps.examine") as audit:
            cargo.verify(ws, None, report)
        step.assert_called_once_with(ws, report, "base", "fetch locked dependencies",
                                     ["cargo", "fetch", "--locked"], self.box.root / "base", timeout=600)
        audit.assert_not_called()


class Licences(unittest.TestCase):
    def test_expressions(self):
        allowed = {"MIT", "Apache-2.0", "Apache-2.0 WITH LLVM-exception", "Unicode-3.0"}
        for good in ("MIT", "MIT/Apache-2.0", "GPL-3.0 OR MIT", "(MIT OR Apache-2.0) AND Unicode-3.0", "Apache-2.0 WITH LLVM-exception OR GPL-2.0"):
            self.assertTrue(acceptable(good, allowed), good)
        for bad in ("", "GPL-3.0", "MIT AND GPL-3.0", "(MIT OR Apache-2.0) AND GPL-3.0", "MPL-2.0 OR LGPL-3.0"):
            self.assertFalse(acceptable(bad, allowed), bad)


class Advisories(SandboxTest):
    def test_known_problems_are_found(self):
        affected = {"package": {"name": "leaky", "ecosystem": "crates.io"}, "ranges": [{"type": "SEMVER", "events": [{"introduced": "0"}, {"fixed": "1.2.1"}]}]}
        old = {**affected, "database_specific": {"informational": "unmaintained"}}
        self.box.advisories(
            {"id": "GHSA-1", "aliases": ["RUSTSEC-1"], "summary": "the same again", "affected": [affected]},
            {"id": "RUSTSEC-1", "aliases": ["CVE-1"], "summary": "it leaks", "affected": [affected]},
            {"id": "RUSTSEC-2", "summary": "nobody cares for it", "affected": [old]},
            {"id": "RUSTSEC-3", "summary": "was a mistake", "withdrawn": "2026-01-01", "affected": [affected]},
        )
        lock = 'version = 4\n[[package]]\nname = "leaky"\nversion = "{}"\nsource = "registry+https://github.com/rust-lang/crates.io-index"\n'
        self.box.write("base/Cargo.lock", lock.format("1.2.0"))
        code, data = self.box.json("deps", "base", "--advisories")
        found = [(p["level"], p["cause"]) for p in data["problems"] if p["subject"] == "leaky"]
        self.assertEqual(code, 1)
        self.assertEqual(found, [("fail", "1.2.0, used in base: it leaks (RUSTSEC-1)"), ("warn", "1.2.0, used in base: nobody cares for it (RUSTSEC-2)")])
        self.box.write("base/Cargo.lock", lock.format("1.2.1").replace("leaky", "tight"))
        self.assertIn("no known problem in 1 crates", self.assertGood("deps", "base", "--advisories"))

    def test_versions_are_compared_as_cargo_does(self):
        def hit(version, *events):
            return concerns({"ranges": [{"type": "SEMVER", "events": [{k: v} for k, v in events]}]}, version)

        twice = (("introduced", "0"), ("fixed", "1.10.0"), ("introduced", "2.0.0"), ("fixed", "2.0.3"))
        self.assertEqual([hit(v, *twice) for v in ("1.9.0", "1.10.0", "2.0.2", "2.0.3")], [True, False, True, False])
        self.assertTrue(hit("1.0.0-beta.2", ("introduced", "0.0.0-0"), ("fixed", "1.0.0-beta.11")))
        self.assertFalse(hit("1.0.0", ("introduced", "0.0.0-0"), ("fixed", "1.0.0-beta.11")))
        self.assertEqual([hit(v, ("introduced", "1.0.0"), ("last_affected", "1.5.0")) for v in ("0.9.0", "1.5.0", "1.5.1")], [False, True, False])


if __name__ == "__main__":
    unittest.main()
