# Architecture

How the parts fit together. Details are in the pages linked at the end.

## The platform

```
 CREATOR                    HUB (official or yours)     PLAYER'S PC
 Studio, command line,      website, catalogue,         launcher (trusted)
 AI tools, Blender          accounts, downloads           | starts, relays
      |                        ^          |               v
      v                        |          +-----------> player process
 authoring core                |            download    (restricted)
      |                        |                          ^
      v                        |                          | QUIC, relayed
 build --> game package -------+                          v
                |         publish                       DEDICATED SERVER
                +-------------------------------------> same package,
                     or copy it as a file               run anywhere
```

The first deployment is a LAN. The host can run the same headless authority as a standalone operator and join through a normal client. No platform backend or account is required. Discovery and signed content transfer live in `launcher/crates/delivery`, outside simulation.

Every arrow works without the official hub. A package is a file, a server has an address, and the launcher opens both.

## Inside the engine

```
 WITHOUT graphics (server, tests, tools)     OPTIONAL
 game module <-> simulation core ----------> renderer --> window
                  | physics, queries           |      +-> image, video
                  | tables: network, saves   audio
                  | scene slots              in-game UI
 authoring core --+ cooked scenes            Studio panels
```

The left side builds and runs without a graphics library (D-0013).

## Who trusts whom

| Part | Trusted with | Never gets |
|---|---|---|
| Launcher | Login token, files, network | Game code, the engine |
| Compile process | One module as bytes | Files, network, login token |
| Player process | One game, a window, sound, input | Files, network, other programs, login token |
| Game module | Its own memory, the inbox | Anything else |
| Dedicated server | Saves of its own games | Player accounts |
| Hub | Accounts, packages, catalogue | Permission to run code on a player's PC |

Everything that arrives from a less trusted part is checked where it arrives.

## Who owns which memory

| Memory | Owner | Others may |
|---|---|---|
| Tables and game state | Game module | Engine reads between ticks |
| Inbox | Engine writes before a tick | Game reads during it |
| Commands | Game writes during a tick | Engine checks, then uses them |
| Physics, audio, scene slots | Engine | Game holds checked handles |
| Static world, meshes, textures | Engine and graphics card | Game refers to them by asset id |
| Login token, cache, files | Launcher | Nobody |

## What has an identity

| Thing | Lives in | Identity |
|---|---|---|
| Authoring object | Project file, a tree with parents | Permanent 64-bit id |
| Prefab instance | Project file: a reference plus changed fields | Permanent id |
| Static scenery | Scene slots of the engine, grouped at build time | None at run time |
| Row of a table | Game module | Row id with a generation, reusable |
| Networked row | Same row, table marked `replicated` | Short number for one session |
| Saved row | Same row, table marked `saved` | Permanent key chosen by the game |
| Bullets, sparks | Plain arrays | None |

## Life of a game

| Step | Official | Independent | Offline |
|---|---|---|---|
| Create, test | Command line, Studio or an AI tool | Same | Same |
| Package | One signed set of files | Same | Same |
| Distribute | Upload to the official hub | Own hub, web server, or a file | Copy the file |
| Host | Official servers or your own | Own machine | Built into the player |
| Play | Link, download, compile, join | Same, after a warning about an unknown hub | Open the file |
| Update | New version, saves migrate | Same | Copy the new file |

## Details

- Game execution, ticks, recovery: `engine/docs/runtime.md`
- Processes and sandbox: `engine/docs/player-process.md`
- Rendering, physics, networking: `engine/docs/renderer.md`, `engine/docs/physics.md`, `engine/docs/networking.md`
- What game authors see: `sdk/docs/design.md`
- Interfaces: `contracts/docs/README.md`
- Authoring: `studio/docs/design.md`, and the editor `studio/docs/window.md`
- Distribution: `contracts/docs/packages.md` and `launcher/docs/design.md`
- Planned: [hub](planned/hub.md)
