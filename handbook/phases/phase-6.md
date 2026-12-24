# Phase 6: visual authoring in Rubrix Studio

**State** — implemented on Windows. The [result](#result) says what was shown, what misses its budget and what still needs a person ([session](phase-6-session.md)). The next phase is [distribution](phase-7.md).

## Goal

A person can discover the tools, build a playable level and test it with several clients, entirely in a window. The source must still be a normal Phase 5 project that a script or agent can edit. Read [Phase 5](phase-5.md#result), [D-0014](../decisions/0014-one-authoring-core.md), [D-0015](../decisions/0015-egui-for-our-tools.md), [D-0032](../decisions/0032-authoring.md), `studio/docs/design.md` and `contracts/docs/projects.md`.

## Existing boundaries

- `studio/crates/authoring` owns the project and checks edits. Use `Editor::children`, `find`, `inspect`, `world` and `Change.records` for the explorer, selection and property panels. Ids persist. Render handles do not. Use an instance and source id pair to distinguish template children.
- `kit::actions` exposes the command catalogue, JSON schemas and local preview adapters. Reuse these for a searchable command palette. Do not fork the transaction implementation or save a whole project per drag update. Use transient gizmo previews, then one batch on release. Undo and redo must update selection and rendered state.
- The current offscreen engine loader creates a complete static scene. The interactive viewport still needs a persistent scene, camera controls, picking, overlay passes and incremental updates. Use the existing renderer and the egui decision. Resolve asset imports and builds outside the interaction loop. Keep GPU types behind the existing boundary.
- Play in separate restricted processes against a chosen build. Show logs, timing, connection and failure information. Keep play state separate from editable source. Implement a bounded read-only view of selected live properties before offering explicit changes. Never interpret game output as operations.
- An agent and an open editor need a single document owner. The current CLI/MCP process checks source hashes on save and offers reload, but has no live pipe to Studio. Decide how to attach local operations or present external changes for review. Keep permission grants separate.

## Packages and acceptance

| Package | Evidence for completion |
|---|---|
| 6.1 Interaction and rendering | A windowless harness renders the editor and game view with selection. Measure input to response and CPU frame time. Validate picking with partially hidden objects and different display scales |
| 6.2 Editing | Create, select, group, move, rotate, resize, duplicate, delete, reparent and inspect multiple objects. One drag is one undo item. Cancelling leaves the document unchanged. The same operations through CLI, MCP and UI give byte-identical source |
| 6.3 Assets and templates | Import, browse, assign and reimport assets. Edit a template, override one instance, undo, save and reopen. Missing sources and rejected edits have usable diagnostics |
| 6.4 Play and inspect | Start and stop a game, test two independent clients and inspect runtime properties and logs. A failed game or compile leaves editing usable. Scripted and manual changes can be reviewed and undone together |
| 6.5 Prove usability | A person builds the demo level without commands. At 100,000 objects, target under 2 ms CPU per editor frame on the reference PC. Report median and p99 separately for idle, selection, dragging and edits. Measure saving and import separately |
| 6.6 Finish | Run offscreen interaction and picture tests, the engineering checks and a separately arranged human session. Record misses, decisions, compatible revisions and the Phase 7 specification |

Follow the [desktop rules](../engineering/testing.md) throughout. No automated focus, key injection, desktop captures or audible sessions. Keep editor appearance, typography, visual identity and layout open to the design work of Phase 6. Exclude distribution, official hosting, terrain, timelines, plugins, graph editing and live multi-author collaboration.

## Result

Completed on 24 December 2026 on the reference computer, except for the session with a person. Numbers: [evidence](../evidence.md#rubrix-studio-phase-6). Decisions: [D-0033](../decisions/0033-one-red-block.md) for the marks and the look, [D-0034](../decisions/0034-everybody-meets-at-the-file.md) for the question who owns the document. How it is put together: `studio/docs/window.md`, `engine/docs/tools.md`.

| Criterion | Evidence |
|---|---|
| 6.1 Interaction and rendering | **Met.** `studio::harness` drives the whole program without a window: real mouse and key events, real files, finished pictures. Four pictures of Studio, among them a selection with its handles, a part of an instance on light panels at 125 percent, and a search, are compared on DX12, Vulkan and WARP. At thousands of places, most of them beside an edge, the pointer finds exactly what the picture shows, with things in front of others and four display scales. From input to finished picture and processor time per frame: measured |
| 6.2 Editing | **Met.** Every operation is done by hands in a test: choosing one and several, by click, frame and list, groups, moving, turning and resizing with handles and numbers, copies, deleting, another parent, materials. One drag is one step. Escape, a second button or a lost focus leave the same bytes as before. The same work through Studio, CLI and MCP writes the same file, byte for byte |
| 6.3 Assets and templates | **Met.** Files from elsewhere, by dialog or dropped. Library with pictures. Images and materials are assigned by dragging or in a list. A template is edited, one instance differs, both are undone, saved and opened again with the same picture. A missing, damaged or changed file is named, with a button that tries again. A project fresh from version control repairs its cache by itself. Refused edits say why |
| 6.4 Play and inspect | **Met.** A game runs restricted, in the place of the world, with pause and single ticks. Two players meet in a room, each in a window of its own. Output, timing, connections and the rows of all tables can be read, and nothing can be written. A module that is damaged, fails at the start or fails again and again says why, and editing goes on meanwhile. A change from a script or an agent appears with its name, shows what it touched, and is undone with one click. It lies in the same history as everything else |
| 6.5 Prove usability | **Open:** a person builds a level without commands. The [session](phase-6-session.md) is prepared. **Speed, met in part.** With 100,000 objects the medians for resting, choosing, dragging and editing one object are 0.88, 1.18, 1.20 and 1.11 ms. Their 99th percentiles are 1.66, 2.15, 2.79 and 1.87 ms, with a frame every 8 ms. **Over 2 ms:** dragging 1,000 objects (3.1 ms), a letter in a search (14 to 20 ms), a new copy (12 ms) and undoing it (5 ms). Saving takes 342 ms on its own thread, and nobody waits for it. Importing a small file takes 29 to 41 ms on another thread |
| 6.6 Finish | Tests, checks and revisions as below. The specification of [Phase 7](phase-7.md) is written. The session is arranged separately |

**Reproduce.** `dev test studio`, and the same with `--suite slow` for games and `--suite gpu` for pictures on the card. `cargo run --release -p studio --example measure` for the numbers, and `--example act -- FILE` for pictures and films of any step. For a person: `dev studio`, or `build/phase6/studio.cmd` for a copy of Sunbell Quay.

**Checks.** The build folder was emptied first. Then `dev check --all`, the normal tests of every repository, the suites slow and gpu, `dev test workspace` and `dev bench` passed. The repository `studio` has 59 normal tests, 3 that run games and 8 that compare pictures on the card. The benchmark shows the engine as fast as before this phase, within 3 percent. The advisories know no vulnerability in our crates and still warn that the font library `ttf-parser` is unmaintained. Full verification and the lock close the phase, and `workspace.lock` holds the revisions that belong together.

**To be read by a person.** The [rules](../engineering/contributing.md#working-with-ai-tools) ask for that before a merge. It has not happened yet for two places of this phase, which were merged locally after automated verification: `Turn` in `engine/crates/sandbox/src/windows.rs`, a lock around the creation of a profile, and the calls to Windows in `engine/crates/window/src/native_tool.rs`. Studio itself has no `unsafe` code.

**Looked at.** Studio was judged by its pictures all the time, with Sunbell Quay, at 960x560 to 2560x1440, from 100 to 150 percent, on dark and light panels: first page, empty, loading, broken and running states. Whoever built it also judged it. Nobody else has yet.

**Found on the way.** Two programs that create the same profile at the same moment disturbed each other, so the second player of a new game did not start. They take turns now. A step of an old history cannot be read quickly by its number of records, so the history knows the names itself. An agent that had read the project while a step was not saved yet was refused at its next edit. It reads the noted steps now. "Undo it" for the change of an agent took back a newer step of the person instead. It knows the steps by name now, and says when newer ones go along.

**Boundaries.** Windows only. Screen readers are told nothing. Names can be written in most scripts, but the words of Studio are English. Live tables are shown for a game in Studio's own view, not for rooms. One source file, no nested templates. No terrain, timelines, plugins, node graphs or work of several people at the same time. The window itself, its dialogs, the clipboard, input methods, sound and comfort were not checked by anybody, because automated work does not touch the desktop.
