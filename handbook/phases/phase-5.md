# Phase 5: headless authoring

**State** — implemented on Windows. The [result](#result) records the automated checks, human review and scope limits. The next phase is [visual authoring](phase-6.md).

## Goal

A creator builds, inspects, changes, renders and undoes a 10,000-object level from a script. Rubrix Studio, the command line and a local AI tool will use the same Rust library. See [D-0014](../decisions/0014-one-authoring-core.md), the [Studio design](../planned/studio.md), [roadmap](../roadmap.md) and `contracts/docs/later-contracts.md`.

## What must exist

- Version 0 project, scene, prefab and operation contracts. Stable sorted text, permanent 64-bit object ids, references by id, prefab overrides and explicit format versions.
- An authoring library and command line in the `studio` repository. About 25 checked operations cover hierarchy, transforms, prefabs, import, materials, lights, cameras, bodies and building. Atomic groups have one undo step and a readable difference.
- Repeatable import of glTF and textures through the existing pipeline, cooked static scenes, offscreen pictures and timing reports through Rubrix Engine.
- Local MCP access over standard input and output. Search, describe and run the same operations. Reading, editing, import, execution, networking and publishing have separate permissions. Keep networking and publishing outside this phase.

## Order and criteria

| Package | Evidence for completion |
|---|---|
| 5.1 Contracts | Round trips preserve ids and bytes. Damaged files, invalid references, cycles and unsupported versions have useful errors |
| 5.2 Operations | A seeded run of 1,000 valid edits undoes exactly. An invalid edit in a transaction leaves the original intact |
| 5.3 Assets and runtime | The same sources and settings give the same cooked output. A 10,000-object level is created, changed, rendered and undone without a window. Record time, memory and pictures |
| 5.4 Command line and MCP | Equivalent edits from the library, command line and a local tool produce identical project bytes. Demonstrate a permission refusal and one grouped edit with before and after pictures |
| 5.5 Finish | A person reviews the difference for a level made through the tool. Report every criterion, update decisions and evidence, run `dev verify` and record compatible revisions |

Follow the [testing](../engineering/testing.md), [security](../engineering/security.md) and [performance](../engineering/performance.md) rules. Start shared changes in contracts. Leave the editor window, terrain, timelines, node graphs, collaboration, distribution and backend services for later.

## Result

Completed on 24 December 2026 on the Windows reference machine. See [the measurements](../evidence.md#headless-authoring-phase-5) and `studio/README.md` for commands. [D-0014](../decisions/0014-one-authoring-core.md) was confirmed and [D-0032](../decisions/0032-authoring.md) records the document and history decisions.

| Criterion | Evidence |
|---|---|
| 5.1 Contracts | Version 0 project, operation and level layouts. Exact text round trip, binary fixture, damaged lengths, duplicate ids, cycles, stale versions, broken links and source files tested |
| 5.2 Operations | 24 typed edits, preview and persistent undo/redo. Seed 73, 1,000 real edits undone exactly and redone to the same bytes. Invalid mixed batches leave no partial changes. A stale writer is refused |
| 5.3 Assets and runtime | Original GLB, glTF with a separate buffer and PNG. Regenerating the ignored cache in a clean source copy produced the identical level hash. Through the public operations a 10,000-object scene was created, saved, reopened, rendered, changed, rendered again, undone and rendered to an identical image. A 100,000-object run covered authoring, build, queries, undo and redo |
| 5.4 CLI and MCP | A compiled stdio server completed initialize, discovery and tools/call. The same batch through Rust, CLI and MCP gave identical source bytes. Denied imports, execution and interactive play were checked. The public example also received inline image content |
| 5.5 Review | The owner reviewed the before and after pictures and the 27-record difference for Sunbell Quay and confirmed the intended railings, lanterns, pennants and lighting change. This review covered the change, not interactive play |

**Reproduce.** Run `dev kit`, then `python studio/examples/sunbell.py build/cargo/release/kit.exe build/new-quay` with a new directory. The script generates original sources, uses CLI and real MCP operations and verifies preview, save, reopen, hashes, undo, redo, simulation, screenshots and a four-player loopback session. The installed local example is in `build/phase5/Sunbell`. For a person only, `build/phase5/play.cmd` and `build/phase5/multiplayer.cmd` open the experience. The latter adds three simulated clients.

**Checks.** `dev check --all`, `dev test --dependents` on the changed Rust repositories, `dev test workspace`, engine GPU and slow suites and `dev bench`. The cooked reference was checked on DX12, Vulkan and WARP. Full verification and the lock close the phase. The old font maintenance warning remains. The new Studio lock uses older cc and libc than the existing engine lock because of the seven-day rule. Revisit in the normal dependency window.

**Boundaries.** No graphical editor, package distribution, external networking tools, account or model-provider integration. MCP is through local stdio. The actual Codex and Claude Code applications were not reconfigured. Static colliders are authored. Gameplay owns dynamic bodies. Properties remain metadata, with a separate start argument for a custom Wasm module. One source file, no nested prefab instances, no automatic history cache collection. Window play was tested away from the desktop without focus or audible output. The [earlier findings](phase-4.md#result), including crowded corrections, interpolation delay, physical LAN, Linux and input checks, remain open. No Phase 6 implementation was started.
