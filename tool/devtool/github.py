"""github: creates the private repositories in an organisation and connects them. Safe to repeat.

`plan` only reads. `apply` creates what is missing. It never makes anything public, never guesses an
organisation, never uploads a local-only repository, and switches GitHub Actions off.
"""
from __future__ import annotations

import json

from . import core, hygiene
from .core import Report, Stop, Workspace


def gh(*args: str, check: bool = True):
    done = core.run(["gh", *args])
    if check and done.returncode:
        raise Stop("github", f"`gh {' '.join(args[:3])}` failed: {done.stderr.strip()[-400:]}", "gh auth status")
    return done


def github(ws: Workspace, options, report: Report) -> None:
    org = options.org or ws.manifest["github"].get("org")
    if not org:
        raise Stop("github", "no organisation given. This tool never guesses one", "create an organisation on github.com, then: dev github plan --org <name>", core.USAGE)
    if org.lower() == "rubrixproject":
        raise Stop("github", "the private migration tool must not push historical branches to the preview organization",
                   "use workspace/preview/organization.py and separately reviewed publication roots", core.USAGE)
    if ws.task:
        raise Stop("github", "run this from the main checkout", "", core.USAGE)
    member = json.loads(gh("api", f"user/memberships/orgs/{org}").stdout)
    if member.get("role") != "admin" or member.get("state") != "active":
        raise Stop(org, "your account is not an active owner of this organisation", "ask an owner, or use another organisation")
    there = {r["name"]: r for r in json.loads(gh("repo", "list", org, "--limit", "1000", "--json", "name,visibility").stdout)}
    ours = {r.name for r in ws.repos.values()}
    strangers = sorted(set(there) - ours - {".github"})
    if strangers:
        raise Stop(org, f"holds repositories that are not ours, such as {strangers[0]}. This looks like the wrong organisation", "use an organisation that belongs to this project only")
    for repo in ws.present("active"):
        connect(ws, org, repo, there.get(repo.name), options.action == "apply", report)
    if options.action == "plan":
        report.line(f"Nothing was changed. To do this: dev github apply --org {org}")
    elif ws.manifest["github"].get("org") != org and report.code == core.OK:
        report.line(f'Last step: write org = "{org}" under [github] in workspace.toml and commit it.')


def connect(ws: Workspace, org: str, repo, remote: dict | None, apply: bool, report: Report) -> None:
    url = f"{ws.manifest['github']['base_url']}/{org}/{repo.name}.git"
    origin = core.git(repo.path, "remote", "get-url", "origin", check=False)
    if remote and remote["visibility"].upper() != "PRIVATE":
        return report.fail(repo.name, "exists there but is not private. Nothing was uploaded", f"gh repo edit {org}/{repo.name} --visibility private")
    if origin and origin.removesuffix(".git") != url.removesuffix(".git"):
        return report.fail(repo.name, f"already has another origin: {origin}", f"git -C {repo.name} remote -v")
    problems = len(report.problems)
    hygiene.check_repo(ws, repo, report)
    if any(not a.endswith("noreply.github.com") for a in core.git(repo.path, "log", "--format=%ae%n%ce").split()):
        report.fail(repo.name, "its history contains a private e-mail address", "rewrite these commits before the first upload")
    if len(report.problems) > problems:
        return
    todo = ([] if remote else ["create it as private"]) + ["switch Actions off"] + ([] if origin else ["add the remote"]) + [f"push {ws.default_branch}"]
    report.data.setdefault("actions", {})[repo.name] = todo
    report.line(f"{repo.name}: {', '.join(todo)}")
    if not apply:
        return
    if not remote:
        gh("repo", "create", f"{org}/{repo.name}", "--private", "--disable-wiki", "--description", repo.purpose)
    gh("api", "-X", "PUT", f"repos/{org}/{repo.name}/actions/permissions", "-F", "enabled=false")
    if not origin:
        core.git(repo.path, "remote", "add", "origin", url)
    core.git(repo.path, "push", "-q", "-u", "origin", ws.default_branch)
