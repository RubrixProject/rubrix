"""The publication tools must fail closed without contacting GitHub during tests."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HOME=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HOME/"preview"))
import organization
import stage
import audit
from smoke import verify


class Administration(unittest.TestCase):
    def setUp(self):
        self.org={"id":7,"login":"RubrixProject","plan":{"name":"free"}}
        self.owner={"role":"admin","state":"active"}
        self.repos=[]
        self.writes=[]
        self.inherited = True

    def fake(self,method,endpoint,body=None):
        if method!="GET":
            self.writes.append((method,endpoint,body))
            return
        if endpoint=="user": return {"login":"owner"}
        if endpoint=="orgs/RubrixProject": return self.org
        if endpoint.startswith("user/memberships/"): return self.owner
        if endpoint.startswith("orgs/RubrixProject/repos?"): return self.repos
        if endpoint.endswith("/branches/main"): return {}
        if endpoint.endswith("/actions/permissions/selected-actions"):
            return dict(github_owned_allowed=self.inherited, verified_allowed=False, patterns_allowed=[])
        if "/rulesets?" in endpoint: return []
        raise AssertionError(endpoint)

    def test_owner_identity_and_isolation(self):
        with patch.object(organization,"api",self.fake):
            organization.configure("plan",None)
            self.assertRaises(RuntimeError,organization.configure,"private",None)
            self.org["plan"]["name"]="team"
            self.assertRaises(RuntimeError,organization.configure,"private","7")
            self.org["plan"]["name"]="free"
            self.owner["role"]="member"
            self.assertRaises(RuntimeError,organization.configure,"private","7")
            self.owner["role"]="admin"
            self.repos.append({"name":"unrelated"})
            self.assertRaises(RuntimeError,organization.configure,"private","7")
            self.assertEqual(self.writes,[])

    def test_exact_repository_allowlist_and_protections(self):
        with patch.object(organization,"api",self.fake):
            organization.configure("private","7")
            created=[data for method,_,data in self.writes if method=="POST"]
            self.assertTrue(all(d["private"] for d in created))
            self.assertEqual({d["name"] for d in created},
                             {"rubrix",".github","games","studio","engine","launcher","contracts","sdk"})
            self.writes.clear()
            self.repos=[dict(name=d["name"],owner=dict(id=7),default_branch="main",fork=False,
                             archived=False,visibility="public",private=False) for d in created]
            organization.configure("secure","7")
            rules=[body for method,path,body in self.writes if path.endswith("/rulesets")]
            self.assertEqual(len(rules),16)
            self.assertFalse(any(path.endswith("/selected-actions") for _,path,_ in self.writes))
            self.assertEqual(8, sum(1 for _,path,body in self.writes
                                    if path.endswith("/actions/permissions") and body["sha_pinning_required"]))
            for _,endpoint,body in self.writes:
                self.assertTrue(endpoint.startswith("repos/RubrixProject/"))
                if endpoint.endswith("/protection"):
                    self.assertTrue(body["enforce_admins"])
                    self.assertFalse(body["allow_force_pushes"])
                    checks = body["required_status_checks"]["checks"]
                    self.assertIn({"context":"required", "app_id":15368}, checks)
                    self.assertTrue(all(c["app_id"] == 15368 for c in checks))
            self.inherited = False
            self.writes.clear()
            organization.configure("secure","7")
            policies = [body for _,path,body in self.writes if path.endswith("/selected-actions")]
            self.assertEqual(policies, [dict(github_owned_allowed=True, verified_allowed=False, patterns_allowed=[])] * 8)


class ReleaseInputs(unittest.TestCase):
    def test_ignore_history_without_hiding_remote_credentials(self):
        self.assertIsNone(stage.clean("workspace","workspace.lock",b"old"))
        self.assertNotIn(b"unpublished test record",stage.clean("engine","AGENTS.md",b"unpublished test record"))
        self.assertTrue(audit.OTHER.search("ssh:"+"//git@"+"example.org/engine"))
        self.assertFalse(audit.OTHER.search((HOME/"preview/audit.py").read_text()))
        self.assertNotIn("archive",audit.ALLOWED)
        self.assertNotIn("research",audit.ALLOWED)

    def test_missing_and_modified_downloads_stop_before_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            (path/"SHA256SUMS").write_text("")
            with self.assertRaisesRegex(ValueError,"Incomplete"): verify(path)
            (path/"VERSION.txt").write_text("wrong")
            (path/"SHA256SUMS").write_text("0"*64+"  VERSION.txt\n")
            with self.assertRaisesRegex(ValueError,"Bad checksum"): verify(path)


if __name__=="__main__":
    unittest.main()
