"""Assemble allowlisted Windows preview downloads. No uploads or source-selected programs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import zipfile

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent
sys.path.insert(0,str(HERE/"tool"))
from devtool import portable, core
from devtool.games import PREVIEWS

TARGET = portable.TARGET
BUILD = ROOT/"build"
BIN = BUILD/"cargo"/TARGET/"release"
PLAYER = BUILD/"Rubrix"
LINE = "runtimes/1-0.4-0"
VERSION = "0.1.0-preview.1"
SUFFIX = VERSION+"-windows-x64"
GAME = "Tideball-1.rbix"
GAME_NOTICES = "Tideball-1-NOTICES.txt"
ROLES = ("Player","Studio","Server","Complete")

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def compile_tools():
    ws=core.Workspace(HERE)
    for task in ("kit","bundle"):
        sp.run([sys.executable,HERE/"tool/dev.py",task],cwd=ROOT,check=True)
    env=dict(os.environ,CARGO_ENCODED_RUSTFLAGS=chr(31).join(portable.flags(ws)))
    for repo,bins in (("engine",["render"]),("studio",["kit","rubrix-studio"])):
        sp.run(["cargo","build","--locked","--workspace","--release","--target",TARGET,
                *[a for name in bins for a in ("--bin",name)]],cwd=ROOT/repo,env=env,check=True)

def notices(folder):
    folder.mkdir()
    inventory={}
    for repo,programs in [("engine",["game-host","headless","player","server","pictures"]),
                          ("studio",["studio","kit"]),("launcher",["delivery","launcher"]),
                          ("games",["tideball"])]:
        meta=json.loads(sp.check_output(["cargo","metadata","--locked","--format-version","1","--filter-platform",
               "wasm32-unknown-unknown" if repo=="games" else TARGET],cwd=ROOT/repo))
        for name in programs:
            if not any(pkg["name"]==name for pkg in meta["packages"]): raise ValueError(name)
            (folder/(name+".txt")).write_text(portable.licences(meta,name),encoding="utf-8",newline="\n")
        for pkg in meta["packages"]:
            if not pkg["source"]: continue
            path=Path(pkg["manifest_path"]).parent
            name=pkg["name"]
            ident=f"{name} {pkg['version']}"
            inventory[ident]=pkg["license"]
            if name=="meshopt":
                header=(path/"vendor/src/meshoptimizer.h").read_text()
                notice=header[header.rindex("/**"):]
                if "Permission is hereby" not in notice: raise ValueError("meshoptimizer MIT notice")
                (folder/"meshoptimizer.txt").write_text(notice)
            if name=="wasmtime":
                shutil.copyfile(path/"LICENSE",folder/"Apache-2.0-with-LLVM-exception.txt")
            if not any(p.is_file() and p.name.upper().startswith(portable.TEXTS) for p in path.iterdir()):
                if name!="ispc_rt" and "Apache-2.0" not in (pkg["license"] or ""):
                    raise ValueError(f"{ident} lacks a redistributable licence text")
    for item in ("Apache-2.0","MIT","0BSD","CC0-1.0","CC-BY-4.0","AGPL-3.0-only","ispc-rt","ispc-kernels"):
        shutil.copyfile(HERE/"licenses"/(item+".txt"),folder/(item+".txt"))
    for source in ("engine/crates/words/LICENSE-OpenSans.txt","studio/crates/studio/art/LICENSE-HankenGrotesk.txt"):
        shutil.copyfile(ROOT/source,folder/Path(source).name)
    (folder/"inventory.json").write_text(json.dumps(inventory,indent=2,sort_keys=True)+"\n")
    shutil.copyfile(HERE/"preview/NOTICES.md",folder/"README.md")

def sources(role, project, package):
    if role in ("Player","Server"):
        yield "rubrix.exe",PLAYER/"rubrix.exe"
        if role=="Player":
            for item in ["rubrix-launcher.exe","File associations.ps1"]:
                yield item,PLAYER/item
        for program in ("run-game","session","game-host","player"):
            if program=="player" and role=="Server": continue
            item=f"{LINE}/{program}.exe"
            yield item,PLAYER/item
        yield GAME,package
    if role=="Studio":
        for name in ("kit","rubrix-studio",*PREVIEWS):
            yield name+".exe",BIN/(name+".exe")
        yield "explorer.wasm",BUILD/"cargo/release/explorer.wasm"
        for item in ("project.json","tideball.wasm"):
            yield "Examples/Tideball/"+item,project/item

def put(archive, name, path):
    raw=path.read_bytes()
    if name.endswith((".exe",".wasm",".rbix",".json")) and portable.tells(raw,[Path.home(),ROOT]):
        raise ValueError("build path in "+name)
    if name.endswith(".exe") and any(d.startswith(("msvcp","vcruntime","ucrtbased")) for d in portable.needs(raw)):
        raise ValueError("needs a development DLL: "+name)
    info=zipfile.ZipInfo(name,(2026,1,1,0,0,0))
    info.compress_type=zipfile.ZIP_DEFLATED
    info.external_attr=0o644<<16
    archive.writestr(info,raw)

def assemble(project, package, out):
    out.mkdir(parents=True,exist_ok=False)
    if not package.is_file() or package.stat().st_size>300<<20: raise ValueError("invalid package")
    # Reject a mismatched release even when both inputs are individually playable.
    info=json.loads(sp.check_output([PLAYER/"rubrix.exe","inspect",package,"--data",out/"inspect"]))
    if info["version"]!=1 or info["title"]!="Tideball": raise ValueError("expected Tideball release 1")
    raw=package.read_bytes()
    start=108+int.from_bytes(raw[8:12],"little")
    module=(project/"tideball.wasm").read_bytes()
    if raw[start:start+len(module)]!=module: raise ValueError("wrong module")
    level=json.loads(sp.check_output([BIN/"kit.exe","--json",project,"build","1"]))
    cooked=(project/level["file"]).read_bytes()
    if level["objects"]!=100000 or raw[start+len(module):-1555200]!=cooked: raise ValueError("wrong level")
    attrib=out/"licences"
    notices(attrib)
    # A standalone .rbix follows the fixed v0 format. Its notices travel beside it.
    sections = ["Tideball release 1. Rubrix Project contributors, 2026.",
                "0BSD game code. CC0 original artwork. SDK and game interface MIT OR Apache-2.0.",
                "Keep this document with copies of the game."]
    for item in ("0BSD.txt","CC0-1.0.txt","MIT.txt","Apache-2.0.txt","tideball.txt"):
        sections.append((attrib/item).read_text(encoding="utf-8"))
    (out/GAME_NOTICES).write_text("\n\n".join(sections),encoding="utf-8",newline="\n")
    shutil.copyfile(package,out/GAME)
    (out/"VERSION.txt").write_text(f"Rubrix {VERSION} | Windows x64 | engine 1 | ABI 0.4 | network 0 | RBIX 0\n"
                                  f"Tideball release 1 | signing fingerprint {info['signer']}\nUnsigned executables.\n")
    for role in ROLES:
        with zipfile.ZipFile(out/f"Rubrix-{role}-{SUFFIX}.zip","x") as archive:
            put(archive,"START-HERE.md",HERE/"preview/START-HERE.md")
            put(archive,"VERSION.txt",out/"VERSION.txt")
            for item in sorted(attrib.iterdir()):
                put(archive,"Licences/"+item.name,item)
            for part in (("Player","Studio") if role=="Complete" else (role,)):
                for name,path in sources(part,project,package):
                    put(archive,part+"/"+name if role=="Complete" else name,path)
        print(role,"ready",flush=True)
    (out/"SHA256SUMS").write_text("".join(f"{digest(p)}  {p.name}\n" for p in sorted(out.iterdir()) if p.is_file()))
    print("Artifacts assembled. Supply corresponding source and verify published assets separately.")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build",action="store_true")
    for key in ("project","package","out"): parser.add_argument(key,type=Path)
    args=parser.parse_args()
    if args.build: compile_tools()
    assemble(args.project.resolve(),args.package.resolve(),args.out.resolve())
