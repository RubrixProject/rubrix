# Status of workspace

Progress of the project as a whole is in [handbook/status.md](handbook/status.md). This page is about the `dev` tool and shared settings.

## Works today

- `dev bundle` builds the portable Windows player and server with licence texts. `dev native PROJECT` builds trusted Rust source and a cooked scene into a Windows game. Studio previews remap paths in the portable module.
- All commands shown by `dev --help`, except those listed as planned there.
- Tested on Windows 11 with Python 3.12, Git 2.56 and Rust 1.100. Written with Linux and macOS in mind, never run there.
- `dev test workspace` runs twelve test files at once, with runtime depending on the machine and other builds.
- `dev deps --advisories` and `dev verify` compare all locked crates with the public list of known vulnerabilities.
- `dev kit` builds the creator CLI and its headless preview programs. With project arguments it forwards operations to the Rust CLI.
- `dev studio` builds Rubrix Studio with everything that it starts, and opens a copy of it, so an open editor never blocks a build. Its window was only opened outside of every monitor here.
- `brand/` has the marks of our products. One script draws all files, and a test says whether somebody has changed one by hand.
- `dev serve` hosts a sample locally or on a LAN, optionally with simulated clients. `dev play --join` connects to the printed address.
- `dev run` plays sample games in the sandbox, `dev play` does it in a window, `dev bench` measures and compares.
- `dev render` draws a scene from code, a glTF model or a sample game into a file, on DX12, Vulkan or WARP.
- `dev graphics-check` builds one file that measures other computers, and examines that it needs nothing and tells nothing about this one.
- `dev github` was tested against a stand-in for the GitHub program, never against GitHub itself.

## In progress

The repository setup recognizes the inherited Actions allowlist, requires immutable action references and binds required checks to GitHub Actions. This matches the deployed policy.

Full verification now fetches each locked workspace graph before running offline license and cross-target checks. A failed fetch stops verification with the repository and Cargo log.

The rubrix entry point coordinates six independently buildable components, CI, Windows release tools and review evidence. [Status](handbook/status.md) and [release procedure](preview/README.md). The Phase 8 integration lock follows owner approval of the sensitive changes. The owner confirmed source, branding and Windows preview redistribution clearance on 24 December 2026. The website and Phase 9 reviews are outside this work.

## Next

Follow the [release checklist](handbook/engineering/going-public.md) and collect [external acceptance evidence](handbook/phases/phase-8-session.md). The [human code review](handbook/phases/phase-8-review.md) is recorded.

## Known problems

- The existing `ttf-parser` maintenance warning remains. The seven-day dependency rule keeps Studio on earlier releases of cc, libc, rustix and smallvec than the engine. Align them in the regular update window, from 30 December 2026 on.
- Nothing removes single outdated build results. `dev clean` works on whole groups. Cargo is preparing its own cleaning.

Standalone builds preserve development line tables for game diagnostics and apply the same dependency profile to nested Cargo runs.
The optional community repository stays outside the integration lock. Test fixtures now include the documentation linked from the handbook.

Administration, publication filtering and checksum failures are exercised against local fixtures. The free RubrixProject organization and eight independent repositories have been provisioned.

The standalone demo now has a companion notice file. Review builds are signed with disposable test identities. Public upload requires reviewed source tags and the official game signer. The standalone formatter checks all local workspace members without following other repositories’ test dependencies.

Phase 8 validation passed on the local Windows candidates, with unresolved external checks and one intermittent WARP failure recorded in the [verification record](handbook/phases/phase-8.md#verification-record).

The integration lock now includes the [Engine test fixes](https://github.com/RubrixProject/engine/pull/1) and the matching [Studio](https://github.com/RubrixProject/studio/pull/1) and [Launcher](https://github.com/RubrixProject/launcher/pull/1) pins. Contracts, SDK and games keep their earlier revisions. Run `python workspace/prepare.py --check` from the parent to reproduce the set.
