# Human review before integration and distribution

**Accepted on 24 December 2026.** The project owner confirmed in writing that they personally read all listed sensitive changes and had no blocking findings. This includes the Phase 8 evidence below. The owner also confirmed name, marks and redistribution clearance for the source and Windows developer preview under [D-0036](../decisions/0036-preview-licensing.md). Native game redistribution remains on hold. The approval covers the inspected code. Any later sensitive change requires its own inspection.

The inspection used the [Phase 7 revisions](phase-7.md#compatible-review-revisions), local workspace e53933d and the Phase 8 review set below. Original review commits are retained locally. Public commits use separate histories. The numbered decisions, code paths and scope below remain applicable.

| Component | Inspected Phase 8 code revision |
|---|---|
| contracts | af3fd89de791a40250c902668081501ae0640de8 |
| sdk | e755aa18d55354728057ee5e5c2bc4414b22b818 |
| engine | ec7ee8e7a44d1f26fdf5a7f64e0b68ff82e0fbed |
| studio | ef7aed6aaf3186f0ac51ffafa26bef16cbe3afe4 |
| launcher | 74b87284a160a0785799f795ed278e647692d040 |
| games | ae3c5f735014e07f63060ff0e0ffd7dcd05dd79c |
| workspace | 47d164a965fb8eb7ab4ff371a5d0afc44c90aab7 |
| community | f3fe6a1b5b96988b533e799312ba4ac78fdabcbe |

| Scope and responsible reviewer | Files and decisions to check | Decision |
|---|---|---|
| 4 · transport and server maintainer | Engine 3535865, `crates/transport/src` and `crates/server/src/authority.rs`. Follow temporary certificate creation, pin binding to an invitation, reconnect secret generation, comparison, expiry, replacement and ownership. Keep secrets out of logs, game state and room crossings. Check full, expired and reconnecting seats. | Accepted |
| 6 · Windows isolation reviewer | Engine 82d2652, `crates/sandbox/src/windows.rs`, Turn and its Drop. Inspect mutex scope, handle lifetime, thread affinity, abandoned/error paths and concurrent AppContainer profile creation. Keep all existing isolation restrictions. | Accepted |
| 6 · Windows unsafe code reviewer | Engine f69be3c and 0d1bb34, `crates/window/src/native_tool.rs`. Inspect ownership and lifetime of HWND, COM, dialogs, clipboard memory, error handling and alerts. In particular verify clipboard ownership on an open with null owner, and allocation cleanup on lock failure. | Accepted |
| 7 · format maintainer | Contracts d4654b6, `crates/package-format/src/lib.rs`, tests and `docs/packages.md`. Trace canonical lengths, signature coverage, fixed limits, duplicate records, object hashes, trailing bytes, compatibility and invalid fixtures. | Accepted |
| 7 · creator tools maintainer | Studio 14d5a09, `crates/kit/src/export.rs` (key, make), actions.rs, runtime.rs, main.rs, tests/protocol.rs and Studio export sheet. Inspect key location, access control, exclusive creation, backup and recovery, export permission combinations, source confinement, cover and module sanitisation. No project-selected key, native path or publication. | Accepted |
| 7 · installation and hosting reviewer | Launcher 56f8a1d, `crates/delivery/src` (source, network, store, runtime and bin/rubrix), launcher screens and shell, File associations.ps1. Check consent before contact, untrusted discovery, pinning, range and size checks, atomic install and restart, leases, cancellation, trusted binary selection, command quoting, HKCU rollback and no overwrite. | Accepted |
| 7 · runtime reviewer | Engine 6b70b2f, `crates/supervisor/src`, game-host, headless run-game, server authority, main and visitor, native-player. Inspect installed level reconstruction, preparation and validation under restriction, cache provenance, seed/level binding, host limits, process termination and explicit trusted-only native export. | Accepted |
| 7 · distribution maintainer | Workspace e53933d, `tool/devtool/portable.py`, games.py and cli.py. Inspect remapping, allowlisted helpers, notices, generated native build and separation of trusted and downloaded files. | Accepted |
| 8 · release maintainer | Check candidate pin set and history audit, origin of release inputs, signing profile isolation, review and release permissions, notices, clean install and exact downloaded checksums. Inspect any subsequent changes to sensitive files above. | Accepted |

Use the [Windows session](phase-7-session.md) and the [Phase 7 verification record](phase-7.md#verification-record) for commands, including the two-library distribution test. Keep results of the [input](phase-3-session.md), [network](phase-4-session.md) and [editor](phase-6-session.md) sessions separate. The Phase 4 and 6 local merges did not authorize public distribution. A rejection blocks that path until corrected and reread. Only integrate approved changes bottom up, run full verification, then record clean main revisions using `dev lock write`. No rented server or public port is needed for review.


## Phase 8 evidence and follow-up

- Inspect the no-argument recording fix in `studio/crates/kit/src/runtime.rs` and the optional timing output in `engine/crates/pictures/src/bin/render.rs`. Game, level and package interfaces did not change.
- One verification run with other builds active saw Windows exception 0xc0000005 during Show::open in the WARP test walls_that_fill_the_picture_are_left_out (`engine/crates/player/tests/shown.rs`). The isolated process ended. One serial rerun and four parallel reruns of that test binary all passed. Root cause unknown. No limit, assertion or isolation policy changed. Repeat independently and capture a diagnostic on recurrence before closing this finding.
- Release review includes `workspace/preview/distribution.py`, `workspace/preview/publish.py`, `workspace/preview/organization.py` and `workspace/preview/workflows.py`. Confirm the exact approved clean root mapping, rights and release identity before running write operations. The provided game uses an ephemeral rehearsal identity.

The [verification record](phase-8.md#verification-record) includes the repeat checks and unresolved WARP observation. Human code acceptance does not complete the hardware and independent participant tests.
