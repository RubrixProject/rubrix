# Status

**Active phase:** [Phase 8](phases/phase-8.md) has an integrated Windows developer preview. The [human code review](phases/phase-8-review.md) and source and Windows redistribution clearance are complete. External acceptance is still open.

| Phase | State |
|---|---|
| Research | Finished on 22 December 2026 |
| Foundation: repositories, handbook, `dev` tool | Finished on 22 December 2026 |
| [Phase 1](phases/phase-1.md): sandboxed game runtime | Finished on 22 December 2026, all criteria met |
| [Phase 2](phases/phase-2.md): renderer | Finished on 23 December 2026, all criteria met |
| [Phase 3](phases/phase-3.md): first playable | Built on 23 December 2026. Criterion 1 is open until the session. Three others are missed in part, most of all the speed of particles |
| [Phase 4](phases/phase-4.md): multiplayer | Built and tested on Windows loopback. See the [results](phases/phase-4.md#result) for limitations |
| [Phase 5](phases/phase-5.md): headless authoring | Implemented and measured. CLI, MCP and library agree. Human review confirmed |
| [Phase 6](phases/phase-6.md): visual authoring | Built and measured on 24 December 2026. A person has not built a level with it yet (criterion 6.5). Copying and searching among 100,000 objects miss the budget of a frame |
| [Phase 7](phases/phase-7.md): distribution and independent hosting | Windows implementation reviewed and integrated. [Results and limitations](phases/phase-7.md#result) |
| [Phase 8](phases/phase-8.md): demo and decision | Tideball, contributor workflow and portable builds integrated. [Remaining gates](engineering/going-public.md) |

## Start here

1. Start with the [review packet](phases/phase-8-review.md), [release checklist](engineering/going-public.md) and [development guide](engineering/develop.md). The [two-PC session](phases/phase-7-session.md) explains how to try it.
2. Run `dev doctor`, `dev status` and `dev lock check`. The lock records the six compatible product repositories. Build the player with `dev bundle` and creator tools with `dev kit`. The creator guide is `studio/README.md`, and `dev studio` opens the editor for a person.
3. Three earlier sessions with a person are open: [window and input](phases/phase-3-session.md), [multiplayer](phases/phase-4-session.md) and [Rubrix Studio](phases/phase-6-session.md).

## What exists

Rubrix Engine runs portable Rust games in restricted processes on Windows, alone or with a headless authority. Rubrix Studio is an editor with a window: world, explorer, library, properties, history and games in the same view. It shares one Rust core with the command line and agents, and all of them can work on a project at the same time. Sunbell Quay demonstrates the complete local workflow. Studio exports signed .rbix games. Rubrix Launcher installs them offline and joins independent hosts. See `launcher/README.md`.

## Keeping this page useful

It answers only two questions: which phase is active, and where to start. Progress inside a phase belongs into the `STATUS.md` of the repositories. Change this page when a phase starts, ends, or changes its goal.
