# Repositories

Why the split is as it is: D-0020. The list that tools use: `workspace/workspace.toml`. Print it with `dev repos`.

The GitHub repository **rubrix** is this workspace. The local folder name stays workspace. The organization profile and shared policies live in .github. See the [build guide](engineering/develop.md) and [D-0037](decisions/0037-public-workspace.md).

| Consumer | Required source repositories | Separate integration |
|---|---|---|
| contracts | none | Schemas and fixture checks |
| sdk | contracts | No runtime dependency |
| engine | contracts, sdk | SDK samples and native workloads, independent server |
| studio | contracts, engine, sdk | SDK explorer and engine preview helpers beside kit |
| launcher | contracts, engine | Separately installed signed-game runtime, no SDK sources |
| games | sdk, contracts through sdk | kit for authoring, Launcher for end-to-end testing |
| rubrix | all six for integrated verification | No game code |
| .github | none | Shared profile, security policy and community defaults |

## Today

| Repository | Owns | Does not own |
|---|---|---|
| `workspace` | Handbook, repository map, approved dependency versions, recorded revisions, `dev` tool, shared settings, the marks of our products | Product code |
| `contracts` | Specifications, shared types and test data for everything two repositories must agree on | Behaviour. If it does something, it belongs elsewhere |
| `sdk` | Tables, game loop, macros, API for game authors, small sample games | Anything that needs the engine |
| `engine` | Runtime, process sandbox, simulation, physics, renderer, audio, in-game UI, networking, player program, dedicated server, native export | Login, downloads, authoring |
| `studio` | Authoring core without a window, asset pipeline, creator CLI and MCP, and the editor Rubrix Studio | Running a game or hosting its network connection |
| `launcher` | Player application, installed versions, verification, downloads, discovery and the independent server command | Game simulation, editable projects, community services |
| `games` | Tideball, editable scene recipe and comparison workloads | Engine or editor internals |

## Later

Described in `workspace.toml`, created with `dev repo new <name>` when their work starts.

| Repository | Owns | Starts |
|---|---|---|
| `hub` | Website, catalogue, accounts, downloads, public API. [Design](planned/hub.md) | After Phase 8 |
| `docs` | Documentation site for creators and hosts | First public release |
| `blender-addon` | Export from Blender. Separate because of its licence | After Phase 5 |

## Where does it go?

- Two repositories must agree on it → `contracts`.
- A game author calls it → `sdk`.
- It runs while a game runs → `engine`.
- It changes a project → `studio`.
- It handles a login or a download on the player's PC → `launcher`.
- It is served to a browser → `hub`.
- It is about how we work → `workspace`.

## Rules

- One repository owns each concept. Others use it through `contracts` or a public crate, never by copying.
- Dependencies between repositories follow D-0021: path and version, in the root `Cargo.toml`.
- Crate names are unique across all repositories, because they share one build folder.
- Shared files (`.gitignore`, `rust-toolchain.toml`, `CLAUDE.md`, `LICENSING.md`, `clippy.toml`) are written by `dev bootstrap` from `workspace/templates/`. Edit them there.
- Design notes for a planned part live in `handbook/planned/` and move into its repository when that is created.
