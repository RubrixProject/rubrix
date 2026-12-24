"""Check a freshly staged review set in a temporary parent with no inherited workspace settings."""
from pathlib import Path
import argparse, tempfile, subprocess as sp, sys, os, json, re
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("staging",type=Path)
base=parser.parse_args().staging.resolve()
mapping=json.loads((base/"provenance.json").read_text())
with tempfile.TemporaryDirectory(prefix='Rubrix-integration-') as name:
 root=Path(name)
 env=dict(os.environ,CARGO_NET_OFFLINE="true")
 for k in ["CARGO_TARGET_DIR","RUSTFLAGS","CARGO_ENCODED_RUSTFLAGS","GIT_DIR","DEV_PORT_BASE"]:
  env.pop(k,None)
 def run(*cmd,cwd=root):
  r=sp.run(cmd,cwd=cwd,env=env,capture_output=True,timeout=420)
  if r.returncode:
   print((r.stderr+r.stdout)[-2300:].decode(errors='replace'));r.check_returncode()
  return r.stdout.decode(errors="replace").strip()
 run("git","clone","-q","--no-local","--single-branch",base/"workspace","workspace")
 print(run(sys.executable,"workspace/prepare.py","--review","--mirror",base),flush=True)
 for args in [["bootstrap"],["bootstrap","--check"],["doctor"],["deps"],["check","workspace"]]:
  print(args,run(sys.executable,"workspace/tool/dev.py",*args)[-160:],flush=True)
 print(run(sys.executable,"workspace/preview/workflows.py","--check"))
 for repo in mapping:
  if repo==".github": continue
  assert run("git","-C",repo,"rev-parse","HEAD")==mapping[repo]["candidate"],repo
  assert not run("git","-C",repo,"status","--porcelain"),(repo,run("git","-C",repo,"status","--short"))
  if repo!="workspace":run("cargo","metadata","--manifest-path",str(root/repo/"Cargo.toml"),"--locked","--format-version","1","--filter-platform","x86_64-pc-windows-msvc",cwd=root/repo)
 print("Six exact candidates, integrated pins and fresh Cargo metadata passed")
for repo in mapping:
 for md in (base/repo).rglob("*.md"):
  s=md.read_text(encoding="utf-8")
  for name,path in re.findall(r"https://github.com/RubrixProject/([\w.-]+)/(?:tree|blob)/main/([^#) \n]+)",s):
   check=base/("workspace" if name=="rubrix" else name)/path.rstrip('>"')
   if not check.exists(): raise ValueError((md,check))
  for src in re.findall(r'(?:srcset|src)="([^"]+)"|!\[[^\]]+\]\(([^)]+)\)',s):
   src=src[0] or src[1]
   if src.startswith("https://raw.githubusercontent.com/RubrixProject/.github/main/"):
    asset=base/".github"/src.split("main/")[1]
   elif "://" in src:continue
   else:asset=md.parent/src
   if not asset.exists():raise ValueError((md,src))
print("Local artwork and cross-repository navigation targets passed")
