# Rubrix Project handbook

Rubrix Engine runs games built with rubrix-sdk. Rubrix Studio is the editor. Rubrix Launcher installs and hosts games. Rubrix Hub is planned for discovery and community. See [D-0030](decisions/0030-rubrix.md).

Knowledge about the project as a whole. How a single part works is described in its own repository, next to the code.

**Start with [status](status.md).** Then read only the row that fits your work.

| Your work | Read |
|---|---|
| Game interface, tables, game loop | `contracts/docs/game-interface.md`, `sdk/docs/design.md`, `engine/docs/runtime.md` |
| Running games safely: sandbox, processes, recovery | `engine/docs/runtime.md`, `engine/docs/player-process.md`, [security](engineering/security.md) |
| Rendering | `engine/docs/renderer.md`, [performance](engineering/performance.md) |
| Physics | `engine/docs/physics.md` |
| Multiplayer, dedicated servers | `engine/docs/networking.md`, `contracts/docs/later-contracts.md` |
| Authoring core, creator command line, assets, AI access | `studio/README.md`, `studio/docs/design.md` |
| The window of Rubrix Studio | `studio/docs/window.md`, `engine/docs/tools.md`, [the marks](../brand/README.md) |
| Packages, launcher, downloads, installing | [Phase 7](phases/phase-7.md), `launcher/docs/design.md`, `contracts/docs/packages.md`, `engine/docs/player-process.md` |
| Website, catalogue, accounts | [hub design](planned/hub.md) |
| An interface between repositories | `contracts/docs/changing-a-contract.md` |
| The `dev` tool, build settings, disk space | [tooling](engineering/tooling.md), [build and storage](engineering/build-and-storage.md) |
| Developing a component or releasing a preview | [Source setup](engineering/develop.md), [release procedure](../preview/README.md), [review packet](phases/phase-8-review.md) |
| Planning the next phase | [roadmap](roadmap.md), [targets](targets.md), [open questions](open-questions.md) |

## Everything else, when you need it

| Page | Answers |
|---|---|
| [Vision](vision.md) | What are we building, and for whom? |
| [Architecture](architecture.md) | How do the parts fit together? |
| [Repositories](repositories.md) | What belongs where, and who may use whom? |
| [Decisions](decisions/README.md) | What was decided, and why? |
| [Not chosen](not-chosen.md) | Was this idea rejected or postponed? |
| [Evidence](evidence.md) | What was measured? |
| [Targets](targets.md) | How good must it get? |
| [Open questions](open-questions.md) | What do we not know? |
| [References](references.md) | Which outside sources matter? |

**Engineering rules:** [Rust code](engineering/rust.md) · [testing](engineering/testing.md) · [performance](engineering/performance.md) · [security](engineering/security.md) · [contributing](engineering/contributing.md) · [parallel work](engineering/parallel-work.md) · [going public](engineering/going-public.md)

## How certain is a statement?

| Word | Meaning | Lives in |
|---|---|---|
| Accepted, provisional, proposed | State of a decision | [decisions](decisions/README.md) |
| Measured | We ran it, on one computer | [evidence](evidence.md) |
| Target | A goal, not reached yet | [targets](targets.md) |
| Documented, third party | Somebody else says so | with a link |
| Estimate | Calculated or judged | marked where it stands |
| Untested | An idea | [open questions](open-questions.md) |
| Postponed, rejected, superseded | Do not build it now | [not chosen](not-chosen.md) |

**One place for each fact.** Link instead of copying. If two pages disagree, decisions win over design pages, and this handbook wins over the research report in the private archive.
