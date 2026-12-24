"""Local read-only audit. Report paths and reasons only, never matched text."""
import argparse
import collections
import fnmatch
import getpass
import json
from pathlib import Path
import re
import subprocess as sp
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tool"))
from devtool.hygiene import HOME_PATH, NEVER_TRACKED, SECRETS

COMPONENTS = ("contracts","sdk","engine","studio","launcher","games")
ALLOWED = {*COMPONENTS,"workspace",".github"}
SUSPECT = NEVER_TRACKED + ("*.pk8","*.der","*.crt","*.zip","*.rbix","*.wasm","*.tar","*.7z",
                            "*.p12","*.p8","*.db","*.dmp","*.sqlite*","*.kdbx","*.jks","*.ovpn")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
WORDS = re.compile(r"(?<!\w)"+re.escape(getpass.getuser())+r"(?!\w)", re.I)
OTHER = re.compile(r"(?i)(?:https?://[^/\s:]+:[^/\s@]+@|(?:password|access_token|api_key)\s*[:=]\s*['" + '"' + r"][\w/-]{12,}|ssh://git@[A-Za-z0-9])")
BINARY = {".png",".jpg",".ico",".jpeg",".ttf",".otf",".glb",".bin",".dds",".ktx2",".wav",".ogg"}

def git(repo, *args):
    return sp.check_output(["git","-C",repo,*args])

def inspect(repo, ref="--all"):
    if repo.name not in ALLOWED or repo.is_symlink() or repo.resolve().name!=repo.name:
        raise ValueError("outside publication set")
    findings = collections.defaultdict(set)
    objects = git(repo,"rev-list","--objects",ref).decode().splitlines()
    names = {line.partition(" ")[0]:line.partition(" ")[2] for line in objects}
    # A blob can be renamed without its contents changing. Inspect every tree entry too.
    paths = set(git(repo,"log","--full-history","--no-renames","--name-only","--format=",ref).decode().splitlines())
    for name in paths:
        f=Path(name)
        if any(fnmatch.fnmatch(f.name.lower(),pattern.lower()) for pattern in SUSPECT):
            findings["forbidden file"].add(name)
        if any(p.lower() in ("archive","research","target",".studio-cache",".env","node_modules") for p in f.parts):
            findings["private or generated directory"].add(name)
        if f.name in ("AGENTS.md","CLAUDE.md","task.json"):
            findings["agent instructions"].add(name)
        if f.suffix.lower() in BINARY:
            findings["binary needs provenance"].add(name)
    with sp.Popen(["git","-C",repo,"cat-file","--batch"],stdin=sp.PIPE,stdout=sp.PIPE) as proc:
        counts=collections.Counter()
        for oid,name in names.items():
            proc.stdin.write(oid.encode()+b"\n")
            proc.stdin.flush()
            _,kind,length=proc.stdout.readline().split()
            raw=proc.stdout.read(int(length))
            if proc.stdout.read(1)!=b"\n": raise RuntimeError("truncated git object")
            counts[kind.decode()]+=1
            if kind==b"tree": continue
            label=name or oid[:12]
            if len(raw)>1_000_000: findings["large object"].add(label)
            s=raw.decode("utf-8","replace")
            if kind==b"commit":
                s=re.sub(r"(?m)^(author|committer) .*?<[^>]+> \d+ [+-]\d+$",lambda m:' '.join(m.group(0).split()[:-2]),s)
            for pattern,reason in [(SECRETS,"credential pattern"),(HOME_PATH,"home path"),(OTHER,"private config"),
                                   (WORDS,"account name")]:
                if pattern.search(s): findings[reason].add(label)
            if any(not email.endswith(("@users.noreply.github.com","@example.org","@example.com","@example.invalid"))
                   for email in EMAIL.findall(s) if kind==b"commit" or b"\0" not in raw):
                findings["review address"].add(label)
            if re.search(r"(?i)(?:archive|research)/",s):
                findings["historical reference"].add(label)
        proc.stdin.close()
        if proc.wait(timeout=20): raise RuntimeError("object scan failed")
    return {"objects":dict(counts),"paths":len(paths),"findings":{k:sorted(v) for k,v in findings.items()}}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--head",action="store_true")
    args=p.parse_args()
    reports={}
    for name in sorted(ALLOWED):
        repo=args.root/name
        if not (repo/".git").exists(): continue
        result=inspect(repo,"HEAD" if args.head else "--all")
        reports[name]=result
        print(name,result["objects"],{k:len(v) for k,v in result["findings"].items()})
    args.out.write_text(json.dumps(reports,indent=2)+"\n")
    if not reports or any(set(r["findings"]) & {"forbidden file","credential pattern","private config",
                        "private or generated directory","home path","account name"} for r in reports.values()):
        sys.exit(1)
