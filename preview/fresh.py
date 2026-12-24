"""Independent clone rehearsals, outside the integrated checkout and its Cargo config."""
from pathlib import Path
import argparse
import os
import subprocess as sp
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import prepare

def test(mirror, repo, log, full):
    with tempfile.TemporaryDirectory(prefix="Rubrix-clone-") as work:
        clone=Path(work)/repo
        env={k:v for k,v in os.environ.items() if not k.startswith(("CARGO_","RUSTFLAGS","RUBRIX_"))}
        env.update(CARGO_NET_OFFLINE="true",CARGO_BUILD_JOBS=os.environ.get("CARGO_BUILD_JOBS","6"))
        with log.open("w",encoding="utf-8") as out:
            def execute(*args,cwd=clone):
                cmd=list(map(str,args))
                print("Running",*cmd,file=out,flush=True)
                sp.run(cmd,env=env,cwd=cwd,stdout=out,stderr=sp.STDOUT,check=True,timeout=3900)
            execute("git","clone","-q","--no-local","--single-branch",mirror/repo,clone,cwd=work)
            execute(sys.executable,"prepare.py","--mirror",mirror,*(["--check"] if full else []))
            if set(f.name for f in Path(work).iterdir())!={repo,*prepare.NEEDS[repo]}:
                raise ValueError(f"{repo}: unexpected dependency set")
            sp.run(["cargo","metadata","--locked","--format-version","1","--filter-platform","x86_64-pc-windows-msvc"],
                   cwd=clone,env=env,stdout=sp.DEVNULL,stderr=out,check=True,timeout=120)
            print("Cargo metadata passed",file=out)
            if prepare.git(clone,"status","--porcelain"): raise ValueError("dirty clone")
            print(repo,"passed",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mirror",type=Path)
    parser.add_argument("logs",type=Path)
    parser.add_argument("repositories",nargs="+",choices=prepare.NEEDS["workspace"])
    parser.add_argument("--full",action="store_true")
    args=parser.parse_args()
    args.logs.mkdir(parents=True,exist_ok=True)
    failed=[]
    for repo in args.repositories:
        try:
            test(args.mirror.resolve(),repo,args.logs.resolve()/(repo+".log"),args.full)
        except (ValueError,OSError,sp.SubprocessError) as error:
            print(repo,error,flush=True)
            failed.append(repo)
    if failed: sys.exit("failed: "+", ".join(failed))
