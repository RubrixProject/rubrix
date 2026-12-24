"""Exercise the actual dependency resolver against independent local Git repositories."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HOME))
import prepare


class Propagation(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.top=Path(tmp.name).resolve()
        self.remotes=self.top/"upstream"
        self.remotes.mkdir()
        self.pins={}
        for repo, needs in prepare.NEEDS.items():
            if repo=="workspace": continue
            folder=self.remotes/repo
            folder.mkdir()
            prepare.git(folder,"init","-q","-b","main")
            prepare.git(folder,"config","user.name","Rubrix Test")
            prepare.git(folder,"config","user.email","test@example.invalid")
            (folder/"sources.json").write_text(json.dumps({dep:self.pins[dep] for dep in needs}))
            self.commit(repo)

    def commit(self,name):
        folder=self.remotes/name
        prepare.git(folder,"add",".")
        prepare.git(folder,"commit","-qs","-m","Test source set")
        self.pins[name]=prepare.git(folder,"rev-parse","HEAD")

    def checkout(self,tag):
        root=self.top/tag
        root.mkdir()
        prepare.prepare("workspace",self.pins,root,self.remotes)

    def test_only_affected_components_move_and_mixed_locks_fail(self):
        initial=self.pins.copy()
        engine=self.remotes/"engine"
        prepare.git(engine,"switch","-qc","experiment")
        (engine/"api").write_text("candidate")
        self.commit("engine")
        self.assertEqual(prepare.latest("workspace",self.remotes),initial)
        prepare.git(engine,"switch","-q","main")
        prepare.git(engine,"merge","--ff-only","experiment")
        # A local feature merge alone cannot change the approved integrated checkout.
        with self.assertRaisesRegex(ValueError,"requires engine"):
            self.checkout("incomplete")
        for name in ("studio","launcher"):
            target=self.remotes/name
            pins=prepare.latest(name,self.remotes)
            before=prepare.read(target,name)
            self.assertEqual({key for key in pins if before[key]!=pins[key]},{"engine"})
            (target/"sources.json").write_text(json.dumps(pins))
            self.commit(name)
        self.assertEqual({r for r in initial if initial[r]!=self.pins[r]},{"studio","launcher","engine"})
        self.checkout("complete")
        rollback=self.top/"rollback"
        rollback.mkdir()
        prepare.prepare("workspace",initial,rollback,self.remotes)
        self.assertEqual(prepare.git(rollback/"engine","rev-parse","HEAD"),initial["engine"])
        # Bad source code must fail the same locked Cargo build used by a PR.
        root=self.top/"complete"
        (root/"engine/api").write_text("compile_error!(\"incompatible interface\");")
        (root/"studio/Cargo.toml").write_text('[package]\nname="probe"\nversion="0.1.0"\nedition="2021"\n')
        (root/"studio/src").mkdir()
        (root/"studio/src/lib.rs").write_text('include!("../../engine/api");')
        def cargo(*args):
            return subprocess.run(["cargo",*args,"--offline"],cwd=root/"studio",capture_output=True,timeout=60)
        self.assertEqual(cargo("generate-lockfile").returncode,0)
        failed=cargo("build","--locked")
        self.assertNotEqual(failed.returncode,0)
        self.assertIn(b"incompatible interface",failed.stderr)
        (root/"engine/api").write_text("pub fn works() {}")
        self.assertEqual(cargo("build","--locked").returncode,0)
        with self.assertRaisesRegex(ValueError,"need clean"):
            prepare.prepare("launcher",prepare.read(root/"launcher","launcher"),root)
        self.assertEqual((root/"engine/api").read_text(),"pub fn works() {}")

    def test_unpinned_or_unrelated_sources_are_rejected(self):
        for pins in ({"contracts":"main"},{"../outside":"1"*40},{"sdk":"1"*40},{}):
            with self.assertRaises(ValueError):
                prepare.valid("sdk",pins)


if __name__=="__main__":
    unittest.main()
