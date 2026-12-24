# Rubrix roadmap

Order follows risk: what could sink the project comes first. There are no dates, because no pace has been measured yet. A phase ends when its criteria are met, not when time is up.

**Phases 1 to 8 together are the technical prototype.** It answers one question: does the complete path work, from sandboxed Rust game to a player joining an independent server on a cheap computer? The platform is built only after that.

```
 1 runtime --+--> 3 first playable --> 4 multiplayer --+--> 7 distribution --> 8 demo and decision
 2 renderer -+                                         |
      +--------> 5 headless authoring --> 6 Studio ----+
```

Distribution is implemented on [Phase 7 review branches](phases/phase-7.md#result). Phase 8 has a local review candidate. Publication and external acceptance remain open.

**Every phase ends the same way:** its criteria are shown by commands, `dev verify` passes, measurements are in [evidence](evidence.md), decisions are updated, revisions are recorded with `dev lock write`, and the next phase has a specification like [Phase 1](phases/phase-1.md).

---

## Phase 1: sandboxed game runtime

A small Rust game runs as a restricted module without graphics and survives everything a hostile game tries. Repositories: `contracts`, `sdk`, `engine`. **Complete specification and results: [phases/phase-1.md](phases/phase-1.md).**

## Phase 2: renderer

Draws 100,000 objects within budget, offscreen, on every backend, also those of a sandboxed game. Repository: `engine`, with small changes in `contracts` and `sdk`. **Complete specification and results: [phases/phase-2.md](phases/phase-2.md).**

## Phase 3: first playable

One person plays a small sandboxed game in a window: physics, a character, input, sound, effects. Repositories: `contracts`, `sdk`, `engine`. **Complete specification and results: [phases/phase-3.md](phases/phase-3.md).**

## Phase 4: multiplayer

**[Specification and results](phases/phase-4.md)** and [how to play together](phases/phase-4-session.md). Windows loopback was measured. A second computer and Linux remain open.

| | |
|---|---|
| Objective | Sixteen players in one physics game, with a bad connection |
| Repositories | `engine`, `contracts`, `sdk` |
| Depends on | Phase 3 |
| Delivers | Dedicated server, QUIC connection, table replication by distance, prediction and correction of the own character, reliable requests and events, reconnect, network simulator, `dev serve` with simulated players, animated block character |
| Decides | Network protocol version 0, sharing one endpoint between rooms, the same authority for a player host and an independent server. Linux sandbox deferred |
| Checks | Scenarios with 2 to 64 simulated players, delay, jitter and loss. The same server on Linux |
| Done when | 16 players at 100 ms delay and 2 percent loss need at most 128 kbit/s each and play smoothly. The server stays under 40 MB per room. A correction costs under 4 ms |
| Not included | Matchmaking, voice, lag compensation, rollback of whole games |
| Go on when | Prediction works with physics outside the module. If not, predict less |

## Phase 5: headless authoring

**[Specification and results](phases/phase-5.md)**. The local Studio repository contains the shared Rust editor, CLI and MCP server.
| | |
|---|---|
| Objective | Build a level completely from commands, without a window |
| Repositories | `studio`, `contracts`, `engine`, `sdk` |
| Depends on | Phase 2 for pictures |
| Delivers | Scene and prefab files as text, about 25 operations with check, log and undo, import of glTF and textures, build into cooked scenes, command line, AI access through MCP, pictures and frame timings |
| Decides | D-0014, project and scene format version 0 |
| Checks | 1,000 random operations undo exactly. Files are identical however an edit was made. An AI tool builds a level and a person reviews the difference |
| Done when | A level of 10,000 objects is created, changed, drawn and undone from a script |
| Not included | Terrain, animation editing, node graphs, collaboration |
| Go on when | The operations have proven sufficient for a real level |

This is the first part that is useful alone, and the first candidate for a public release.

## Phase 6: small Studio

**[Specification and results](phases/phase-6.md)** and [what a person should try](phases/phase-6-session.md).

| | |
|---|---|
| Objective | A person edits and plays without typing commands |
| Repository | `studio` |
| Depends on | Phase 5 |
| Delivers | 3D view, tree, inspector, asset browser, move, rotate and scale, command palette, undo history, play with several clients |
| Checks | Screens drawn and compared without a window. Studio and command line produce identical files |
| Done when | A level for the demo is made in Studio. 100,000 objects stay under 2 ms of CPU time per frame |
| Not included | Terrain sculpting, timelines, plugins, script editor |

## Phase 7: distribution and independent hosting

**[Specification](phases/phase-7.md)**

| | |
|---|---|
| Objective | A stranger joins an independent server through a link |
| Repositories | `launcher` (new), `engine`, `contracts`, `studio` |
| Depends on | Phases 4 and 5 |
| Delivers | Package format version 0 with hashes and signature, launcher, LAN discovery, missing content transfer, cache, join link, one-program server, playing offline from a file, native export |
| Decides | Package format, signing, home of the launcher |
| Checks | Damaged, manipulated and huge packages. Everything again with the network switched off |
| Done when | Click to control takes 1.0 s cached and 2.5 s for a first visit with 8 MB at 50 Mbit/s. No step needs an account |
| Not included | Accounts, catalogue, website beyond one static page, payments |

## Phase 8: demo and decision

**[Specification](phases/phase-8.md)**

| | |
|---|---|
| Objective | Prove the complete path, then decide whether and how to go on |
| Repositories | `games` (new), all others for fixes |
| Depends on | Phases 1 to 7 |
| Delivers | Sixteen players in a physics arena with 100,000 static objects on a rented independent server, joined by link, while an AI tool rebuilds part of the level. Polish the default character. Three outside developers each build a small game |
| Decides | Version 1 of the contracts, minimum hardware, whether wgpu, Rapier and Rust alone stay, whether to continue |
| Done when | All criteria under [targets](targets.md#technical-prototype-must-be-reached) are met or openly missed, and the decision is written down |

---

## After the prototype

Order is planned, content is flexible. Each step needs its own specification. Phase 9 includes the comprehensive multiplayer review and independent engineering audits. Phase 16 is for deep optimisation. Phase 11 is reserved for full skeletal animation, blending, inverse kinematics, ragdolls, accessories and character customisation.

1. **Public developer preview.** Complete Phase 8 [release gates](engineering/going-public.md). Native redistribution remains on hold. Then [Phase 9 reviews](phases/phase-9.md).
2. **Studio alpha and dedicated servers** for outside creators.
3. **Self-hosted hub:** catalogue, accounts, downloads, website.
4. **Small, curated official catalogue.** Open uploads come only after moderation and legal work.
5. **Community:** forums, documentation site, more platforms, creator income.

If the platform never succeeds, four parts still have users: the scene tool, the sandbox host, the renderer and the hub.

## If something fails

| If | Then |
|---|---|
| Focus, full screen or a driver fails in the sandbox | Move the renderer into its own process |
| The sandboxed tick is slower than 1.5 times native | Offer engine functions for whole tables, starting with movement |
| wgpu costs over 2 ms on a cheap PC, or lacks something essential | Fix it in wgpu. Our own backend is the last resort |
| Integrated graphics stay under 20 frames per second | A simpler lighting path, or drop that hardware openly |
| A prediction correction costs over 4 ms | Predict only the character and nearby bodies |
| Outside developers fail with Rust | Add Luau before building the platform |
