# Targets

What the product should reach. "Now" is a measurement ([evidence](evidence.md)), from the real engine where it names a phase and from a prototype otherwise, "target" is a goal, not a promise. Targets marked *estimate* have no measurement behind them yet.

The reference computer is the development PC: i5-12400F, RX 7600, 16 GB, Windows 11.

## Technical prototype: must be reached

These are the acceptance criteria for the end of [Phase 8](roadmap.md#phase-8-demo-and-decision). Earlier phases check their own part.

| Area | Must reach | Now | Checked from |
|---|---|---|---|
| Safety | Endless loops, memory floods, garbage output and crashes never stop launcher or server. Files, network, programs and clipboard stay closed | shown on Windows (Phase 1) | Phase 1 |
| Game speed | Sandboxed tick at most 1.3 times native | 1.17 (Phase 2) | Phase 1 |
| Edit loop | Code change to running game in 3 s, state kept | 1.3 s (Phase 1) | Phase 1 |
| Frame, reference PC | 100,000 static and 5,000 moving objects: CPU 2 ms median and 4 ms 99th percentile, GPU 5 ms | 1.7 ms, 3.3 to 3.6 ms, 2.6 ms (Phase 2) | Phase 2 |
| Frame, cheap PC | 10,000 objects at 900p with 30 frames per second | **not tested.** `dev graphics-check` builds the program for it | when hardware is available |
| Memory, player | 250 MB private and 250 MB on the card | **254 to 260 MB** and 156 MB, with a window, sound and 1,000 bodies (Phase 3) | Phase 3 |
| Memory, server | 40 MB with 16 players and a real map | 24.0 to 24.4 MB resident per restricted room with 16 players and 100,000 solid objects (Phase 4) | Phase 4 |
| Network | 16 players, 100 ms delay, 2 percent loss: playable at 128 kbit/s each | 115 kbit/s mean, 117.13 maximum in simulated conditions (Phase 4) | Phase 4 |
| Authoring | Studio and command line produce identical files. 1,000 random operations undo exactly | Studio, library, CLI and MCP produce identical files (Phase 6). 1,000 operations undo and redo exactly (Phase 5) | Phase 5 |
| Start | Click to control: 1.0 s cached, 2.5 s for a first visit with 8 MB at 50 Mbit/s | [Local simulation](evidence.md#distribution-phase-7), 2.17 s first visit and 0.47 s cached through the first client tick with replicated state | Phase 7 |
| Independence | Creating, testing and playing work without account and network | Signed export, offline install and play, loopback distribution and hosting tested on Windows | Phase 7 |

## Budgets for parts

| Part | Target | Now |
|---|---|---|
| Engine without graphics, small game loaded | 20 MB resident | 14 MB with `playground` and its bodies, 8 MB with `counter` (Phase 3) |
| Tick, 5,000 / 20,000 units | 5 ms on the reference PC, 10 ms on a cheap one | 0.62 / 2.7 ms (Phase 2) |
| Memory per active unit | 500 bytes | about 300 |
| Card memory per static object | 100 bytes | 53 (Phase 2) |
| CPU per frame, complete game | 4 ms median, 8 ms 99th percentile | 1.4 ms, 2.9 ms (Phase 3, with 1,000 bodies) |
| GPU per frame, 1080p | 8 ms | 2.4 to 4.8 ms (Phase 2) |
| Physics share of a tick | under one third | 1.5 of 16.7 ms with 100 characters and 359 awake boxes (Phase 3) |
| Prediction correction | under 4 ms | 1.30 ms maximum on the solo course. Up to 5.22 ms in the 16-player runs |
| Process start to first frame | 0.5 s | 0.40 to 0.44 s with a game and 100,000 objects (Phase 3) |
| Empty game, player | 100 MB resident, 200 MB private, 150 MB card (estimate) | 191 MB private, 121 MB card (Phase 2, without a window) |
| Launcher, hidden | 30 MB, no graphics device held (estimate) | Graphics owner released. 46.5 MB private immediately afterwards. Physical minimisation untested |
| Studio, medium project | 500 MB (estimate) | 217 MB private with Sunbell Quay, 392 MB with 100,000 objects (Phase 6) |
| Studio, CPU per frame with 100,000 objects | 2 ms | 0.9 to 1.2 ms for everyday work, 1.6 to 2.8 ms 99th percentile. Dragging 1,000 objects 3.1 ms, a copy 12 ms, a letter in a search 14 to 20 ms (Phase 6) |

**Original estimate.** At 50 Mbit/s, starting an 8 MB game would take 2.0 s on the reference PC and 3 s on a cheap one. Cached estimates were 0.5 to 0.8 s and 1.5 s respectively.

**Resident and card memory for finished games (estimate):** simple 250 and 300 MB, medium 500 and 800 MB, large 1.3 and 2 GB.

## Changing a target

Raise or lower a target in its own commit with the reason. A regression is not a reason. How to measure is described in [performance](engineering/performance.md).

## What we do not claim

- No "faster than Roblox" or similar. It was never measured.
- No numbers for integrated graphics, Linux, macOS or real networks until they exist.
