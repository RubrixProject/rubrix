"""Builds small invented workspaces in a temporary folder and runs the real `dev` tool in them."""
from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
HIDDEN = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
ADDRESS = "1+tester@users.noreply.github.com"

MANIFEST = """schema = 1
codename = "Test"
[toolchain]
rust = "{rust}"
components = ["rustfmt", "clippy"]
targets = []
[github]
org = ""
base_url = "{base_url}"
default_branch = "main"
[storage]
build_warn = 12
build_limit = 20
task_warn = 8
min_free = 0
[ports]
base = 41000
per_checkout = 100
"""

REPO = """
[repos.{name}]
state = "{state}"
kind = "{kind}"
purpose = "{name} for tests"
licence = "MIT"
depends_on = {depends_on}
"""


class Sandbox:
    """A main folder with `workspace`, `base`, `app` (uses base) and the local-only `notes`."""

    patterns: dict = {}  # finished workspaces, copied for every test because building one takes seconds

    def __init__(self, crates: bool = False, pattern: bool = False):
        self.top = Path(tempfile.mkdtemp(prefix="dev-test-")).resolve()
        self.root = self.top / "main"
        gitconfig = self.top / "gitconfig"
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": str(gitconfig), "GIT_CONFIG_NOSYSTEM": "1", "CARGO_NET_OFFLINE": "true", "DEV_PYTHON": sys.executable}
        for name in ("DEV_PORT_BASE", "CARGO_TARGET_DIR", "CARGO_BUILD_JOBS", "GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE"):
            self.env.pop(name, None)
        if pattern:
            return self.build(gitconfig, crates)
        if crates not in self.patterns:
            self.patterns[crates] = Sandbox(crates, pattern=True)
        shutil.copytree(self.patterns[crates].top, self.top, dirs_exist_ok=True)

    def build(self, gitconfig: Path, crates: bool) -> None:
        self.root.mkdir()
        (self.top / "no-hooks").mkdir()
        gitconfig.write_text(f"[user]\n\tname = Tester\n\temail = {ADDRESS}\n[init]\n\tdefaultBranch = main\n\ttemplateDir = {(self.top / 'no-hooks').as_posix()}\n[protocol \"file\"]\n\tallow = always\n", encoding="utf-8")
        work = self.root / "workspace"
        for part in ("tool", "hooks", "cargo", "root", "templates", "handbook", "brand", "preview"):
            shutil.copytree(HERE / part, work / part, ignore=shutil.ignore_patterns("__pycache__"))
        rust = next(line.split('"')[1] for line in (HERE / "workspace.toml").read_text(encoding="utf-8").splitlines() if line.startswith("rust = "))
        self.write("workspace/workspace.toml", MANIFEST.format(rust=rust, base_url="../../remote")
                   + "".join(REPO.format(name=n, state=s, kind=k, depends_on=json.dumps(d)) for n, s, k, d in (
                       ("workspace", "active", "python", []), ("base", "active", "rust", []), ("app", "active", "rust", ["base"]),
                       ("notes", "local", "files", []), ("later", "planned", "rust", ["base"]))))
        self.write("workspace/deps.toml", '[policy]\nallowed_licences = ["MIT", "Apache-2.0"]\n[approved]\nversion = "=1.0.0"\n[loose]\nversion = "1"\n')
        self.write("workspace/handbook/status.md", "**Active phase:** testing\n")
        for name in ("workspace", "base", "app", "notes"):
            (self.root / name).mkdir(exist_ok=True)
            self.git(name, "init", "-q", "-b", "main")
            self.write(f"{name}/README.md", f"# {name}\n")
        for name in ("base", "app"):
            shutil.copy(HERE / "templates" / "rust" / "Cargo.toml", self.root / name / "Cargo.toml")
        if crates:
            self.crate("base", "leaf", "pub fn value() -> u32 {\n    1\n}\n")
            self.crate("base", "middle", "pub fn twice() -> u32 {\n    leaf::value() * 2\n}\n", {"leaf": 'path = "crates/leaf"'})
            self.crate("app", "program", 'fn main() {\n    println!("{}", leaf::value());\n}\n', {"leaf": 'path = "../base/crates/leaf", version = "0.1.0"'}, main=True)
        code, text = self.dev("bootstrap")
        assert code == 0, text
        for name in ("workspace", "base", "app", "notes"):
            self.commit(name, "Start")

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return path

    def advisories(self, *entries: dict) -> None:
        """Stands for the public list, so that no test uses the network."""
        path = self.root / "build/advisories/crates.zip"
        path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(path, "w") as whole:
            for entry in entries:
                whole.writestr(f"{entry['id']}.json", json.dumps(entry))

    def replace(self, name: str, old: str, new: str) -> None:
        text = (self.root / name).read_text(encoding="utf-8")
        assert old in text, f"{old!r} is not in {name}"
        self.write(name, text.replace(old, new))

    def crate(self, repo: str, name: str, code: str, uses: dict | None = None, main: bool = False) -> None:
        uses = uses or {}
        self.write(f"{repo}/crates/{name}/Cargo.toml", f'[package]\nname = "{name}"\nversion.workspace = true\nedition.workspace = true\nrust-version.workspace = true\npublish.workspace = true\n\n[lints]\nworkspace = true\n\n[dependencies]\n' + "".join(f"{u}.workspace = true\n" for u in uses))
        self.write(f"{repo}/crates/{name}/src/{'main' if main else 'lib'}.rs", code)
        self.replace_if(f"{repo}/Cargo.toml", "members = []", 'members = ["crates/*"]')
        for u, spec in uses.items():
            self.replace(f"{repo}/Cargo.toml", "[workspace.dependencies]\n", f"[workspace.dependencies]\n{u} = {{ {spec} }}\n")

    def replace_if(self, name: str, old: str, new: str) -> None:
        if old in (self.root / name).read_text(encoding="utf-8"):
            self.replace(name, old, new)

    def git(self, repo: str, *args: str, ok: bool = True) -> str:
        done = subprocess.run(["git", "-C", str(self.root / repo), *args], env=self.env, capture_output=True, text=True, encoding="utf-8", errors="replace", **HIDDEN)
        assert done.returncode == 0 or not ok, done.stdout + done.stderr
        return (done.stdout + done.stderr).strip()

    def commit(self, repo: str, message: str) -> None:
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "-s", "-m", message)

    def dev(self, *args: str, where: str = "", tool: str = "workspace") -> tuple[int, str]:
        done = subprocess.run([sys.executable, "-B", str(self.root / tool / "tool" / "dev.py"), *args], cwd=self.root / where, env=self.env, capture_output=True, text=True, encoding="utf-8", errors="replace", **HIDDEN)
        return done.returncode, done.stdout + done.stderr

    def json(self, *args: str, **more) -> tuple[int, dict]:
        code, text = self.dev(*args, "--json", **more)
        return code, json.loads(text)

    def close(self) -> None:
        def writable(function, path, _):
            os.chmod(path, stat.S_IWRITE)
            function(path)

        shutil.rmtree(self.top, onexc=writable) if sys.version_info >= (3, 12) else shutil.rmtree(self.top, onerror=writable)


def tearDownModule() -> None:
    while Sandbox.patterns:
        Sandbox.patterns.popitem()[1].close()


class SandboxTest(unittest.TestCase):
    crates = False

    def setUp(self) -> None:
        self.box = Sandbox(self.crates)
        self.addCleanup(self.box.close)

    def assertFinds(self, needle: str, *args: str, code: int = 1, **more) -> None:
        got, text = self.box.dev(*args, **more)
        self.assertEqual(got, code, text)
        self.assertIn(needle, text)

    def assertGood(self, *args: str, **more) -> str:
        got, text = self.box.dev(*args, **more)
        self.assertEqual(got, 0, text)
        return text
