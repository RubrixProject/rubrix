# Decisions

One page per decision: what, why, what was rejected, and what would change it. This folder is the only authority for decisions. Other pages link here instead of repeating them.

**Status:** *accepted* = follow it. *Provisional* = the current choice, expected to be checked again. *Proposed* = to be proven. *Recommended* = needs somebody outside engineering to confirm.

| No. | Decision | Status | Concerns |
|---|---|---|---|
| [D-0001](0001-rust-first.md) | Rust for the product, Python for the workspace tool | accepted | all |
| [D-0002](0002-games-are-wasm.md) | Games are portable WebAssembly modules | accepted | contracts, sdk, engine |
| [D-0003](0003-wasmtime-lts.md) | Wasmtime's long-term release, safe API only | accepted | engine |
| [D-0004](0004-game-owns-its-world.md) | The game owns its world | accepted | contracts, sdk, engine |
| [D-0005](0005-compile-on-the-players-machine.md) | Native code never travels | accepted | engine, launcher, hub |
| [D-0006](0006-one-restricted-process-per-game.md) | One restricted process per game | accepted | engine, launcher |
| [D-0007](0007-stop-runaway-games-by-process.md) | A runaway game is stopped by ending its process | accepted | engine |
| [D-0008](0008-tables-not-an-own-ecs.md) | Typed tables, `bevy_ecs` optional, no own ECS | accepted | sdk, engine |
| [D-0009](0009-own-renderer-on-wgpu.md) | Our own renderer on wgpu | accepted | engine |
| [D-0010](0010-dx12-default-on-windows.md) | DX12 default on Windows, image tests on every backend | provisional | engine |
| [D-0011](0011-rapier-first.md) | Rapier first, Jolt as the named replacement | accepted | engine |
| [D-0012](0012-quic-and-own-replication.md) | quinn, own replication, the server decides | accepted | contracts, engine |
| [D-0013](0013-engine-runs-without-graphics.md) | The engine runs without graphics, window or sound | accepted | engine, studio |
| [D-0014](0014-one-authoring-core.md) | One authoring core for Studio, command line and AI | accepted | studio, contracts |
| [D-0015](0015-egui-for-our-tools.md) | egui for our tools, another system inside games | accepted | studio, launcher, engine |
| [D-0016](0016-one-hub-executable.md) | The hub is one program that anyone can host | accepted | hub, launcher |
| [D-0017](0017-packages-and-independence.md) | Games are packages that work without us | accepted | contracts, engine, launcher, hub |
| [D-0018](0018-licences-and-contributions.md) | Original licensing recommendation | replaced for the preview by D-0036 | all |
| [D-0019](0019-compatibility-promises.md) | What must keep working | accepted | contracts, engine, hub |
| [D-0020](0020-repositories.md) | Several repositories with `contracts` at the bottom | accepted | all |
| [D-0021](0021-paths-between-repositories.md) | Relative paths between repositories, recorded revisions | accepted | all |
| [D-0022](0022-build-folders.md) | One build folder per checkout | accepted | all |
| [D-0023](0023-dev-tool-in-python.md) | The `dev` tool is Python without packages | accepted | workspace |
| [D-0024](0024-local-validation.md) | Checks run locally | replaced by D-0037 | all |
| [D-0025](0025-codename-stays-out-of-code.md) | The codename stays out of code and formats | replaced by D-0030 | all |
| [D-0026](0026-dependency-policy.md) | Few dependencies, exact versions, updated together | accepted | all |
| [D-0027](0027-reload-and-saves-by-field.md) | Reload and saves move tables by field number | accepted | contracts, sdk, engine |
| [D-0028](0028-supporting-libraries.md) | Supporting libraries: window, sound, maths, assets, installer | provisional | all |
| [D-0029](0029-marks-instead-of-calls.md) | Marked columns for bodies, cameras and words. Questions are answered in the next tick | accepted | contracts, sdk, engine |
| [D-0030](0030-rubrix.md) | Rubrix and its product names | accepted | all |
| [D-0031](0031-prediction.md) | Replay movement from visible rows | accepted | contracts, sdk, engine |
| [D-0032](0032-authoring.md) | Canonical scene records, change journals and cooked levels | accepted | contracts, engine, studio |
| [D-0033](0033-one-red-block.md) | One red block for all products, one typeface for our tools | accepted | all |
| [D-0034](0034-everybody-meets-at-the-file.md) | Studio, command line and agents meet at the source file | accepted | studio |
| [D-0035](0035-portable-releases.md) | Signed playable releases, storage and independent invitations | accepted for v0 | contracts, studio, engine, launcher |
| [D-0036](0036-preview-licensing.md) | Preview licensing and native distribution hold | accepted | all |
| [D-0037](0037-public-workspace.md) | Independent clones, tested pins and hosted CI | accepted | all |

Rejected and postponed ideas that have no page of their own are in [not chosen](../not-chosen.md).

## Adding or changing one

- Write a page only for choices that are costly to reverse, or that somebody will question again. Small choices belong in code comments or commit messages.
- Take the next number, keep it under one page, and add it to the table. Copy the headings of an existing page.
- To change a decision, write a new page and set the old one to "replaced by D-xxxx". Do not delete it.
- Say what kind of evidence there is: measured, documented, third party, estimate, or untested.
