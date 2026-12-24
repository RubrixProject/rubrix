"""Verify initial release inputs and round-trip draft/downloaded artifacts with GitHub CLI."""
import argparse
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
from distribution import HERE, ROOT, VERSION, ROLES, GAME, GAME_NOTICES, SUFFIX, digest
from smoke import verify
sys.path.insert(0,str(HERE))
from prepare import read,coherent,git,ORG

TAG="v"+VERSION
REPO=ORG+"/rubrix"

def gh(*args):
    return sp.check_output(["gh",*args],text=True,timeout=420).strip()

def require_release():
    pins=read()
    coherent(pins,ROOT)
    if git(HERE,"branch","--show-current")!="main":
        raise RuntimeError("publish only from the integrated main branch")
    versions={"rubrix":git(HERE,"rev-parse","HEAD"),**pins}
    for name,rev in versions.items():
        folder=HERE if name=="rubrix" else ROOT/name
        if git(folder,"rev-parse","HEAD")!=rev or git(folder,"status","--porcelain"):
            raise ValueError(f"{name} must be clean and at {rev}")
        api=f"repos/{ORG}/{name}"
        repo=json.loads(gh("api",api))
        if repo["private"] or repo["fork"] or repo["full_name"]!=ORG+"/"+name:
            raise RuntimeError("unexpected upstream")
        if gh("api",api+"/commits/"+TAG,"--jq",".sha")!=rev:
            raise RuntimeError(f"{name}: published tag must resolve to {rev}")
        runs=json.loads(gh("api",f"{api}/actions/workflows/verify.yml/runs?head_sha={rev}&branch=main&event=push"))
        if not runs["workflow_runs"] or runs["workflow_runs"][0].get("conclusion")!="success":
            raise RuntimeError(f"{name}: missing successful hosted verification of {rev}")
    return versions

def roundtrip(downloads, folder):
    gh("release","download",TAG,"-R",REPO,"--dir",str(folder))
    for file in downloads:
        if digest(file)!=digest(folder/file.name): raise RuntimeError(f"mismatch: {file.name}")
    verify(folder)

def publish(folder,step):
    versions=require_release()
    verify(folder)
    downloads=[folder/name for name in [GAME,GAME_NOTICES,"VERSION.txt","SHA256SUMS",*[f"Rubrix-{role}-{SUFFIX}.zip" for role in ROLES]]]
    with tempfile.TemporaryDirectory() as work:
        staging=Path(work)
        for name,rev in versions.items():
            dest=staging/f"{name}-{TAG}-source.zip"
            sp.run(["git","-C",HERE if name=="rubrix" else ROOT/name,"archive","--format=zip","--prefix="+name+"/",
                    "--output",dest,rev],check=True)
            downloads.append(dest)
        sources=staging/"SOURCES.txt"
        sources.write_text("".join(f"{digest(p)}  {p.name}\n" for p in downloads if p.parent==staging))
        downloads.append(sources)
        if step=="draft":
            gh("release","create",TAG,"-R",REPO,"--draft","--prerelease","--verify-tag",
               "--title","Rubrix "+VERSION,"--notes-file",str(HERE/"preview/RELEASE.md"),*map(str,downloads))
        info=json.loads(gh("release","view",TAG,"-R",REPO,"--json","isDraft,isPrerelease,assets"))
        if not info["isPrerelease"] or {a["name"] for a in info["assets"]}!={p.name for p in downloads}:
            raise RuntimeError("unexpected release or asset set")
        roundtrip(downloads,staging/"download")
        if step=="publish":
            if not info["isDraft"]: raise RuntimeError("release is already public")
            gh("release","edit",TAG,"-R",REPO,"--draft=false","--prerelease")
            roundtrip(downloads,staging/"public")
        print("Verified",step,TAG)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("step",choices=("draft","verify","publish"))
    try:
        publish(**vars(p.parse_args()))
    except (OSError,ValueError,RuntimeError,sp.SubprocessError) as error:
        sys.exit(f"Release stopped: {error}")
