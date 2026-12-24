# What was measured

Results from 21 to 24 December 2026, sorted by topic. "Phase 1" to "Phase 7" mark numbers of the real programs, which `dev bench`, `dev render` and `dev play` repeat. Everything else comes from prototypes of the research. Budgets are in [targets](targets.md), ideas without proof in [open questions](open-questions.md).

**One computer:** i5-12400F, Radeon RX 7600, 16 GB DDR4-3200, Windows 11, normal desktop session. Repeat runs differ by 5 to 10 percent, so smaller differences mean nothing. Values are medians unless stated otherwise. No integrated graphics, no Linux, no macOS, no real network.

Prototypes were disposable and did less than a product. Take these numbers as proof that something is possible, not as a promise.

**Contents:** [runtime](#the-real-runtime-phase-1) · [renderer](#the-real-renderer-phase-2) · [playable game](#the-first-playable-game-phase-3) · [multiplayer](#multiplayer-phase-4) · [authoring](#headless-authoring-phase-5) · [Rubrix Studio](#rubrix-studio-phase-6) · [distribution](#distribution-phase-7) · [game code](#sandboxed-game-code) · [memory designs](#memory-designs) · [entity storage](#entity-storage) · [compiling](#compiling-and-loading) · [recovery](#checkpoints-and-recovery) · [process sandbox](#process-sandbox) · [server](#server-process) · [rendering prototype](#rendering) · [physics](#physics) · [networking](#networking) · [hub](#hub-storage) · [Studio prototype](#studio-interface) · [building](#building-this-project)

## The real runtime (Phase 1)

The sample `arena` of the SDK, checked tables and commands, no graphics. The newest values are in `engine/measurements/bench.json`. After Phase 2 they are the same within 10 percent, except that restoring a checkpoint takes 1.1 ms.

| Tick | Native Rust | Sandboxed | Sandboxed, development build |
|---|---|---|---|
| 5,000 units | 0.55 ms | 0.63 ms (1.15 times) | 0.68 ms (1.24 times) |
| 20,000 units | 2.62 ms | 3.06 ms (1.17 times) | 3.37 ms (1.28 times) |

- All three give the same bits after 400 ticks. A tick does not allocate.
- In a restricted process the tick takes as long as in the same program: 0.62 against 0.61 ms. With 30 ticks per second instead of one after the other 0.72 ms, because the processor rests in between.

| Around the tick | Result |
|---|---|
| Save / restore a checkpoint of 7.7 MB | 0.26 / 1.3 ms |
| Move the tables of 20,000 units into changed code | 1.7 ms |
| Compile `arena` (89 KB) / load it from the cache (268 KB) | 15.5 / 0.18 ms |
| Start a game in its process, cached / compiling | 67 / 143 ms |
| Replace a running game with 20,000 units by new code | 19 ms |
| Messages between supervisor and game for one tick | 0.04 ms, 99th percentile 1.6 ms (when a checkpoint travels) |
| Memory of the process with `counter` | 7.9 MB resident, 3.7 MB private |
| From saving a source file to the running game | 1.3 s, of that 1.2 s Cargo |

- Making every NaN the same costs 55 percent: 0.98 instead of 0.63 ms.
- A loopback connection from inside an AppContainer is not refused but silently dropped, so it ends with a timeout.

## The real renderer (Phase 2)

1920x1080, offscreen, release build, four samples for each pixel, sun with three shadow maps. Medians of at least three runs, after a slash the 99th percentile. `dev render` repeats all of it.

**A game in the sandbox:** `arena` with 5,000 moving units in the scene `valley` with 100,000 objects, a tick for each frame, a frame every 4 ms. 36 sessions.

| | DX12 | Vulkan |
|---|---|---|
| CPU, whole frame with a tick | 1.70 / 3.3 to 3.6 ms | 1.68 / 3.3 to 3.4 ms |
| Of it: tick, comparing rows, drawing | 0.68, 0.48, 0.35 ms | 0.67, 0.48, 0.37 ms |
| GPU | 2.57 / 2.68 ms | 2.35 / 2.45 ms |
| Private memory of its process, of that on the card | 237 to 241 MB, 144 MB | 219 to 220 MB, 153 MB |
| **The same in the very first session** on a computer | 242 to 246 MB | 219 to 221 MB |
| Together with the program that supervises it | 245 to 252 MB | 224 to 230 MB |
| From starting the process to the first picture | 0.55 s | 0.43 s |
| The very first time, including preparing | 1.31 to 1.34 s | 1.05 to 1.07 s |

- **Memory falls after the start.** On DX12 it is 262 to 266 MB in the first four seconds, 252 to 258 until the seventh, and then what the table says, because the driver gives back uploads late. On Vulkan it is 233 MB in the beginning.
- **Preparing** means that a process of its own draws one small picture and ends, so that the driver compiles our shaders there. Without it, the very first session needed 281 MB on DX12 and 261 on Vulkan, for as long as it ran. Its first picture came after 0.88 and 0.77 s.

**Scenes alone,** DX12, a frame every 8 ms:

| Scene | Objects | Drawn | Seen | Triangles | CPU | GPU | Private | Card | First picture |
|---|---|---|---|---|---|---|---|---|---|
| `town` | 105,000 | 32,225 | 3,999 | 1.0 M | 0.64 / 1.35 ms | 2.41 / 2.68 ms | 228 MB | 130 MB | 0.38 s |
| `town` | 1,000,000 | 195,806 | 4,093 | 4.7 M | 0.71 / 1.45 ms | 3.57 / 4.05 ms | 305 MB | 190 MB | 0.54 s |
| `valley` | 100,000 | 23,972 | 4,997 | 0.8 M | 0.67 / 1.44 ms | 3.74 / 4.20 ms | 241 MB | 139 MB | 0.53 s |
| `valley` | 1,000,000 | 124,307 | 12,431 | 3.5 M | 0.68 / 1.40 ms | 4.82 / 5.34 ms | 316 MB | 202 MB | 0.73 s |
| Game above | 105,431 | 34,183 | 9,052 | 1.0 M | | | | | |

- *Drawn:* inside the picture and at least about a pixel large. *Seen:* at least one pixel of the finished picture belongs to it. Counted once in the same frames, by letting the shader write numbers of objects instead of colours.
- **Most of what the card draws is hidden** behind houses and trees: 73 to 98 percent of the drawn objects. In a million objects, the 100,000 to 160,000 additional ones that are drawn, nearly all of them hidden, cost 1.1 to 1.2 ms. So much could be saved on this card by leaving out what is hidden.
- **Always say how fast frames follow each other.** A card with little to do lowers its clock: `valley` with 100,000 objects takes 2.2 ms on the card as fast as possible, 2.8 ms with a frame every 4 ms and 3.7 ms with one every 8 ms.
- **CPU time does not depend on the number of objects, as long as frames follow each other equally fast.** From 100,000 to a million it changed by +2 percent (`valley`) and -2 percent (`town`) with a frame every 4 ms. Every 8 ms it was +1 and +10 percent, with runs that differ as much. **As fast as possible it grows by 28 to 32 percent,** which is 0.05 to 0.08 ms: the processor then waits longer for the card and rests in between.
- An almost empty game needs 191 MB private and 121 MB on the card (Vulkan 176 and 129). Of the 144 MB on the card, the unfinished picture takes 76, shadow maps 26, textures 10, the finished picture 9 and all objects 5.
- A resting object costs 53 bytes on the card and 12 bytes in the memory of the computer.
- The worst that a game can do with huge objects: 34 ms for a frame, instead of seconds and a lost card.
- A model with 15,000 triangles and textures of 2,048 pixels is imported in 1.0 s.

**Against the prototype and Bevy,** 105,000 objects, scene `town`, as fast as possible. Vulkan / DX12:

| | Our prototype | Bevy 0.20.1 | Phase 2 |
|---|---|---|---|
| Samples for each pixel, shadow maps | 1, 1 | 1, 1 | 4, 3 |
| GPU | 3.57 / 3.43 ms | 4.45 ms | 1.33 / 1.37 ms |
| CPU for drawing | 0.26 / 0.22 ms | 4.28 ms | 0.16 / 0.20 ms |
| Private memory | 149 / 196 MB | 1,071 MB | 187 / 231 MB |
| On the card | 89 / 111 MB | | 139 / 130 MB |
| GPU with a million objects | 24.6 / 24.4 ms, with two detail levels 10.0 / 9.6 ms | | 2.04 / 2.07 ms |

The scenes are made by the same rules, not object for object. We need more memory than the prototype because of the samples and shadow maps.

**The measurement program** (`engine/docs/graphics-check.md`) on this computer, scene `valley`, DX12 / Vulkan. The full result is `engine/measurements/graphics-check/rx-7600.json`:

| Scene | Pictures per second, as fast as possible | GPU, 60 pictures per second |
|---|---|---|
| 10,000 objects, 1600x900 | 695 / 703 | 2.5 / 2.3 ms |
| 100,000 objects, 1920x1080 | 424 / 438 | 4.1 / 3.7 ms |
| 1,000,000 objects, 1920x1080 | 325 / 331 | 5.2 / 4.9 ms |

## The first playable game (Phase 3)

The sample `playground` with `bodies=1000`: 1,044 things with bodies, 300 of them always moving, one character, moving floors, in the scene `valley` with 100,000 solid objects. DX12, 1920x1080, release build, in the sandbox, 60 ticks per second. Medians, after a slash the 99th percentile. Criteria and commands: [phase 3](phases/phase-3.md#result).

| | DX12 | Vulkan |
|---|---|---|
| CPU, whole frame with a tick, a frame every 4 ms | 1.4 / 2.9 ms | 1.4 / 2.7 ms |
| Of it: drawing, comparing rows, the code of the game | 0.40, 0.05, 0.04 ms | |
| GPU, without a window / in a window with 165 pictures per second | 2.2 / 2.3 ms | 2.1 / 2.2 ms |
| Private memory in a window with sound, very first session | 254 to 260 MB | 282 MB |
| Of that on the card | 156 MB | 184 MB |
| Start of the process to the first picture | 0.40 to 0.44 s | 0.38 to 0.45 s |
| The very first time, from the first message | 0.95 to 1.02 s | 1.2 s |

- **A key** is in a finished picture after 17 / 25 ms with 60 ticks per second, 22 / 45 ms with 30, at 60 pictures per second. The monitor adds its own time.
- **Physics alone,** 100 characters and 359 awake boxes among 100,000 solid objects: 2.1 ms per tick with one thread, 1.6 with two, 1.5 with four or six. The solid objects need 15 MB and 28 ms once, and make a step 11 percent longer than 1,000 of them do (one thread, median of five runs, from 1 to 14).
- **On DX12, shaders that are translated in advance** save 0.1 to 0.2 s of every start and about 5 MB.
- **If the process that prepares shaders and the game run at the same time,** both compile everything, and the game keeps 70 MB more.
- **A window** adds 9 MB on the card with DX12 and 32 MB with Vulkan. Sounds take 3 MB.
- **100,000 particles** take 1.5 ms of the card, 0.6 ms at 960x540.
- **A killed game** shows pictures again after 0.54 s. A change of the code is seen 2.2 s after saving, of that 1.8 s Cargo.
- **A server** with the game needs 14 MB resident, and 32 MB with all 100,000 solid objects.
- **A game that sends a million bodies** starts in 6 s, needs up to 1.4 s for a tick and 1.3 GB, and slows down nobody else.
- Program with everything: 28 MB, 16 MB for servers.

## Multiplayer (Phase 4)

See [criteria and reproduction commands](phases/phase-4.md#result). Measurements on 23 December 2026 used the reference PC, Windows 11 release programs, 60 game ticks/s, one physics worker per room, sandboxed Wasm and real loopback QUIC. The compatible revisions are in `workspace.lock`. No result here represents a second computer. The old [network prototype](#networking) predates these runs.

**Input and movement.** In an off-monitor 1280×720 DX12 window at 60 pictures/s, the final adverse run measured 22.46 ms median, 29.94 ms p99 from tool press to finished picture. Focus stayed false. An earlier run was 17.81 / 26.30 ms. The recorded course used two restricted processes and a hand-driven clock, independent of QUIC. Movement started at input tick 32. All 14 coins were collected. Among 1,103 corrections the median, p99 and maximum were 0.85, 4.46 and 119.15 mm. Replaying took 0.423, 0.849 and 1.296 ms respectively. The 5 cm goal is a percentile. The camera smooths small differences.

**Sixteen players.** Two runs of 1,800 ticks with 100,000 solid objects. The proxies counted both directions before dropping packets, including connection setup, QUIC acknowledgements, retransmissions and 28 bytes per UDP/IPv4 datagram. The 100 ms RTT, ±20 ms jitter and 2% independent loss were simulated. Fixed random seeds do not make real process scheduling deterministic.

| Run | Per-player mean / highest kbit/s | Room resident / private MB | Room tick median / p99 ms | Mean physics ms | Gaps / pose samples | Estimated delay over 200 ms |
|---|---|---|---|---|---|---|
| A | 115.01 / 116.61 | 24.42 / 18.01 | 0.565 / 1.240 | 0.356 | 192 / 27,937 | 2, maximum 202 ms |
| B | 115.09 / 117.13 | 24.00 / 18.03 | 0.661 / 1.677 | 0.436 | 162 / 27,875 | 20, maximum 226 ms |

These are game-process memory counters. The trusted endpoint and other clients are separate. A six-second Windows process CPU sample gave 0.078 and 0.094 CPU seconds for the two room workers. A gap means a stop or movement exceeding 12 m/s for the first other walking character in a client's view. The delay compares that view's timeline to the room tick, including 0.725 tick estimated filter lag. At least 99.3% of sampled poses met both conditions in aggregate. Individual players can fare worse. Crowd contacts produced p99 prediction discrepancies as high as 1.10 m for one player. Four clients in run B had a replay above 4 ms, the longest 5.215 ms. The solo result should not be generalised to collisions.

**Sixty-four players.** Normal loopback, 1,200 ticks, 20,000 scenery objects. All 64 stayed connected. Mean server-side traffic was 200.1 kbit/s per player, maximum 202.6, over 19.3 s with the full roster. The room used 19.37 MB resident, 13.61 MB private, 0.500 CPU seconds in a 6.01 s sample, 1.254 / 10.181 ms median / p99 per tick. The local PC ran 64 additional game processes. Long scheduling pauses occurred on clients.

**Ten rooms.** One simulated player per room, 20,000 scenery objects each, 710 ticks. Windows process CPU time sampled for 6.01 s. Memory at the end of each run, decimal MB. Tick time includes the pipe exchange.

| Room | CPU seconds | Resident MB | Private MB | Tick median / p99 ms |
|---|---|---|---|---|
| 1 | 0.063 | 14.18 | 8.16 | 0.464 / 5.472 |
| 2 | 0.219 | 14.07 | 7.85 | 0.727 / 5.697 |
| 3 | 0.156 | 14.23 | 8.25 | 0.484 / 6.188 |
| 4 | 0.141 | 14.08 | 7.91 | 0.513 / 5.659 |
| 5 | 0.188 | 14.17 | 7.98 | 0.545 / 5.945 |
| 6 | 0.266 | 14.22 | 8.23 | 0.672 / 5.429 |
| 7 | 0.203 | 14.23 | 8.21 | 0.606 / 5.507 |
| 8 | 0.297 | 14.09 | 7.96 | 0.637 / 4.818 |
| 9 | 0.281 | 14.26 | 8.29 | 0.636 / 5.140 |
| 10 | 0.219 | 14.08 | 7.89 | 0.586 / 5.828 |

**Recovery.** In a second run with eleven clients the first room was terminated at about two seconds. Its process was back in 19 ms from detection, both clients reported their original character row and colour 51 ms after starting to reconnect. The other nine rooms had no restart or departure. Separately, after a 10 s disconnect the same player recovered the same row and colour in 33 and 49 ms from the reconnect attempt in two runs. A separate departure left zero people and zero cameras after the 20 s grace period. This does not test durable inventory.

**Pictures.** The three-client offscreen recording used a standalone server and three independent client relays. The captured client's 390 frames at 1280×720 on DX12 took 0.43 / 1.04 ms CPU drawing and 1.59 / 2.70 ms GPU, 188.3 MB private and 91.2 MB on the card. The 8.5 s excerpt is silent. The windowed Phase 3 memory and particle findings still stand.

## Headless authoring (Phase 5)

Release programs on the Windows reference machine, 24 December 2026. Compatible revisions in `workspace.lock`. Medians of three independent projects per size. Each grid tile had a visual and a static box. A single batch raised 20 tiles and renamed one of them. The 10,000-object run also rendered before, changed and restored frames. Each returned to identical original JSON and level bytes after undo. See [Phase 5](phases/phase-5.md#result).

| Measured | 10,000 objects | 100,000 objects |
|---|---:|---:|
| Canonical JSON / cooked level, MB | 8.03 / 0.99 | 80.44 / 9.98 |
| Grid creation and save from CLI, ms | 66.62 | 585.89 |
| Reopen / reopen and save, ms | 39.81 / 75.23 | 403.92 / 718.78 |
| CLI private memory after creation, decimal MB | 13.73 | 106.82 |
| Cook including output via MCP, ms | 7.90 | 69.36 |
| Preview selection edit via MCP, ms | 0.626 | 0.500 |
| Apply and persist / undo and persist / redo and persist, ms | 36.21 / 37.46 / 37.06 | 334.69 / 376.49 / 344.13 |
| Inspect one object via warm MCP, ms | 0.097 | 0.079 |
| Median inspect response, bytes | 1,231 | 1,222 |
| Ten-result page response, bytes | 2,086 | 2,104 |

CLI times are internal elapsed times without process start. MCP times include JSON-RPC, stdio and client receipt. Each lookup measurement used 50 ids. Subtracting the tool's internal duration gave 0.084 / 0.067 ms median remaining overhead. The tools/list reply was 784 bytes. Private memory is a process sample, not peak memory. A first implementation took 19.26 ms to preview the 20-object change at 100,000 objects. Indexing the hierarchy and validating affected subtrees removed the full scan for this edit. A save still serialises the whole document.

The 10,000-tile scene at 960×540 on DX12, 60 frames as fast as possible, took 0.202 / 0.768 ms CPU and 0.548 / 0.915 ms GPU (median / p99, medians across the three runs). The seeded 1,000-edit library test on a smaller hierarchy took 7.38 ms for all edits, 1.33 ms to undo all and 1.08 ms to redo all in one release run. It excludes disk saves.

**Sunbell Quay.** The 2,180 records build to 2,637 placements, 189 static colliders, 10 lamps and three cameras. Cooked size 146,928 bytes. Reimport of the three small assets on a fresh copy took 38.73 ms including document load and save, repeats 29.65 and 29.13 ms. The 180-tick recorded visitor left the pier, jumped, landed and reached the tower stairs, with zero game failures. One four-player session over impaired loopback ran 240 ticks with 100 ms RTT, 20 ms jitter and 2% loss per direction. All four clients stayed connected, room median / p99 tick 0.253 / 0.440 ms. A separate off-monitor check kept focus false for 230 ticks in both solo and multiplayer modes. No Linux, second physical computer or interactive editor was tested.

## Rubrix Studio (Phase 6)

Release programs on the reference computer, 24 December 2026, DX12, 1920x1080. Medians of three runs, after a slash the 99th percentile. The whole program without its window: mouse and keys go in, and a finished picture is on the card. A frame every 8 ms, as on a display with 120 Hz. Repeat it with the example `measure` of the crate `studio`. The large project has 100,000 boxes, each with a look and a body. Criteria: [Phase 6](phases/phase-6.md#result).

| | CPU per frame, 100,000 objects | Input to finished picture | CPU, Sunbell Quay (2,166 objects) |
|---|---|---|---|
| Nothing happens. A window sleeps instead | 0.88 / 1.66 ms | | 0.91 / 1.77 ms |
| The pointer moves over the world and finds what is below it | 1.07 / 2.37 ms | 2.3 / 3.8 ms | 1.05 / 2.23 ms |
| Flying | 1.15 / 2.04 ms | 2.4 / 3.4 ms | 1.22 / 2.19 ms |
| Something else is chosen | 1.18 / 2.15 ms | 2.8 / 3.7 ms | 1.21 / 2.00 ms |
| Dragging one object | 1.20 / 2.79 ms | 2.8 / 4.5 ms | 1.12 / 2.37 ms |
| A step: a number is written into a field | 1.11 / 1.87 ms | 2.7 / 3.5 ms | 1.18 / 3.99 ms |
| Rolling through the list of all objects | 0.98 / 1.62 ms | 1.4 / 2.2 ms | 1.12 / 2.07 ms |
| Dragging 1,000 objects | **3.05 / 4.72 ms** | 4.7 / 6.4 ms | |
| Copying one object, 1,000 objects | **12.3 / 16.1, 16.6 / 21.9 ms** | 14 / 18, 18 / 24 ms | |
| Undoing the copy of one, redoing it | **5.3 / 6.2, 2.5 / 4.4 ms** | 6.8 / 7.8, 4.1 / 6.1 ms | |
| A letter in the search of the scene, when it finds all of them | **20.5 / 24.1 ms** | 21 / 25 ms | 1.56 / 2.34 ms |
| A letter in the search for everything (Ctrl+K) | **13.9 / 16.8 ms** | 14 / 17 ms | 1.54 / 2.92 ms |

- **The budget is 2 ms.** The medians of everyday work keep it, and their 99th percentiles are between 1.6 and 2.8 ms. Without a pause between frames, when the processor does not rest, they are 0.39 / 0.74 ms for nothing, 0.70 / 1.44 for choosing and 0.74 / 1.35 for dragging. What is bold misses the budget. Each of these is a single frame, except for dragging 1,000 objects, which still fits 120 pictures per second.
- **The display** adds its own time to the way from input to picture. That needs a visible window, so nobody has measured it.
- **Opening** 100,000 objects takes 0.58 s, Sunbell Quay 0.04 s and 0.08 s until all small pictures are there.
- **Saving** takes 342 ms on a thread of its own, 20 ms for Sunbell Quay. Frames take 0.83 / 1.77 ms meanwhile. With the pause that collects several steps, a change is on the disk after 1.4 s. The journal has it at once.
- **Deleting** all 100,000 objects takes 0.84 s, and bringing them back 0.22 s.
- **Importing** `cloth.png` and `sails.glb` into the large project takes 41 and 29 ms, on another thread. The step at the end is a frame of 24 and 17 ms.
- **Memory** of the program with its window: Sunbell Quay 217 MB private, 110 MB resident, 130 MB on the card. 100,000 objects 392, 286 and 127 MB.

## Distribution (Phase 7)

See [acceptance, open checks and revisions](phases/phase-7.md#result). Measurements use the Windows reference PC, release builds and fresh library directories. The desktop remained in use. No Linux, physical LAN or second hardware class was measured.

Five runs per row, median and observed maximum. This cannot estimate p99 reliably. These are engineering checks on one machine. Timing started after compilation and other test runs finished. The player processes inherited only the Windows system directory on PATH. The desktop remained in use.

| Operation | Median | Slowest of five |
|---|---:|---:|
| Start Rubrix Launcher to first presented frame, populated library, 1920×1080 | 281 ms | 318 ms |
| Launcher CPU over the next 8 s, idle | 15.6 ms | 31.3 ms |
| Launcher private / resident at 9 s | 82.3 / 76.2 MB | 83.0 / 76.4 MB |
| Private / resident immediately after releasing the graphics owner | 46.5 / 43.2 MB | 47.2 / 43.3 MB |
| Export Sunbell Quay including validation, cover and signature | 754 ms | 875 ms |
| Install from local file into an empty library | 526 ms | 563 ms |
| Solo start with fresh graphics profile / repeat | 1,135 / 287 ms | 1,180 / 318 ms |
| Independent server ready, already installed | 231 ms | 241 ms |
| First visit through download, local checks and preparation, 50 Mbit/s | 1,759 ms | 1,830 ms |
| First visit through usable replicated state | 2,169 ms | 2,240 ms |
| Same invitation through usable state, cache hit | 468 ms | 470 ms |

**Reproduce.** Build with `dev bundle` and `dev kit`. Export scene 1 with camera 51. The original Sunbell package was 1,827,933 bytes, of which 125,025 were the module and 1,555,200 the raw cover. The same list in the static folder had six objects. Arena was 1,657,635 bytes. A separate copy of the scene used a 2048² awning and a second 676² texture for the transfer measurement. Use different signed game slugs and fresh library directories for first runs. This also separates AppContainer profiles. Repeats use the same directories. Five exports with identical inputs matched byte for byte.

- Launcher ran as `rubrix-launcher --away DATA 1920 1080 9`. Measure wall time from process creation through receipt of the first presentation record, and process CPU during the following eight seconds. CPU was about 0.20 percent of a core at the median, with coarse timer resolution. The final sample explicitly dropped the screen, GPU and textures as minimisation does. **Above the 30 MB estimate** immediately afterwards. This was an off-desktop window, not a physical minimise test or a measurement after a long hidden interval.
- Run `rubrix install FILE --yes --data DATA`, then `rubrix play ID --ticks 24 --away --data DATA` twice. Solo start uses the later of observed ready and first-picture timing relative to the runtime start. The clock starts in the command. No mouse or display latency is included. Each fresh profile contained 1,827,936 bytes of installed objects and manifest with the measurement slug, 45,286,816 bytes of local runtime copies and code caches, and 47,114,752 bytes total after two starts. This excludes OS-managed profiles and driver storage. Program copies are shared by games, separated by runtime and graphical or headless role. The independent folder was 69,555,703 bytes including all fixed programs and licence texts.
- Start `rubrix host ID --bytes-per-second 6250000 --quiet --seats 20`, then run `rubrix join LINK --yes --away --ticks 32 --data FRESH` twice. One stream at a time, data rate limited by the host. A fresh signed transfer fixture was 8,027,041 bytes. Its 8,026,176 object bytes travelled on the first visit and **zero** on the second. Both visits checked the small offer and manifest. Time includes inspection, transaction, restricted startup, real loopback QUIC and the first tick with input and nonempty replicated rows. Add `before_play_ms` and the control event's `observed_ms`. This is a proxy for click to control with no human confirmation time. DX12 game clients used silent 1280×720 off-monitor windows at 60 Hz. The tests do not establish actual LAN latency.

**Regression comparison.** The first full run reported 33 percent background CPU just after the distribution tests. The background load during those earlier samples is unknown. A quieter `dev bench` passed without modifying the baseline. Sandboxed Arena with 5,000 units took 0.636 ms per tick (p99 0.989 ms) against 0.657 ms stored. The sandbox/native ratio was 1.140. Four-thread physics among 100,000 solids took 1.446 ms (p99 1.797 ms).

A separate read-only `dev task new phase6-control --at-lock` reproduced engine d4c1d6f and its SDK in an independent build directory. We ran the complete release measurement in order 6, 7, 6, 7 with 3.5 to 5.0 percent background CPU before runs. Midpoints of the two medians in milliseconds, old to new, were 0.630 to 0.629 for sandboxed Arena, 1.433 to 1.425 for four-thread physics and 75.4 to 77.1 for a cached process start. Those differences are below the noise threshold.

**Qualification.** Checkpoint reload into changed code measured 1.780 to 2.051 ms in that comparison, 15.2 percent higher. The passing full run gave 1.799 ms against 2.156 stored. Five isolated checkpoint runs on the new revision ranged from 1.718 to 2.019 ms. Neither the checkpoint logic nor that benchmark changed. The difference is unresolved. The solids memory counter still varies wildly, including a negative delta in one control run. No new stable memory claim follows from it.

## Sandboxed game code

The test game "arena": movement, neighbour search, decisions, combat, projectiles, spawning, deaths, engine-side checks and render output. Wasmtime 48.0.12.

| Units | Native Rust | Sandboxed, no interruption checks | Sandboxed, with checks |
|---|---|---|---|
| 5,000 | 0.52 ms | 0.60 ms | 0.64 ms |
| 20,000 | 2.26 ms | 2.50 ms | 2.84 ms |

- Most of the remaining gap is one loop over `xyz` values that the compiler does not vectorise for WebAssembly. Separate columns for x, y and z would avoid it.
- Single loops say little: the same sandboxed code took between 0.16 ns per row (one packed number, no checks) and 0.92 ns (three numbers in a record, with checks). Both were right.
- Interruption checks cost 5 to 38 percent on ordinary code, up to 3.4 times on tight loops.
- Same rules in Luau, outside Roblox, 5,000 units: 1.10 ms with native code generation, 3.35 to 3.87 ms interpreted. Allocation-heavy logic was 3.4 to 4.8 times slower in Luau's generated code than in sandboxed Rust. **Roblox itself was never measured.**

## Memory designs

Complete tick, interruption checks on, identical results in every variant.

| Design | 5,000 units | 20,000 units | Safe functions only |
|---|---|---|---|
| **Game owns its world** (D-0004) | 0.64 ms | 2.84 ms | yes |
| Same, with a copy of the memory every tick | 0.75 ms | 3.06 ms | yes |
| Input copy, checked output buffers | 0.65 ms | 2.83 ms | yes |
| Copies for every system | 0.66 ms | 2.88 ms | yes |
| Engine memory mapped into the game | 0.65 ms | 2.76 ms | **no** |
| One engine call per value | 1.23 ms | 5.46 ms | yes |

- Copying inputs and outputs for 20,000 units takes 0.1 ms.
- **Mapped memory kills the host.** `memory.copy`, `memory.fill` or a host write into a read-only page ended the process with an access violation, on Wasmtime 48.0.12 and 52.0.0. A plain store traps cleanly, which is why the first test missed it.
- Four worker instances with copied inputs cut the 20,000-unit tick from 2.84 to 1.77 ms. Native threads reached 1.30 ms.

## Entity storage

Sandboxed, 20,000 units, complete tick.

| | Plain tables | hecs | bevy_ecs 0.20.1 |
|---|---|---|---|
| Tick | 2.67 ms | 3.34 ms | 3.44 ms |
| Game memory | 6 MB | 10 MB | 23 MB |
| Module size | 78 KB | 184 KB | 700 KB |
| Compile time, 12 threads | 18 ms | 45 ms | 128 ms |

## Compiling and loading

| Module | Cranelift, 12 threads | Cranelift, 2 threads | Winch, 12 threads |
|---|---|---|---|
| 78 KB | 15 ms | 55 ms | 5 ms |
| 700 KB | 92 ms | 277 ms | 26 ms |
| 2.2 MB | 308 ms | 885 ms | 73 ms |

- The 2.2 MB module is 560 KB compressed as portable code and 1,679 KB as machine code.
- Compiling it needs 55 MB (1 thread) to 122 MB (12 threads).
- Loading a small game from the local cache: 0.5 to 0.7 ms.
- Machine code from a server would only save time on fast connections: above 17 Mbit/s on this PC, and at most half a second. For a cheap PC the limit is about 5 Mbit/s and the gain up to 1.7 s, once per game version (estimate, two threads at half speed).
- Code from Winch runs the tick 1.46 times slower. Switching a running game to optimised code took 1.6 ms and changed nothing in the simulation.

## Checkpoints and recovery

- Copying 6 MB of game memory: 0.30 ms. Restoring it into a fresh instance: 1.4 ms. Roughly 5 ms per 100 MB (estimate).
- After a trap in the middle of a tick, partial changes stay in memory. After restoring, the simulation continued bit for bit as if nothing had happened.

## Process sandbox

Windows AppContainer without capabilities plus a job object.

- Denied: user files, network, starting programs, clipboard text. Memory was capped.
- Worked: a window with presented frames on DX12 and Vulkan (outside every monitor, without focus), default audio output, the gamepad library, raw mouse registration.
- Passing 600 bytes to the launcher and back: 10 to 13 µs, 99th percentile up to 37 µs.
- Frame times inside and outside the sandbox were the same within noise.
- Deleting the sandbox profile after each run cost 0.1 to 0.3 s at every start, because the graphics driver keeps its shader cache there.

## Server process

Sandboxed game, 300 awake physics bodies, no graphics library.

| Units | Tick (30 per second) | Physics step (60 per second) | Private memory, cached game |
|---|---|---|---|
| 50 | 0.008 ms | 0.30 ms | 5.9 MB |
| 1,000 | 0.11 ms | 0.35 ms | 6.1 MB |
| 5,000 | 0.55 ms | 0.30 ms | 7.2 MB |

Compiling inside the process raises private memory to about 20 MB, so compile elsewhere and load the cache.

## Rendering

**The prototype.** The real one is [above](#the-real-renderer-phase-2). On wgpu 31.0.1, offscreen, 1920x1080: GPU culling for camera and sun, one 2048 shadow map, sun and 24 point lights, HDR, tone mapping. The whole frame includes physics and a sandboxed tick with code from Winch (0.83 ms for 5,000 units).

| Scene | CPU, whole frame | GPU, Vulkan / DX12 |
|---|---|---|
| 1,500 objects | 0.61 / 0.53 ms | 0.82 / 0.67 ms |
| 105,000 objects | 1.39 / 1.13 ms (99th percentile 2.1 to 3.5) | 3.57 / 3.43 ms |
| 1,000,000 objects | 1.60 / 1.59 ms | 24.6 / 24.4 ms |
| 1,000,000 objects, two detail levels | 0.28 ms for rendering alone | 10.0 / 9.6 ms |

- CPU cost does not grow with the number of objects. Triangles are the limit, so detail levels belong into the first version.
- Memory, 105,000 objects: 81 / 93 MB resident, 149 / 196 MB private, 89 / 111 MB on the card. Windows counts graphics memory as private too, so these overlap.
- wgpu's DX12 descriptor heap can be limited (20,000 bindings), which saves 28 MB. A bare DX12 device is already 41 to 44 MB.
- wgpu costs about 0.03 ms per frame more than raw Vulkan with GPU-driven drawing (first pass).
- Process start to first finished frame: 0.18 to 0.38 s.
- WARP, the software renderer, drew the small scene in 0.26 s without the graphics card.

Bevy 0.20.1's renderer, same scene, best setting: 4.28 ms CPU, 4.45 ms GPU, 1,071 MB private. Our prototype's render side: 0.34 ms CPU, 177 MB. Bevy does much more.

## Physics

Per step at 60 Hz, 6 threads. Rapier 0.36.1, Box3D of 15 December 2026, Jolt of 21 December 2026.

| | Rapier | Box3D | Jolt |
|---|---|---|---|
| Terrain, 1,200 bodies | 0.99 to 1.48 ms | 0.40 to 0.48 ms | 0.53 to 0.87 ms |
| 100 ragdolls | 0.92 ms | 0.47 ms | 0.54 ms |
| Ray cast | 0.54 µs | 0.67 µs | 0.49 µs |
| Sphere cast | 5.3 µs | 1.8 µs | 1.5 µs |
| Save and restore 300 bodies exactly | 2.2 ms | no public interface | 0.24 ms |

Rapier inside a game module: 1.3 times native (first pass).

## Networking

QUIC through quinn 0.11.12, server and clients on one computer, 30 snapshots of 600 bytes out and 60 inputs of 48 bytes in per player and second.

| Players | Server CPU per player | Memory per connection |
|---|---|---|
| 16 | 0.40 % of a core | 61 KB |
| 100 | 0.16 % | 51 KB |
| 300 | 0.07 % | 51 KB |

- Small rooms mostly pay for waking up. Rooms should share one endpoint.
- 200 visible objects, 60 of them moving: 84 kbit/s per player (first pass).
- The prototype did not test loss, delay or jitter. See [Phase 4](#multiplayer-phase-4).

## Hub storage

SQLite from one Python thread: 5,700 write transactions of 2 KB per second, 15,900 catalogue pages per second over 100,000 games.

## Studio interface

egui 0.38.1, an editor-like screen with tree, inspector, asset grid, log and 3D view, painted by about 100 lines of our own on wgpu.

| Objects in the scene | CPU per frame, median / 99th percentile | Search or full tree rebuild |
|---|---|---|
| 100,000 | 0.75 / 1.36 ms | 4.8 ms |
| 1,000,000 | 0.74 / 1.25 ms | 57 ms, so move it to a worker |

## Building this project

| What | Result |
|---|---|
| `dev verify` from nothing: all repositories, all checks and tests | 5 min 46 s, `build/` then has 3.8 GB (Phase 2) |
| Programs that draw, in release, for the first time | 2 min 40 s, `build/` then has 5.1 GB (Phase 2). It was 2.6 GB after Phase 1 |
| Engine from nothing | 4 min 34 s for all tests, 4 min 4 s for the programs in release. `build/` then has 6.4 GB (Phase 3) |
| Tests of `engine` after a one-line change in `physics` | 40 s, of that 9 s compiling (Phase 3). All tests of `engine`: 67 to 86 s |
| Tests of `engine` after a one-line change in `renderer` | 30 s, of that 4 s compiling (Phase 2). All tests of `engine`: 51 s |
| `dev check --all` after everything was built | 5 s (Phase 1) |
| One crate built alone after everything else | Cargo compiles wgpu (`-p renderer`: 25 libraries, 29 s, 230 MB) or also Wasmtime (`-p stage`: 32 libraries, 62 s, 440 MB) again and keeps both. With `--workspace --test scene` it compiles one crate in 1.4 s (Phase 2) |
| A day of development | `build/` grew to 17.6 GB (Phase 2) and 20.5 GB (Phase 3), most of it outdated |
| Edit to finished module, crate of 77 files, unoptimised / `opt-level = 1` | 1.8 / 2.2 s (first pass) |
| Edit to finished native build, same crate | 1.5 s (first pass) |
| Edit to finished program, tiny program, default linker / `rust-lld` | 0.63 / 1.09 s (foundation, Rust 1.100, 7 runs each) |
| Two repositories, one build folder | the outside dependency was compiled once (foundation) |
| Two checkouts of one repository, one build folder | **Cargo ran the wrong checkout's program** and called it up to date (foundation) |
| Two builds in one folder | same profile: the second waits. Different profile: both run (foundation) |
| Build output of all research prototypes | 11.8 GB, of that 1.4 GB for Bevy's renderer alone |

## Phase 8 follow-up

[Tideball and target reconciliation](phases/phase-8.md#result) and `games/compare/README.md` distinguish measured work from earlier targets. No change was made to the stored performance baseline.

### Storage and transfer

The original Sunbell file occupied 1,827,933 bytes. The measurement slug changed the installed bodies plus manifest to 1,827,936 bytes. After two starts, locally copied runtime files and code caches added 45,286,816 bytes for 47,114,752 bytes total. The separate trusted 69,555,703-byte folder is a software distribution, not part of a game download. Windows and driver storage were excluded.

The 50 Mbit/s transfer fixture used different, larger textures. Its 8,027,041 bytes comprise an 865-byte signed manifest and 8,026,176 object bytes. Only the latter were counted as transferred game bodies. Zero on rejoin still permits manifest, offer, QUIC and transport traffic. At 6,250,000 bytes/s those bodies alone require about 1.284 seconds at the nominal limit (calculation). Validation, compilation and setup may overlap. The Phase 8 Tideball rehearsal separately measured a 6,737,472-byte package, 542-byte manifest, 6,736,930 body bytes and zero cached body bytes. That visit was not rate-limited.

### Checkpoint investigation

The earlier two-pair result was +15.2%. Engine d4c1d6f and 6b70b2f have the same checkpoint and benchmark code. The comparison loads the exact same arena.wasm in both executables. It saves a 20,000-unit state after 100 ticks, then measures new instance creation and reload through the migration path. The description comes from the same module. This is not a timing of a whole source edit.

Run `dev task new p8control --at-lock` against the Phase 6 lock. Build `cargo build --locked --release --workspace --bin bench` in that engine and the review engine. From the parent run

    python workspace/preview/checkpoint.py tasks/p8control/build/cargo/release/bench.exe build/cargo/release/bench.exe build/cargo/wasm32-unknown-unknown/release build/pairs.json --pairs 16

On the reference PC, each process invocation reports a median of five round medians, 30 reload attempts per round. Order alternates AB/BA. Record operating system, CPU, hashes and background usage before each run. The two samples below are independent series. The raw program's small-round percentile fields are retained for transparency and are not used to estimate tail latency.

| Series | Phase 6 median | Phase 7 median | Median paired change |
|---|---:|---:|---:|
| [12 pairs](../preview/checkpoint.json) | 1.977 ms | 2.022 ms | +0.83% |
| [16 more pairs](../preview/quiet.json) | 1.993 ms | 1.917 ms | +1.79% |

The second series had phase ranges 1.730–2.150 and 1.664–2.313 ms. CPU use varied, with two readings over 10% in that series. Median of ratios and ratio of medians can differ. The earlier increase did not reproduce consistently above the project's 10% noise threshold. No cause was isolated. The original paired run exercised additional scenarios earlier in the process. Do not remove the earlier observation or attribute the change to packaging without further evidence.

### Reference rerun

The Phase 8 [full benchmark](../preview/reference/bench.txt) passed against the unchanged stored baseline. Checkpoint reload measured 1.988 ms. The 5,000-unit sandboxed tick was 0.648 ms, with 0.955 ms p99, and 1.164 times native. Four-thread physics among 100,000 solids was 1.494 ms median and 2.049 ms p99. The fluctuating solids memory delta remains unsuitable for a regression claim.

Run the following command five times sequentially on the reference Windows PC after builds and other tests finish. The reference scene uses the SDK arena, independent of both Regatta and Tideball.

    dev render arena --argument units=5000 --scenery valley --count 100000 --size 1920x1080 --frames 2048 --pace 4 --every 1 --release --backend dx12 --out build/phase8/reference.png --json

[Run 1](../preview/reference/valley1.json) · [2](../preview/reference/valley2.json) · [3](../preview/reference/valley3.json) · [4](../preview/reference/valley4.json) · [5](../preview/reference/valley5.json). Only local picture paths were removed from the JSON. DX12 driver 32.0.32029.2010, seed 1. At the final frame the arena reported 5,436 game visuals including transient rows and 100,000 static objects. Each session contributed 2,048 frames. The median of session CPU medians was 1.883 ms and GPU medians 2.534 ms. Session CPU p99 values were 4.109, 3.816, 3.961, 4.112 and 3.826 ms. Two runs exceeded 4 ms. This is a per-frame percentile in each session. Five runs alone cannot estimate a session-level p99. Player private memory ranged from 255.2 to 263.3 MB, GPU 148.6 to 148.7 MB. First picture ranged from 621 to 799 ms. Do not equate this with a package download or a click-to-control measurement.
