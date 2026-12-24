"""Create independent review roots without carrying local ancestry or remotes."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import zipfile
import io
from audit import ALLOWED, COMPONENTS, inspect

WORKSPACE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORKSPACE))
from prepare import valid,coherent

PUBLIC_GUIDE="""# Contributing to Rubrix

Read README.md and STATUS.md in the component. Consult the contributor guide in the Rubrix Project organization.
Work on a branch and use signed-off commits. Check dependency pins and run the relevant tests before proposing a change.
Read sensitive changes with a human reviewer. This includes unsafe code, isolation, package loading, keys and authentication.
Only test through headless tools or non-activating offscreen modes. Keep credentials, private paths and generated files out of commits.
"""

def git(folder,*args,env=None):
    return sp.check_output(["git","-C",folder,*args],env=env,text=True,timeout=120).strip()

def clean(repo,name,raw):
    if name.endswith("AGENTS.md"):
        return PUBLIC_GUIDE.encode()
    if name.endswith("CLAUDE.md"):
        return b"@AGENTS.md\n"
    if repo!="workspace": return raw
    if name in ("workspace.lock","preview/review.json"):
        return None
    if name=="workspace.toml":
        raw=re.sub(rb"(?ms)^\[repos\.archive\]\n.*?(?=^\[repos\.)",b"",raw)
    if name=="root/.ignore":
        raw=b"/build/\n/tasks/\n"
    if name.startswith("handbook/") and name.endswith(".md"):
        text=raw.decode()
        text=re.sub(r"(?m)^(?:A prototype is in|Prototype code exists in) the private archive.*$",
                    "Earlier prototype work informed this design. It is not a build dependency.",text)
        if name.endswith("/0030-rubrix.md"):
            text=re.sub(r"\. \w+ and \w+ were working names\.",". Earlier working names were retired.",text)
        raw=text.encode()
    return raw

def stage(dest):
    if dest.exists(): raise ValueError("use a new publication staging directory")
    root=WORKSPACE.parent
    dest.mkdir(parents=True)
    links={}
    public={}
    for repo in (*COMPONENTS,".github","workspace"):
        if repo not in ALLOWED: raise ValueError(repo)
        src=root/repo
        if git(src,"status","--porcelain"): raise ValueError(f"{repo}: commit and verify first")
        original=git(src,"rev-parse","HEAD")
        email=git(src,"config","user.email")
        if not email.endswith("@users.noreply.github.com"): raise ValueError("use a GitHub no-reply sign-off")
        folder=dest/repo
        folder.mkdir()
        git(folder,"init","-q","-b","publication-review")
        git(folder,"config","user.email",email)
        git(folder,"config","user.name",git(src,"config","user.name"))
        git(folder,"config","core.autocrlf","false")
        archive=sp.check_output(["git","-C",src,"archive","--format=zip",original])
        with zipfile.ZipFile(io.BytesIO(archive)) as files:
            for entry in files.infolist():
                if entry.is_dir(): continue
                name=entry.filename
                output=folder/name
                if folder not in output.resolve().parents or (entry.external_attr>>16)&0o170000==0o120000:
                    raise ValueError(f"unsafe entry {name}")
                data=clean(repo,name,files.read(entry))
                if data is None: continue
                output.parent.mkdir(parents=True,exist_ok=True)
                output.write_bytes(data)
        if repo in COMPONENTS:
            pins=valid(repo,json.loads((folder/"sources.json").read_text()))
            for dep,rev in pins.items():
                if links[dep]["local"]!=rev: raise ValueError(f"{repo} has stale {dep}")
            (folder/"sources.json").write_text(json.dumps({n:public[n] for n in pins},indent=2)+"\n",newline="\n")
        if repo=="workspace":
            pins=valid(repo,{n:public[n] for n in COMPONENTS})
            coherent(pins,dest)
            (folder/"preview/review.json").write_text(json.dumps(pins,indent=2)+"\n",newline="\n")
        git(folder,"add","--all")
        for line in git(src,"ls-tree","-r",original).splitlines():
            if line.startswith("100755 "):
                git(folder,"update-index","--chmod=+x","--",line.split("\t",1)[1])
        stamp=git(src,"show","-s","--format=%cI",original)
        env=dict(os.environ,GIT_AUTHOR_DATE=stamp,GIT_COMMITTER_DATE=stamp)
        git(folder,"commit","-qs","-m","Prepare Rubrix developer preview sources",env=env)
        public[repo]=git(folder,"rev-parse","HEAD")
        if git(folder,"remote") or git(folder,"rev-list","--count","--all")!="1":
            raise ValueError("unexpected ancestry or remote")
        result=inspect(folder)
        unexplained=set(result["findings"])-{"agent instructions","binary needs provenance"}
        if unexplained: raise ValueError((repo,unexplained,result["findings"]))
        links[repo]={"local":original,"candidate":public[repo],"audit":result}
        print(repo,original[:9],public[repo][:9])
    # Deliberately outside every repository. No organization or remote is touched.
    (dest/"provenance.json").write_text(json.dumps(links,indent=2)+"\n")
    print("Review only. No integrated release lock or public tags created.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("destination",type=Path)
    stage(p.parse_args().destination.resolve())
