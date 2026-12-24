"""File checks: secrets, personal data, stray files, broken links. Also the two Git hooks."""
from __future__ import annotations

import ast
import fnmatch
import functools
import getpass
import hashlib
import re
from pathlib import Path

from . import core
from .core import Repo, Report, Workspace

MAX_BYTES = 1_000_000
SECRETS = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|sk-[A-Za-z0-9_-]{32,}|AKIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9-]{20,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)
HOME_PATH = re.compile(r"[A-Za-z]:[\\/]{1,2}Users[\\/]{1,2}(?![<%$])\w|/(?:home|Users)/(?![<$])\w", re.I)
NEVER_TRACKED = ("*.exe", "*.dll", "*.pdb", "*.rlib", "*.rmeta", "*.lib", "*.so", "*.dylib", "*.log", "*.pem", "*.pk8", "*.p12", "*.pfx", "*.key", ".env", ".env.*", "*.local.toml", "task.json")
BINARY = {".png", ".jpg", ".jpeg", ".zip", ".wasm", ".glb", ".ktx2", ".dds", ".ogg", ".wav", ".ttf", ".otf", ".ico", ".bin"}
LINK = re.compile(r"(?<!!)\[[^\]\n]*\]\(<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\)")
DECISION = re.compile(r"\bD-(\d{4})\b")


def tracked(repo: Repo, staged: bool = False) -> list[str]:
    if staged:
        text = core.git(repo.path, "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    else:
        text = core.git(repo.path, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
        # A signing key inside a repository is misplaced even when ignored.
        hidden = core.git(repo.path, "ls-files", "-z", "--others", "--ignored", "--exclude-standard",
                          "--", "*.pem", "*.pk8", "*.pfx", "*.p12", "*.key")
        if hidden:
            text += "\0" + hidden
    return [f for f in text.split("\0") if f and (repo.path / f).is_file()]


@functools.cache
def personal_words() -> list[str]:
    """This machine's user name and commit address. Read when needed, never written down."""
    email = core.run(["git", "config", "--global", "user.email"]).stdout.strip()
    words = [getpass.getuser(), "" if email.endswith("noreply.github.com") else email]
    return [w.lower() for w in words if len(w) >= 4]


def check_repo(ws: Workspace, repo: Repo, report: Report, staged: bool = False) -> int:
    """Looks at every tracked or new file. Returns how many."""
    files = tracked(repo, staged)
    words = [] if repo.state == "local" else personal_words()
    person = re.compile("|".join(rf"(?<![\w]){re.escape(w)}(?![\w])" for w in words), re.I) if words else None
    modules = [l for l in core.git(repo.path, "ls-files", "-s").splitlines() if l.startswith("160000")]
    if modules:
        report.fail(repo.name, f"another repository is tracked inside this one: {modules[0].split(chr(9))[-1]}", "git rm --cached <path>")
    headings: dict[Path, set] = {}
    for name in files:
        path, where = repo.path / name, f"{repo.name}/{name}"
        base = name.rsplit("/", 1)[-1]
        if any(fnmatch.fnmatch(base, p) for p in NEVER_TRACKED) and base != ".env.example":
            report.fail(where, "this kind of file must not be in Git", "add it to .gitignore, then: git rm --cached <file>")
            continue
        if path.stat().st_size > MAX_BYTES and not any(fnmatch.fnmatch(name, p) for p in repo.large_files):
            report.fail(where, f"larger than {MAX_BYTES // 1000} KB", "keep it out of Git, or list a pattern under large_files in workspace.toml")
            continue
        if path.suffix.lower() in BINARY:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if repo.state != "local":
            for pattern, cause in ((SECRETS, "looks like a secret"), (HOME_PATH, "contains a path from somebody's user folder"), (person, "contains this computer's user name or your private address")):
                hit = pattern.search(text) if pattern else None
                if hit:
                    report.fail(f"{where}:{text.count(chr(10), 0, hit.start()) + 1}", cause, "remove it before committing. If a secret was ever committed, replace the secret too")
        # Links in templates only work where the file ends up.
        if name.endswith(".md") and repo.state != "local" and not name.startswith("templates/"):
            check_links(ws, repo, path, text, where, headings, report)
    check_sums(repo, report)
    return len(files)


def anchors(path: Path, known: dict[Path, set]) -> set:
    if path not in known:
        found: set = set()
        for title in re.findall(r"^#{1,6} +(.+?) *$", without_code(path.read_text(encoding="utf-8")), re.M):
            slug = re.sub(r"[^\w\- ]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title).lower()).replace(" ", "-")
            n, unique = 0, slug
            while unique in found:
                n += 1
                unique = f"{slug}-{n}"
            found.add(unique)
        known[path] = found
    return known[path]


def without_code(text: str) -> str:
    return re.sub(r"^(```|~~~).*?^\1", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S | re.M)


def check_links(ws: Workspace, repo: Repo, path: Path, text: str, where: str, headings: dict, report: Report) -> None:
    body = without_code(text)

    def bad(position: int, cause: str) -> None:
        report.fail(f"{where}:{body.count(chr(10), 0, position) + 1}", cause, "correct the reference")

    for m in LINK.finditer(re.sub(r"`[^`\n]*`", lambda c: " " * len(c.group(0)), body)):
        target, _, anchor = m.group(1).partition("#")
        if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            continue
        goal = (path.parent / target).resolve() if target else path
        if repo.path.resolve() not in goal.parents:
            bad(m.start(), f"link leaves the repository: {target}. Write it as `repository/path` instead, because links between repositories break on GitHub")
        elif not goal.exists():
            bad(m.start(), f"link goes nowhere: {target}")
        elif anchor and goal.suffix == ".md" and anchor not in anchors(goal, headings):
            bad(m.start(), f"no heading for #{anchor} in {goal.name}")
    # References to other repositories: `workspace/handbook/roadmap.md`
    for m in re.finditer(r"`([\w.-]+)/([\w./-]+\.(?:md|toml|py|rs|txt|zip))(?:#([\w-]+))?`", body):
        other = ws.repos.get(m.group(1))
        if other and other.exists and other.state != "local":
            goal = other.path / m.group(2)
            if not goal.exists():
                bad(m.start(), f"`{m.group(0).strip('`')}` does not exist")
            elif m.group(3) and m.group(3) not in anchors(goal.resolve(), headings):
                bad(m.start(), f"no heading for #{m.group(3)} in {m.group(1)}/{m.group(2)}")
    numbers = {p.name[:4] for p in (ws.dir / "handbook" / "decisions").glob("[0-9]*.md")}
    for m in DECISION.finditer(body):
        if m.group(1) not in numbers:
            bad(m.start(), f"decision {m.group(0)} does not exist")


def check_sums(repo: Repo, report: Report) -> None:
    """Files listed in SHA256SUMS must never change."""
    sums = repo.path / "SHA256SUMS"
    if sums.exists():
        for line in sums.read_text(encoding="utf-8").splitlines():
            wanted, name = line.split(maxsplit=1)
            path = repo.path / name.lstrip("*")
            if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != wanted:
                report.fail(f"{repo.name}/{name}", "changed or missing, but this file must stay as it was", "git checkout -- <file>")


def compile_python(repo: Repo, report: Report) -> None:
    for name in tracked(repo):
        if name.endswith(".py"):
            try:
                ast.parse((repo.path / name).read_text(encoding="utf-8"), name)
            except SyntaxError as e:
                report.fail(f"{repo.name}/{name}:{e.lineno}", f"Python syntax error: {e.msg}", "correct the file")


def hook(ws: Workspace, options, report: Report) -> None:
    """Runs inside `git commit`. Quiet when all is well."""
    if options.name == "commit-msg":
        text = Path(options.file).read_text(encoding="utf-8", errors="replace")
        if not re.search(r"^Signed-off-by: .+ <.+@.+>$", text, re.M):
            report.fail("commit", "the message has no sign-off", "git commit -s   (workspace/handbook/engineering/contributing.md explains why)")
        return
    top = Path(core.git(Path.cwd(), "rev-parse", "--show-toplevel")).resolve()
    repo = next((r for r in ws.repos.values() if r.path.resolve() == top), None)
    if repo:
        check_repo(ws, repo, report, staged=True)
        if ws.task and repo.name not in ws.task["repos"]:
            report.fail(repo.name, f"task {ws.task['name']} did not plan changes in this repository", f"dev task new <name> --repos {repo.name}, or add it to task.json")
