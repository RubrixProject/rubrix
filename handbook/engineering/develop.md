# Build one repository or the integrated platform

A player only needs a [portable download](../../preview/START-HERE.md). Source builds require Git, Python 3.11 or newer, [rustup](https://rustup.rs) and on Windows the Visual Studio C++ build tools with a Windows SDK. Rust 1.100.0, rustfmt, Clippy and wasm32-unknown-unknown are pinned. The first build needs downloads. Windows 11 x64 is the reference environment. Linux jobs cover contracts, SDK and game crates only.

Use `workspace.lock` from the exact rubrix revision you want. The six component commits are pinned separately from Cargo's third-party dependencies. The optional [initial snapshot](../../preview/review.json) exists for the historical staging rehearsal. It is not the active integration lock.

## Just Engine

Start in an empty parent directory. Use the same procedure with the name of any product repository.

    git clone https://github.com/RubrixProject/engine.git
    cd engine
    python prepare.py --check
    git switch -c improve-camera
    cargo test --locked --workspace

The helper fetches the exact commit of contracts and SDK, checks the local Git state and runs format, lint, build and test commands. It never resets an existing checkout. It writes build products to target. Run `python prepare.py` without --check for sources alone. Rust-only third-party versions come from that repository's Cargo.lock. Before disconnecting, run `cargo fetch --locked` in each dependency workspace to include non-host targets. Full verification does this automatically before checking licenses and offline dependency trees. Use `CARGO_NET_OFFLINE=true` to keep nested Cargo calls offline too.

A Studio checkout needs the Engine libraries and helpers, contracts, and the SDK explorer module. Launcher consumes Engine tool libraries and contracts, with no build-time SDK dependency. Its trusted runtime comes from a separate Engine build. SDK uses contracts only. Games directly link SDK with contracts transitively. They use Studio and Launcher executables only for the end-to-end demonstrations. [Repository map](../repositories.md)

## Two editable repositories

Start with Studio’s prepared siblings. In engine create a feature branch at the pinned revision and edit the code. Back in studio run `python prepare.py --local engine --check`. Explicit local overrides use the sibling without modifying it. Repeat --local for each intentionally changed dependency. The option is rejected in automation. To compare against the original set use another empty parent with the first commands. A single-component source update is a change to sources.json, which must name full commits. Review Cargo.lock separately where the registry graph changes.

## Integrated development

Clone **rubrix as workspace**. This name is the local folder expected by the dev launcher and hooks. This repository owns the handbook, automation and lock.

    git clone https://github.com/RubrixProject/rubrix.git workspace
    python workspace/prepare.py --check
    .\dev status
    .\dev lock check
    .\dev kit
    .\dev bundle
    .\dev run playground --release

For public release source ZIPs, extract the component folders beside each other and rename rubrix to workspace. These are source snapshots without Git metadata. Build with Cargo from the component folders or clone the tagged repositories for the Git-based dev tool. On a POSIX shell use python3 and ./dev. The full command uses the recorded compatible set, installs managed files and hooks, then runs verification. Use `dev check --dependents` and `dev test --dependents` during development. Human interaction, GPU, LAN and performance checks are separate. See [testing](testing.md). Use full source checkouts and fetch more history for older task branches if the helper fetched just one commit.

For a **local review rehearsal** clone the workspace review branch into its own parent as workspace, then run `python workspace/prepare.py --review --mirror PATH_TO_REVIEW_REPOS`, `python workspace/tool/dev.py bootstrap` and `python workspace/tool/dev.py verify`. The mirror is a local parent containing the six checked repositories. It supplies Git objects only. No build files or private settings are copied. The main lock does not move.

## Integration, coordinated changes and rollback

Each dependency-consuming repository polls only its build and test sources twice a day or on manual dispatch. The resolver selects merged heads and compares pins. A separate read-only Windows job checks the candidate. A trusted job re-creates the metadata on a fresh runner using the original base and the validated SHAs. It pushes only a deterministic bot branch and opens a same-repository PR. Stale bases fail. Unchanged sets skip the build and PR. Review failures in the Actions run for that repository. Inspect the first incompatible crate, fixture or test before trying again.

Main integration waits for all downstream pins to agree. The candidate runs full verification including policy checks and workflow consistency. Only the proposal branch gets the generated lock. The pull request and human review policy control advancement of main. No bot merges. The built-in token needs repository contents and pull-request writes only in the proposal job, plus permission to create PRs. [GitHub may require approval for bot-triggered CI](https://docs.github.com/en/actions/concepts/security/github_token). No App, external write token or personal credential is required for polling. For immediate cross-repository dispatch use a separately installed GitHub App on selected repositories with Actions write for workflow dispatch. Do not share that credential with PR jobs.

For a breaking contract, introduce versioned records and adapters first. Test both lines, prepare matching source-pin PRs bottom up and retire the older reader only when no supported set needs it. If registry dependencies change, update that Cargo.lock explicitly on the coordinated branch. A red standalone check blocks the bot proposal. A mixed set blocks integration. Restore a previous release by cloning the exact rubrix tag into a fresh parent, running the same command and switching consumers to that immutable set. Revert the lock by reviewed pull request. Never retag a release or overwrite a signed game version.
