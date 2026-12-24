<picture>
  <source media="(prefers-color-scheme: dark)" srcset="brand/svg/project-name-dark.svg">
  <img src="brand/svg/project-name.svg" alt="Rubrix Project" height="76">
</picture>

# Build a world. Share a file. Host the game yourself.

Rubrix is an independent, open-source alternative to Roblox in development. Create a scene visually, program it in Rust, and give someone a portable WebAssembly game. They can play offline or join a room you run. No Rubrix account or central server is needed.

**[Downloads](https://github.com/RubrixProject/rubrix/releases)** · [Play and create](preview/START-HERE.md) · [Build from source](handbook/engineering/develop.md) · [Roadmap](handbook/roadmap.md) · [Contribute](handbook/engineering/contributing.md)

[![Verify](https://github.com/RubrixProject/rubrix/actions/workflows/verify.yml/badge.svg)](https://github.com/RubrixProject/rubrix/actions/workflows/verify.yml)

> Windows x64 developer preview. The executables are unsigned. Check SHA256SUMS before extracting. Choose **Player** for your first match or **Complete** to play and edit the arena.

![Two opposing Tideball strikers at midfield in a live loopback match](handbook/media/tideball.png)

## First match

In **Tideball**, three balls share one pitch. Bank a shot off the boards or lob it over a defender. The gold ball is worth two. The first side to seven wins, or the team ahead after 90 seconds. Try to reach seven on your own, then invite a friend to defend.

1. Extract **Player** or **Complete**. Open Rubrix Launcher and select **Add game**. Select the included Tideball-1.rbix and verify the signing fingerprint.
2. Choose **Install**, then **Play**. Click to capture. Move with WASD, dash with Shift, jump with Space and kick with E. Right click to lob.
3. For multiplayer choose **Host** and share the invitation privately. Guests need only Launcher. The host supplies missing game data.

**Studio** includes an editable copy. Move a stripe in Explorer, press F5 to test, then export a new release under your own slug. **Server** runs rooms without the graphical launcher. [Installation, updates and removal](preview/START-HERE.md) · [Source and game controls](https://github.com/RubrixProject/games)

| Rubrix Studio | Rubrix Launcher |
|---|---|
| ![Editor after undoing an MCP change](handbook/media/studio.png) | ![An installed copy of Tideball](handbook/media/launcher.png) |

## What changes as a game grows

An editor gesture, a command-line edit and an AI tool use the same checked operations. Studio can inspect and undo an external edit. Gameplay lives in typed Rust tables. The server decides the score and clients predict local movement. Game code runs as WebAssembly inside a restricted Windows process.

A creator can send a signed game file directly instead of requiring a catalogue listing. The program that runs it arrives separately. Someone hosting your game cannot install a different native runtime on your machine through a game package. Games and hosts can remain independent of any future discovery service.

```mermaid
flowchart LR
  A[Studio · CLI · MCP] --> B[Cooked level]
  C[Rust + rubrix-sdk] --> D[Wasm module]
  B --> E[Signed .rbix]
  D --> E
  E --> F[Launcher]
  E --> G[Independent host]
  F --> H[Restricted player]
  H <-->|QUIC| G
```

## Where to work

| Repository | Start here for |
|---|---|
| **rubrix** · this repository | [Integrated development](handbook/engineering/develop.md), [handbook](handbook/README.md), compatible versions and releases |
| [engine](https://github.com/RubrixProject/engine) | Rendering, runtime, physics, isolation, multiplayer and servers |
| [studio](https://github.com/RubrixProject/studio) | Visual editor, asset pipeline, kit CLI and MCP |
| [launcher](https://github.com/RubrixProject/launcher) | Installation, offline libraries, delivery and hosting |
| [sdk](https://github.com/RubrixProject/sdk) | Game APIs, macros and small Rust samples |
| [contracts](https://github.com/RubrixProject/contracts) | Versioned interfaces, formats and fixtures |
| [games](https://github.com/RubrixProject/games) | Editable Tideball source, tests and comparison workload |
| [.github](https://github.com/RubrixProject/.github) | Community files, conduct and reporting |

For a single component, clone it into a fresh parent and run `python prepare.py --check`. The [development guide](handbook/engineering/develop.md) lists prerequisites, revision overrides and the integrated workflow. To work across components, clone this repository as **workspace**.

    git clone https://github.com/RubrixProject/rubrix.git workspace
    python workspace/prepare.py --check

## What we measured

On one Windows 11 PC with an i5-12400F, RX 7600 and 16 GB, a separate 1080p DX12 test drew 59,508 objects from 100,000 static blocks and 16 moving markers. The median of five uncapped offscreen runs was **1.98 ms per frame**. In the actual arena, 16 simulated clients received state in six local runs. With 100 ms simulated round trip and 2% loss the highest average per-client wire rate was **91.28 kbit/s**. Prediction replay sometimes took more than 12 ms, above the 4 ms target.

[Workloads, raw measurements and Luau comparison script](https://github.com/RubrixProject/games/tree/main/compare) · [Earlier measurements](handbook/evidence.md) · [Acceptance report](handbook/phases/phase-8.md)

There are no measured Roblox results. The engine is an early prototype. Its tools, asset support and accessibility are limited. Formats are preliminary, Windows is the only implemented process sandbox, and physical LAN, independent hosting with human players and low-end GPUs still need verification. The next planned step is [independent engineering review](handbook/phases/phase-9.md).

## Join the project

Read the [contribution guide](handbook/engineering/contributing.md), [community expectations](https://github.com/RubrixProject/.github/blob/main/CODE_OF_CONDUCT.md) and [security reporting instructions](https://github.com/RubrixProject/.github/blob/main/SECURITY.md). Keep suspected vulnerabilities private.

Engine, Studio and Launcher use AGPL-3.0-only. SDK, contracts and workspace tools use MIT OR Apache-2.0. Original game code uses 0BSD and original example art uses CC0. Documentation uses CC BY 4.0. Product marks are reserved. Native game redistribution is on hold. [Terms](LICENSING.md) · [Licensing decision](handbook/decisions/0036-preview-licensing.md)

Rubrix Project is independent of Roblox Corporation.
