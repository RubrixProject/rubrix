"""Generate independent CI and local-token update workflows. No remotely included scripts."""
from pathlib import Path
import argparse

BASE=Path(__file__).resolve().parents[2]
RUST=("contracts","sdk","engine","studio","launcher","games")
CHECKOUT="""      - uses: actions/checkout@de0fac2e4500dabe0009e67214ff5f5447ce83dd # v6.0.2
        with:
          path: project-dir
          persist-credentials: false
"""
CACHE="""      - uses: actions/cache@caa296126883cff596d87d8935842f9db880ef25 # v5
        with:
          path: |
            ~/.cargo/registry/cache
            ~/.cargo/registry/index
          key: registry-${{ runner.os }}-${{ hashFiles('project-dir/Cargo.lock', 'project-dir/workspace.lock') }}
          restore-keys: registry-${{ runner.os }}-
"""
VERIFY="""name: Verify
on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:
permissions:
  contents: read
concurrency:
  group: verify-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true
jobs:
  build:
    strategy:
      fail-fast: false
      matrix:
        os: [PLATFORMS]
    runs-on: ${{ matrix.os }}
    timeout-minutes: 55
    steps:
"""+CHECKOUT+CACHE+"""      - name: Fetch locked sources, build and test
        working-directory: project-dir
        run: python prepare.py --check
  required:
    if: always()
    needs: build
    runs-on: ubuntu-latest
    steps:
      - run: test "${{ needs.build.result }}" = success
"""
UPDATE="""name: Propose compatible sources
on:
  schedule:
    - cron: 'MINUTE */12 * * *'
  workflow_dispatch:
permissions:
  contents: read
concurrency:
  group: update-sources
  cancel-in-progress: false
jobs:
  resolve:
    if: github.repository_owner == 'RubrixProject' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    timeout-minutes: 10
    outputs:
      pins: ${{ steps.next.outputs.pins }}
      id: ${{ steps.next.outputs.id }}
    steps:
"""+CHECKOUT+"""      - id: next
        working-directory: project-dir
        run: python3 prepare.py --propose
  compatibility:
    needs: resolve
    if: needs.resolve.outputs.id != ''
    runs-on: windows-latest
    timeout-minutes: 55
    steps:
"""+CHECKOUT+CACHE+"""      - name: Test these exact sources with read-only permissions
        working-directory: project-dir
        env:
          PINS: ${{ needs.resolve.outputs.pins }}
        run: python prepare.py --candidate $env:PINS --check
  propose:
    needs: [resolve, compatibility]
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: write
      pull-requests: write
    steps:
"""+CHECKOUT+"""      - name: Recreate only the tested metadata on the trusted base
        working-directory: project-dir
        env:
          PINS: ${{ needs.resolve.outputs.pins }}
        run: python3 prepare.py --candidate "$PINS"
      - name: Propose, never merge
        working-directory: project-dir
        env:
          GH_TOKEN: ${{ github.token }}
          BRANCH: bot/pins-${{ needs.resolve.outputs.id }}
        run: |
          set -euo pipefail
          test "$(gh api "repos/$GITHUB_REPOSITORY/commits/main" --jq .sha)" = "$GITHUB_SHA"
          if ! git ls-remote --exit-code origin "refs/heads/$BRANCH"; then
            git config user.name 'github-actions[bot]'
            git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
            git switch -c "$BRANCH"
            git add -- LOCKFILE
            git commit -s -m "Update tested Rubrix sources"
            gh auth setup-git
            git push origin "HEAD:refs/heads/$BRANCH"
          fi
          if [ "$(gh pr list --state all --head "$BRANCH" --json number --jq length)" = 0 ]; then
            gh pr create --head "$BRANCH" --base main --title "Update tested Rubrix sources" --body "Review the pinned revisions. Approval of workflow runs may be needed. Compatibility run $GITHUB_RUN_ID."
          fi
"""
# Never check out PR code here. All event data stays out of the shell and source text.
REVIEW="""name: Human review
on:
  pull_request_target:
    types: [opened, synchronize, reopened, ready_for_review]
  issue_comment:
    types: [created]
permissions:
  contents: read
  pull-requests: read
  statuses: write
jobs:
  classify:
    if: github.event_name == 'pull_request_target' || (github.event.issue.pull_request && startsWith(github.event.comment.body, '/review '))
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - name: Require an owner to record review of the exact head
        env:
          GH_TOKEN: ${{ github.token }}
        shell: python
        run: |
          import os, json, subprocess, re
          data=json.load(open(os.environ["GITHUB_EVENT_PATH"]))
          base="repos/"+os.environ["GITHUB_REPOSITORY"]
          def api(path,*args):
              return subprocess.check_output(["gh","api",base+path,*args])
          number=int(data.get("number") or data["issue"]["number"])
          pr=json.loads(api(f"/pulls/{number}"))
          sha=pr["head"]["sha"]
          comment=data.get("comment")
          if comment:
              if comment["body"].strip()!="/review "+sha or comment["user"]["type"]!="User":
                  raise SystemExit("Use /review followed by the full current commit")
              role=json.loads(api("/collaborators/"+comment["user"]["login"]+"/permission"))
              if role["permission"]!="admin": raise SystemExit("Owner review required")
          files=sum(json.loads(api(f"/pulls/{number}/files?per_page=100","--paginate","--slurp")),[])
          sensitive=r"(^|/)(sandbox|package-format|transport|delivery|game-host|supervisor|server|native-player|window|kit|launcher|studio|preview|hooks|workflows)(/|$)|[.]ps1$|prepare[.]py$|portable[.]py$|build[.]rs$"
          def needs(f):
              if any(re.search(sensitive,f.get(k,"")) for k in ("filename","previous_filename")): return True
              if f["filename"].endswith((".rs",".py",".toml",".sh",".cmd",".yml",".yaml")):
                  return not f.get("patch") or bool(re.search(r"unsafe|signing|password|credential|secret|private.key|login|package.format|sandbox",f["patch"],re.I))
              return False
          if len(files)!=pr["changed_files"] or json.loads(api(f"/pulls/{number}"))["head"]["sha"]!=sha:
              raise SystemExit("Incomplete file list or head changed")
          approved=bool(comment) or not any(map(needs,files))
          detail="Owner reviewed this commit" if comment else ("No sensitive change detected" if approved else "Owner must read the change and comment /review FULL_SHA")
          api("/statuses/"+sha,"-f","context=review/sensitive","-f","state="+("success" if approved else "pending"),"-f","description="+detail)
"""
HEADER="# Generated by rubrix/preview/workflows.py\n"

def generate(check=False):
    for i,repo in enumerate((*RUST,"workspace")):
        platforms="windows-latest, ubuntu-latest" if repo in ("sdk","contracts","games") else "windows-latest"
        docs={"verify":VERIFY.replace("PLATFORMS",platforms),"review":REVIEW}
        if repo!="contracts":
            lock="workspace.lock" if repo=="workspace" else "sources.json"
            docs["update"]=UPDATE.replace("MINUTE",str(i*8+3)).replace("LOCKFILE",lock)
        for key,body in docs.items():
            dest=BASE/repo/".github/workflows"/(key+".yml")
            src=HEADER+body.replace("project-dir",repo)
            if check:
                if dest.read_text()!=src: raise ValueError(f"{repo}: regenerate {key}")
            else:
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_text(src,newline="\n")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    generate(**vars(parser.parse_args()))
