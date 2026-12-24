"""Verify the ZIPs from a fresh directory, without compiler tools on the product PATH."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import subprocess as sp
import tempfile
import zipfile
from distribution import digest, GAME, GAME_NOTICES, ROLES, SUFFIX

def verify(src):
    expected={f"Rubrix-{role}-{SUFFIX}.zip" for role in ROLES}|{GAME,GAME_NOTICES,"VERSION.txt"}
    seen=set()
    for line in (src/"SHA256SUMS").read_text().splitlines():
        sha,name=line.split("  ",1)
        if name in seen or name not in expected or digest(src/name)!=sha: raise ValueError(f"Bad checksum for {name}")
        seen.add(name)
    if expected!=seen: raise ValueError("Incomplete download set")
    with tempfile.TemporaryDirectory(prefix="Rubrix test ") as temp:
        root=Path(temp).resolve()
        env={k:os.environ[k] for k in ("TEMP","TMP","SystemRoot","LOCALAPPDATA","USERPROFILE")}
        env["PATH"]=str(Path(env["SystemRoot"])/"System32")
        env["RUBRIX_SIGNING_DIR"]=str(root/"review-key")
        def command(*args):
            result=sp.run(args,cwd=root,env=env,capture_output=True,timeout=140,creationflags=sp.CREATE_NO_WINDOW)
            if result.returncode:
                raise RuntimeError(f"{Path(args[0]).name} failed: {result.stderr[:500]} {result.stdout[:300]}")
            return result.stdout
        def cli(role, *args):
            return [json.loads(v) for v in command(root/role/"rubrix.exe",*args,"--data",root/(role+"-library")).splitlines()]
        for role in ROLES:
            with zipfile.ZipFile(src/f"Rubrix-{role}-{SUFFIX}.zip") as z:
                if z.testzip(): raise ValueError("archive CRC")
                for name in z.namelist():
                    parts=PurePosixPath(name).parts
                    if ("\\" in name or ":" in name or name.startswith("/") or ".." in parts
                        or name.lower().endswith((".pk8",".pem",".pfx",".key",".pdb")) or ".studio-cache" in parts):
                        raise ValueError("unapproved archive member")
                for must in ("Licences/AGPL-3.0-only.txt","START-HERE.md","VERSION.txt","Licences/inventory.json"):
                    if not z.read(must): raise ValueError(f"Missing {must}")
                z.extractall(root/role)
        for part in ("Studio","Player"):
            for path in (root/"Complete"/part).rglob("*"):
                if path.is_file() and digest(path)!=digest(root/part/path.relative_to(root/"Complete"/part)):
                    raise ValueError("combined package differs")
        print("Checksums, CRC, notices and combined payload verified",flush=True)
        for role in ("Player","Server"):
            package=root/role/GAME
            if digest(package)!=digest(src/GAME): raise ValueError("demo mismatch")
            slot=cli(role,"install",package,"--yes")[-1]["installed"]
            package.rename(package.with_suffix(".offline"))
            if role=="Server":
                records=cli(role,"host",slot,"--seconds","2","--quiet","--seats","16")
                if not records[0]["link"].startswith("rubrix://join/"): raise ValueError("no room")
            else:
                events=cli(role,"play",slot,"--ticks","90","--away")[-1]["events"]
                if not any(e.get("ticks")==90 and not e["failures"] and e["pictures"]["frames"]>0 for e in events):
                    raise ValueError("offline start failed")
            print(role,"passed",flush=True)
        studio=root/"Studio"
        project=studio/"Examples/Tideball"
        command(studio/"rubrix-studio.exe",project,"--settings",root/"settings","--away","1280x720","--frames","60")
        def kit(*args):
            return json.loads(command(studio/"kit.exe","--json",project,*args))
        before=kit("build","1")
        kit("run",json.dumps(dict(version=0,label="Move a stripe",edits=[dict(op="translate",ids=["6"],offset=[0,0.06,0])])))
        kit("validate")
        changed=kit("build","1")
        if changed["hash"]==before["hash"]: raise ValueError("edit missing")
        custom=kit("export","1","1","Sample builder")
        installed=cli("Player","install",project/custom["file"],"--yes")[-1]["installed"]
        events=cli("Player","play",installed,"--ticks","45","--away")[-1]["events"]
        if not any(e.get("ticks")==45 and not e["failures"] for e in events): raise ValueError("modified demo")
        kit("undo")
        if kit("build","1")["hash"]!=before["hash"]: raise ValueError("undo")
        print("Offscreen Studio, edit, export, reinstallation, replay and undo passed")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src",type=Path)
    verify(parser.parse_args().src.resolve())
