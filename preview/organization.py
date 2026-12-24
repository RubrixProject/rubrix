"""Prepare only the Rubrix Project organization. Defaults to a read-only plan."""
import argparse
import json
import subprocess as sp

ORG = "RubrixProject"
DESCRIPTION = "An independent game creation platform built with Rust and WebAssembly. Create, share and host games on your own terms."
REPOS = {
    "rubrix": ("Start here. Build Rubrix, download tools, explore the architecture and contribute.",
               ["rubrix","rust","webassembly","gamedev","game-development","self-hosted"]),
    "engine": ("Rubrix Engine. Sandboxed games, rendering, physics and multiplayer servers.",
               ["rubrix","game-engine","rust","wasmtime","wgpu","multiplayer"]),
    "studio": ("Rubrix Studio. Visual editing, headless authoring, asset tools and MCP.",
               ["rubrix","level-editor","rust","mcp","game-development"]),
    "launcher": ("Rubrix Launcher. Install portable games, play offline and host independent rooms.",
                 ["rubrix","game-launcher","self-hosted","rust"]),
    "sdk": ("rubrix-sdk. Rust and WebAssembly game APIs and macros under MIT OR Apache-2.0. Reusable sample code under 0BSD.",
            ["rubrix","rust","sdk","webassembly"]),
    "contracts": ("Versioned Rubrix interfaces, schemas, file formats and compatibility fixtures.",
                  ["rubrix","rust","protocol","specification"]),
    "games": ("Editable Rubrix games, the Tideball physics arena and reproducible workloads.",
              ["rubrix","gamedev","multiplayer","webassembly","examples"]),
    ".github": ("Rubrix Project profile and shared contributor resources.",["rubrix","community"]),
}

def api(method, endpoint, data=None):
    cmd=["gh","api","--hostname","github.com","-X",method,endpoint]
    if data is not None: cmd+=["--input","-"]
    done=sp.run(cmd,input=json.dumps(data).encode() if data is not None else None,capture_output=True,timeout=60)
    if done.returncode:
        raise RuntimeError(f"{endpoint}: {done.stderr.decode(errors='replace')[:250]}")
    return json.loads(done.stdout) if done.stdout.strip() else None

def protect_tags(endpoint):
    """Only owners can create version tags. Even owners cannot move or delete them."""
    current={r["name"]:r for r in api("GET",endpoint+"/rulesets?includes_parents=false&per_page=100")}
    for label,types,actors in (
        ("Rubrix version creation",["creation"],[dict(actor_type="OrganizationAdmin",bypass_mode="always")]),
        ("Rubrix immutable versions",["update","deletion"],[]),
    ):
        body=dict(name=label,target="tag",enforcement="active",bypass_actors=actors,
                  conditions={"ref_name":{"include":["refs/tags/v*"],"exclude":[]}},
                  rules=[{"type":kind} for kind in types])
        if label in current:
            if current[label]["target"]!="tag": raise ValueError("unrelated ruleset")
            api("PUT",endpoint+"/rulesets/"+str(current[label]["id"]),body)
        else:
            api("POST",endpoint+"/rulesets",body)


def configure(stage, identity):
    org=api("GET","orgs/"+ORG)
    if org["login"]!=ORG or org["plan"]["name"].lower()!="free":
        raise RuntimeError("expected RubrixProject on GitHub Free")
    account=api("GET","user")
    owner=api("GET",f"user/memberships/orgs/{ORG}")
    if owner.get("role")!="admin" or owner.get("state")!="active":
        raise RuntimeError("active owner required")
    if stage!="plan" and identity!=str(org["id"]):
        raise RuntimeError("supply the numeric organization ID from the read-only plan")
    existing={r["name"]:r for r in api("GET",f"orgs/{ORG}/repos?type=all&per_page=100")}
    if set(existing)-set(REPOS) or any(r["fork"] or r["archived"] or r["owner"]["id"]!=org["id"] for r in existing.values()):
        raise RuntimeError("unexpected repositories or owner. No changes")
    print("Owner",account["login"],"organization",org["id"],"plan",org["plan"]["name"])
    for name in REPOS:
        print(name,existing.get(name,{}).get("visibility","missing"))
    if stage=="plan": return
    if stage=="private":
        if any(not repo["private"] or repo["size"] for repo in existing.values()):
            raise RuntimeError("only initialize an empty organization")
        api("PATCH","orgs/"+ORG,dict(name="Rubrix Project",description=DESCRIPTION,
                default_repository_permission="none",members_can_create_repositories=False))
        for name,(description,topics) in REPOS.items():
            if name not in existing:
                api("POST",f"orgs/{ORG}/repos",dict(name=name,private=True,has_wiki=False,
                        description=description,auto_init=False))
            endpoint=f"repos/{ORG}/{name}"
            api("PUT",endpoint+"/actions/permissions",dict(enabled=False))
            api("PUT",endpoint+"/topics",dict(names=topics))
        return
    if set(REPOS)!=set(existing) or any(r["private"] or r["default_branch"]!="main" for r in existing.values()):
        raise RuntimeError("secure only the approved public repositories on main")
    for name,(description,topics) in REPOS.items():
        endpoint=f"repos/{ORG}/{name}"
        api("GET",endpoint+"/branches/main")
        api("PATCH",endpoint,dict(description=description,has_wiki=False,delete_branch_on_merge=True,
                                 allow_auto_merge=False))
        api("PUT",endpoint+"/topics",dict(names=topics))
        api("PUT",endpoint+"/private-vulnerability-reporting")
        api("PUT",endpoint+"/actions/permissions",dict(enabled=True,allowed_actions="selected",sha_pinning_required=True))
        # Writing an inherited organization policy again returns HTTP 409.
        path=endpoint+"/actions/permissions/selected-actions"
        policy=dict(github_owned_allowed=True, verified_allowed=False, patterns_allowed=[])
        if api("GET",path)!=policy:
            api("PUT",path,policy)
        api("PUT",endpoint+"/actions/permissions/workflow",dict(default_workflow_permissions="read",
                             can_approve_pull_request_reviews=name not in (".github","contracts")))
        contexts=["required"] if name==".github" else ["required","review/sensitive"]
        # Only the GitHub Actions app can satisfy the required checks.
        checks=[dict(context=context,app_id=15368) for context in contexts]
        api("PUT",endpoint+"/branches/main/protection",dict(required_status_checks=dict(strict=True,checks=checks),
            enforce_admins=True,restrictions=None,required_pull_request_reviews=dict(dismiss_stale_reviews=True,
            required_approving_review_count=0),allow_force_pushes=False,allow_deletions=False,
            required_conversation_resolution=True))
        protect_tags(endpoint)
        print("Configured",name)
    print("Run CI and verify checks before accepting changes.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=["plan","private","secure"],default="plan",nargs="?")
    p.add_argument("--org-id")
    args=p.parse_args()
    try:
        configure(args.stage,args.org_id)
    except (RuntimeError, ValueError, KeyError) as error:
        raise SystemExit(str(error))
