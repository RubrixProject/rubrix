# The `dev` tool

One program for all repositories: `workspace/tool/`. Python 3.11 or newer without packages (D-0023). `dev --help` lists the commands, `dev <command> --help` explains one.

## Using it

    .\dev check engine            PowerShell, main folder
    ./dev check engine            Bash
    ../dev check                  inside a repository: that repository
    dev check --all               not only what changed
    dev check --plan              show what would run
    dev status --json             for programs and agents

| Exit code | Meaning |
|---|---|
| 0 | Good |
| 1 | A problem was found |
| 2 | Wrong usage |
| 3 | A tool or repository is missing |
| 4 | Nothing to do, so nothing was proven |
| 5 | Planned, not available yet |

A failure names the subject, the cause and the next command, and prints the useful part of the log. Complete logs are in `build/logs/`. With `--json` the same facts are in `problems`, `steps` and command-specific fields.

**Nothing pretends to work.** `dev test` without tests ends with code 4. Planned commands end with code 5.

## Creating a project

    dev kit                                  build kit, explorer.wasm and engine preview programs
    dev kit build/island init Island         create a local project
    dev kit --json build/island summary      return the result inside the dev JSON report

Use `build/cargo/release/kit.exe` directly for scripts and MCP (on other systems omit `.exe`). Only the Rust command owns operations. The Python wrapper keeps build output out of the MCP stream by requiring direct invocation for that mode. See `studio/README.md` and [Phase 5](../phases/phase-5.md). Only people run `play`.

## Distributing a game

    dev kit PROJECT export 1 1 "Creator"
    dev bundle
    dev native PROJECT --scene 1

The first command signs a playable scene. The second builds the trusted Windows player and server in `build/Rubrix`. See `launcher/README.md` for direct links, manual runtime installation, file associations and dedicated hosting. Never ship a developer cache or creator key.

The third builds a separate Windows program in `build/native`, with licence texts. For a custom game, explicitly name its trusted Rust source and Game type with `--game-crate PATH --game-type TYPE`. The program runs without a sandbox. Never build native code from a received package. The project selects no build script or native crate. The tool uses the game and asset build from Studio, generates a small Rust entry point under build, and links the engine's native player. Keep only the reported output folder.

## Opening Rubrix Studio

    dev studio                               the first page: new, open, recent
    dev studio build/island                  a project
    dev studio build/island --backend vulkan with the other graphics interface

Only for people: it opens a window. The command builds the editor, `kit` and the programs that run games, copies them into `build/studio/<number>` and starts the copy, so an open Studio never blocks the next build. It ends at once, and Studio goes on. For automated work, `--away 1280x720` opens the window outside of every monitor for some frames, with settings of its own. To see what Studio shows and does without any window, use the examples `act` and `measure` in `studio` (`studio/docs/window.md`).

## Playing a sample game

    dev run arena --argument units=5000        ten seconds in the sandbox, then a summary
    dev run arena --watch                      builds again after every save. The game keeps its state
    dev run arena --release --fast --json      facts for programs

- Without a window. The game runs in the same restricted process as on a player's computer. `--unprotected` switches that off, and is the only way on systems other than Windows.
- The default is a development build: an endless loop ends with its file and line. `--release` has no such checks.
- With `--watch`, a mistake in the source is shown and the old version goes on. From saving to the running game takes about 1.4 s.
- Exit code 1 means that the game failed at least once. Compiled code and copies of the program are in `build/run/`.

## Playing it in a window

    dev play arena                             with keyboard and mouse, or a gamepad
    dev play arena --watch                     builds again after every save
    dev play arena --record input.txt          writes down what the player does
    dev run arena --input input.txt            the same again, without a window. `dev render` can do it too

Only for people: it takes the focus and plays sounds (not with `--silent`). The keys are in `engine/docs/player-process.md`. Everything is optimised, because a slow game says nothing about how it feels. For automated work, `--away 1280x720` opens the window outside of every monitor, where it never takes the focus, hears nothing and is silent. `--rate 60 --taps` then measures how soon a key has an effect in a picture.

What stands around a game is written in the `Cargo.toml` of the sample, and options replace it:

    [package.metadata.game]
    scenery = "town"
    count = 100000

## Hosting a sample

    dev serve playground --play --players 3
    dev serve playground --listen 127.0.0.1:0 --rooms 2
    dev play playground --join "IP:port#fingerprint" --room 2
    dev serve playground --players 16 --ticks 1800 --lag 100 --jitter 20 --loss 2 --seed 73 --count 100000

Copy the invitation printed on startup. For a LAN session bind the host's own LAN IPv4 address and a UDP port. The other computer needs the same build and game. Use the same seed and scenery settings on both. Only `--play` or `dev play` opens a window. End the host with Ctrl+C. See [the multiplayer session](../phases/phase-4-session.md).

## Drawing pictures

    dev render                                 lists the scenes
    dev render cube                            build/pictures/cube-dx12.png, with times
    dev render cube --backend warp             without a graphics card
    dev render town --count 1000000 --release  a larger scene, with times that mean something
    dev render valley --eye 20 1.7 40          from a place you choose, in metres
    dev render cube --release --json           facts for programs
    dev render chair.glb --turn 120            a model file from another side, with what became of it
    dev render arena                           a sample game after some ticks, with hints for its author
    dev render arena --series 8 --frames 240   the same as eight pictures, one after the other
    dev render arena --argument units=5000 --scenery valley --release

Nothing opens on the screen. The times of the processor only mean something with `--release`. The same scene with the same `--count` and `--seed` gives the same picture. A game runs and is drawn in the sandbox, as on a player's computer. Its tables need a position and a look, or there is nothing to see. Its first start takes longer, because the graphics driver compiles everything: `--again` measures the second one.

## Measuring other computers

    dev graphics-check        build/graphics-check/graphics-check.exe, one file to give away

It says how fast a computer draws our scenes, and whether its driver works in the sandbox. What happens there, and how to read the results: `engine/docs/graphics-check.md`. The file needs nothing but Windows, contains no folder name of this computer, and brings the licence texts of all libraries. The command examines all of that and keeps the last good file if something is wrong.

## How it is built

| File in `tool/devtool/` | Topic |
|---|---|
| `cli.py` | Commands, options, list of planned commands |
| `core.py` | Checkout, manifest, running programs, results |
| `cargo.py` | What changed, check, test, build, format, verify |
| `hygiene.py` | Secrets, personal data, stray files, links, Git hooks |
| `deps.py`, `advisories.py` | Dependency rules, known vulnerabilities |
| `lock.py`, `task.py` | Recorded revisions, task checkouts |
| `games.py` | Building sample games, playing and measuring them |
| `pictures.py` | Drawing scenes, models and sample games into files |
| `portable.py` | The program for other computers: links everything into one file and examines it |
| `disk.py` | Space, cleaning. The only code that deletes build output |
| `setup.py` | Bootstrap, doctor, shared files |
| `newrepo.py`, `github.py` | New repositories, GitHub organisation |

Tests: `dev test workspace`. They build small invented workspaces in a temporary folder.

## Adding a command

1. Write a function `name(ws, options, report)` in the module that fits, or in a new one.
2. Add it to `COMMANDS` in `cli.py`, with its options in `parser`. Remove it from `PLANNED`.
3. Report with `report.line`, `report.fail`, `report.warn`, and put facts into `report.data`. Use `core.step` for long programs. Then `--json`, logs, priority and exit codes work by themselves.
4. Add a test that shows it working and one that shows it failing.

Keep it small. If a normal `cargo` or `git` command does the job, do not wrap it.

The reserved `package` and `release` names do not run the distribution process. See the [release procedure](../../preview/README.md).

**A new kind of repository** (for example a website) needs a branch in `cargo.py` where `kind` is compared: how to find its parts, check and test them.

## GitHub

Use [the preview procedure](../../preview/README.md) for the Rubrix Project organization. The historical private migration helper disables Actions and pushes the old histories. It refuses to target the official preview organization. Clone the public rubrix repository under the local folder name workspace. [Independent and integrated development](develop.md) explains how checkouts obtain their exact dependencies.
