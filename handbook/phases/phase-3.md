# Phase 3: first playable

**State:** built on 23 December 2026. Everything is measured except criterion 1, which waits for [the session with a person](phase-3-session.md). [Result](#result) below. **Repositories:** `contracts`, `sdk`, `engine`.

You can start with this page alone. It is written for somebody who knows Rust and has made a small game before.

## In one paragraph

Phase 1 runs games, and Phase 2 draws them. In this phase somebody plays one. A window opens inside the restricted process, keys and mouse reach the game, boxes fall and collide, a person walks up stairs, and there is sound. The greatest risk comes first: nobody has shown yet that a window inside our sandbox can have the keyboard, hold the mouse and fill the screen. If it cannot, the renderer needs a process of its own.

**Why now.** Multiplayer needs bodies and a character that it can predict. And only a game that one can play shows whether our interface is any good.

## Read before you start

| Page | Why |
|---|---|
| `engine/docs/player-process.md` | The processes, and what was shown about windows and what was not |
| `engine/docs/physics.md` | The design, and what is known to be slow |
| `engine/docs/renderer.md` | How rows become objects, and what costs memory. A window is one more target |
| `engine/docs/runtime.md`, `contracts/docs/game-interface.md`, `sdk/docs/design.md` | What a game can say and hear today. You extend all three |
| [Decisions](../decisions/README.md) D-0004, D-0006, D-0008, D-0011, D-0013, D-0028 | The reasons |
| [Testing](../engineering/testing.md), [performance](../engineering/performance.md), [security](../engineering/security.md), `contracts/docs/changing-a-contract.md` | Rules, one page each |

Earlier prototype work informed this design. It is not a build dependency.

## What must exist at the end

1. **A player program:** a game with its picture, sound and input in one restricted process with a window. The same program runs without a window for tests.
2. **Physics** behind our own interface: bodies, solid scenery, queries, contacts.
3. **A character** that walks, jumps, climbs stairs and stands on moving floors.
4. **A camera** that follows it and turns with the mouse in every frame, not in every tick.
5. **Sounds with a place, particles, and a few lines of text.**
6. **Game interface 0.3,** and the SDK for all of this.
7. **`dev play <game>`** for people. For tests, recorded input: `--input <file>` for `dev run` and `dev render`.
8. **A sample game, `playground`:** one person walks, jumps, pushes and throws things, collects coins, and a text at the end says how long it took. Playable with keyboard and mouse or a gamepad.

## Technical requirements

### Window and input

- `winit` 0.30 (0.31 was still a beta in December 2026) and `gilrs`, each only inside our own crate, which only the player program contains (D-0013).
- **A game never sees keys.** It sees actions with a fixed meaning, as buttons and axes: move, look, jump, run, use, and some free ones. The engine makes them out of keys, mouse and gamepad.
- Input goes from the window to the supervisor and comes back with the next tick. That takes about 10 µs (measured), and so recording, restart and later the network use one path.
- Escape always frees the mouse, and no game can prevent it. When the window loses the focus, all buttons count as released.
- Full screen is a window without a frame in the size of the monitor. Never change the resolution of a monitor.
- Pictures are drawn on another thread than ticks, so a slow tick costs no picture. Comparing rows (`Stage::update`) stays on the thread of the game.
- When the process of a game dies, so does its window. The supervisor remembers place and size for the next one.

### Bodies

- One crate knows Rapier. Servers contain it, so it knows nothing about pictures.
- **Bodies are rows with marked columns,** as visible rows are. A game never creates or removes a body by command. So a checkpoint contains everything, and after a crash or a change of the code the bodies are rebuilt from the rows.
- The engine writes new places, turns and speeds with the record `Changes`, which exists already. If a value differs from what the engine wrote last, the game has changed it, and the engine follows.
- **Queries are commands:** a ray, a moving ball, everything within a ball. Answers arrive with the next tick and carry the number that the game gave to its question. If the sample shows that this wait makes games bad, propose a new decision. Do not add a call into the engine quietly (D-0004).
- Contacts are reported only for rows that ask for them.
- **Everything has a limit:** bodies, queries, contacts, size, speed. A value that is not finite never reaches Rapier.
- **Solid scenery:** every model gets a simple solid form when it is made or imported. The scenes from code (`scenes`) become solid. A scene format is work for Phase 5. Do not begin one.

A proposal for the marks. Change it if you find something better:

| Mark | Kind | Meaning |
|---|---|---|
| `body` | `U8` | 0 none, 1 rests, 2 is moved by the game, 3 by physics, 4 is a character |
| `solid` | `Asset` | The solid form. Without it, the one that belongs to the look |
| `velocity`, `spin` | `Vec3` | Speed, and speed of turning. Both sides may change them |
| `mass`, `friction`, `bounce` | `F32` | Of physical things |
| `walk` | `Vec3` | Of characters: where the game wants them to go, and how fast |
| `ground` | `Row` | Of characters: what they stand on. The engine writes it |

### Character and camera

- The controller is ours, in the same crate as physics. It must give the same result on a server later, so it knows nothing about frames.
- Sphere casts are too slow for it: 100 characters with six of them take 3.2 ms per step. A body whose speed is set, with rays to the ground, is probably cheaper. Try both before you decide.
- **This phase decides the tick rates.** Proposal: physics always makes 60 steps per second, and a game says whether it ticks 60, 30 or 20 times. Look at how soon a key has an effect.
- **The camera belongs to the player, not to the tick.** The game says in a row which other row to follow, from where and how far. The engine places the camera for each frame, from the blended place of that row and the movement of the mouse, and shortens the distance if a wall is in between. The direction is part of the input, so the game knows where its player looks.

### Sound, particles, text

- `kira` on `cpal`, only in the player program. The same mixer fills a buffer in tests. No sound device is no error, and neither is one that disappears.
- At most 64 sounds at once. The quietest are left out.
- Sounds and effects have numbers below 65,536 and are made by code, as the shapes are. Files of authors come with projects in Phase 5.
- Particles live on the card. The CPU only says that an effect begins. Correct order of transparent particles is not required.
- Text: lines with a place on the screen, one font with an open licence. No layout, no buttons.

### Start

- **Shaders are translated when the engine is built,** not at every start. Microsoft's compiler takes 0.3 to 0.4 s of each start on DX12. Checks of bounds and loops stay in them. What the driver does with them already happens before the first start, in a process of its own (`Companion::prepare`).
- The window opens at once and shows the name of the game until the first picture is there.

## Order of work

Each package ends with working, tested code and a commit. Do not start the next one with failing checks.

| Package | Content | Finished when |
|---|---|---|
| **3.1 Window** | `gpu` draws into a window. Crate for window and input, player program, `dev play`. First with a window outside every monitor, then one announced session with a person | Criterion 1. D-0006 is confirmed, or replaced by a new decision |
| **3.2 Bodies** | Interface 0.3, crate `physics`, solid scenery, queries, contacts, SDK, recorded input | Criteria 2, 5 and 6. D-0011 is confirmed or changed |
| **3.3 Character** | Controller, camera, actions, tick rates | Criteria 7 and 8 |
| **3.4 Sound and effects** | Mixer, sounds from code, particles, text | Criterion 11 |
| **3.5 Finish** | Shaders translated while building, `playground`, measurements, documentation, revisions recorded | All criteria |

3.2 does not need the window. If the session of 3.1 has to wait for a person, go on with 3.2 in the meantime.

## Suggested crates

All in `engine`. Change names or borders if you find something better, and say why in the commit.

| Crate | Content |
|---|---|
| `physics` | Bodies, shapes, queries, contacts, characters. The only one that knows Rapier |
| `window` | Window, keys, mouse, gamepads, actions. The only one that knows `winit` and `gilrs` |
| `sound` | Mixer, sounds from code, device. The only one that knows `kira` and `cpal` |
| `player` | The program inside the sandbox. Its companion for `game-host` holds picture, sound and window, as `render-game` holds a picture today |

Expected outside dependencies: `rapier3d` 0.36, `winit` 0.30, `gilrs` 0.11, `kira` 0.12 and something for text, such as `parley`. Each goes into `workspace/deps.toml` first (D-0026).

## Criteria

On the reference PC, 1920x1080, release build, DX12, inside the sandbox and in a window, unless stated otherwise. Record how each was shown.

| No. | Criterion |
|---|---|
| 1 | Keyboard focus, holding and freeing the mouse, full screen and back, resizing, minimising, and switching to another program work inside the sandbox. Shown in one session with a person, with a written list of steps |
| 2 | A recorded game gives the same tables bit for bit: ten times, with 1 and with 12 threads, with and without a picture |
| 3 | `playground` in a scenery of 100,000 solid objects, with 1,000 bodies, 300 of them awake: the whole frame with a tick takes at most 4 ms of CPU time (median) and 8 ms (99th percentile), and at most 5 ms on the GPU |
| 4 | The same takes at most 250 MB of private memory and 250 MB on the card, in the very first session too |
| 5 | 100 characters and 300 awake bodies take at most 1.7 ms per tick, a third of the budget for a tick |
| 6 | 100,000 solid objects at rest take at most 40 MB, and a step takes at most 10 percent longer than with 1,000 of them |
| 7 | A turn of the mouse is in the next picture. A key moves the character within 50 ms (median), from the event to the finished picture, at 60 pictures per second |
| 8 | A person walks through a course of stairs, slopes, gaps, narrow doors and moving floors by recorded input, without getting stuck or falling through |
| 9 | A million bodies, absurd sizes and speeds, invented row ids, and floods of queries, sounds, effects and text harm only the game that sends them |
| 10 | After its process is ended, the game goes on within 2 s: window at the same place, bodies with their places and speeds. After a change of its code within 3 s from saving |
| 11 | Side, distance and limit of sounds are tested in a buffer. 100,000 particles take at most 1 ms of the card. Particles and text have image tests on DX12, Vulkan and WARP |
| 12 | From the start of the process to the first picture: 0.5 s, and 1.0 s for the very first start on a computer |
| 13 | A server contains no window, sound or graphics, and stays under 20 MB resident with `playground` |
| 14 | After a one-line change in `physics`, `dev test engine` finishes in under a minute |

**If 1 fails,** find out what exactly Windows refuses. Some things a trusted process can do for the game: hand over the focus (`AllowSetForegroundWindow`), or keep the mouse in the window. Only then move the renderer into a process of its own, with a new decision first. **If 4 fails,** look at the pictures of the window and at the four samples for each pixel. **If 5 fails,** measure Jolt in the same scene (D-0011).

## Result

Measured on 23 December 2026 on the reference PC (i5-12400F, Radeon RX 7600, Windows 11), release build, 1920x1080, DX12, inside the sandbox, unless stated otherwise. **One criterion is open. Three are missed in part: memory of a game (by 2 to 4 percent), speed of particles (by half), and longer steps among many solid objects (by one percent). One is exactly at its limit.** All numbers are in [evidence](../evidence.md#the-first-playable-game-phase-3).

| No. | Verdict | Number | Shown by |
|---|---|---|---|
| 1 | **open** | Partial play report only. The overall experience was excellent, with intermittent focus or mouse capture trouble. Shown by tests only: the window opens inside the sandbox outside of every monitor, draws on three backends, and a new one opens at the same place after its process ended | [The session](phase-3-session.md) |
| 4 | **missed** by 2 to 4 percent | 254 to 260 MB private, 156 MB on the card, in the very first session, with a window and an open sound device. Vulkan: 282 and 184 MB | `dev play playground --argument bodies=1000 --count 100000 --away 1920x1080 --ticks 900 --json`, four sessions with DX12, two with Vulkan |
| 11 | sounds and pictures met, speed **missed** | 100,000 particles take 1.5 ms of the card instead of 1 ms, and 0.6 ms at a quarter of the pixels. Mixing large, soft ones with four samples for each pixel costs most of it | `sound/tests/buffer.rs`. The scenes `effects` and `words` in `pictures/tests/pictures.rs` on DX12, Vulkan and WARP |
| 6 | memory met, time **missed** by one percent | 15 MB. A step takes 11 percent longer than with 1,000 solid objects (median of five runs, from 1 to 14), instead of 10. That is 0.2 ms with one thread | `dev bench solids`, `dev bench bodies` |
| 12 | later starts met, the very first at the limit | 0.40 to 0.44 s from starting the process to the first picture. The very first: 0.95 to 1.02 s from its first message, of that 0.8 s preparing the shaders. Vulkan: 0.38 to 0.45 s and 1.2 s | `dev render playground --argument bodies=1000 --count 100000 --size 1920x1080 --frames 60 --again --release`, five times for each. The very first ones: the command of criterion 4 |
| 2 | met | Ten runs of 4,485 ticks give the same tables bit for bit, with 1 and 12 threads, with and without a picture. Every ordinary test run compares four | `a_recorded_game_is_the_same_ten_times` in `player/tests/again.rs` |
| 3 | met | The whole frame with a tick: 1.4 ms of CPU time (median), 2.7 to 2.9 ms (99th percentile), 2.2 / 3.0 ms on the GPU. Of 101,089 objects, 28,267 are drawn. In a window: 2.3 to 2.6 ms on the GPU | `dev render playground --argument bodies=1000 --count 100000 --size 1920x1080 --every 1 --pace 4 --frames 2000 --release` |
| 5 | met with two threads or more | 1.5 to 1.6 ms per tick with 100 characters and 359 awake boxes. With one thread 2.1 ms | `dev bench bodies` |
| 7 | met | From key to finished picture 17 ms (median) and 25 ms (99th percentile) with 60 ticks per second, 22 and 45 ms with 30. A turn of the mouse needs no tick | `dev play playground --away 1280x720 --rate 60 --taps`, and `player/tests/window.rs` |
| 8 | met | A recorded walk of 74 s finds all 14 coins: stairs, slopes, gaps, narrow doors, moving floors | `somebody_walks_through_the_whole_course` in `headless/tests/playground` |
| 9 | met | A million bodies: the game itself needs 1.4 s for a tick. The game next to it stays the same to the last bit. With 25,000 questions, sounds, effects and lines in each tick it needs 0.3 s, and 100,000 are refused with a reason | `player/tests/storms.rs` |
| 10 | met | Pictures again 0.54 s after the process was ended, in a window at the same place, with 100,000 objects. After a change of the code 2.2 s from saving, of that 1.8 s Cargo. The first change after a longer break took 3.5 s | `dev play playground --away 1920x1080 --watch --report <file>`, four ends and four changes |
| 13 | met | 14 MB resident. With 100,000 solid objects and 1,000 bodies 32 MB | `dev run playground --release`, `servers_contain_no_graphics` in `game-host/tests/no_graphics.rs` |
| 14 | met | 40 s, of that 9 s for compiling | `dev test engine --base HEAD` after a changed line in `walk.rs` |

**Different from the plan**

- **Rays carry a character** instead of moving balls, and its speed is set. 100 of them and 359 awake boxes stay within the budget, so Rapier stays ([D-0011](../decisions/0011-rapier-first.md)).
- **Marks and queued questions** worked for everything that `playground` needed ([D-0029](../decisions/0029-marks-instead-of-calls.md)). No call into the engine was added.
- **Tick rates:** physics makes 60 steps per second, and a game says whether it ticks 60, 30 or 20 times.
- **Our own way to the sound device.** The one of `kira` ends the program when a device disappears at a bad moment.
- **Two small crates of our own** replace what others asked for: `triple-buffer`, because the licence of the original (MPL-2.0) is not on our list, and an empty `rstar`, because the original brings a library with known vulnerabilities and Rapier never calls it ([D-0028](../decisions/0028-supporting-libraries.md)).
- `ab_glyph` draws the letters. `parley` can do far more than single lines need.
- More crates than suggested: `scenery` (where solid things stand, without graphics), `seat` (what the outside can ask a player program), `words`.

**Found on the way**

- **Preparing the shaders had stopped working** when the window began to open at once: the game compiled everything at the same time as the process that prepares it, and kept 70 MB more for as long as it ran. No test noticed, only the measurement for criterion 4. Now the game waits, and a test looks at it.
- **Once, a game with bodies stood still** in a test until its deadline. More than two million further steps did not show it again, so the cause is not proven. There is a guard against the most likely one (`engine/docs/physics.md`, "Watch these").

**Not done, and known**

- **A short play session only.** Focus, the mouse, full screen, sound from real speakers, a change of the sound device and gamepads are in the session.
- **One computer, one card,** as before.
- Figures glide. Text has no scripts that go from right to left or whose letters join. Lamps give no shadows.
- `build/` has 6.4 GB after a build from nothing, 1.3 GB more than in Phase 2. Expected were 1 to 2 GB.
- The memory of a game is above its budget. Half of what lies on the card is the unfinished picture with four samples for each pixel (75 MB). Two samples would save half of that (estimate), so the game would be far below its budget, and look worse. That is a choice for a setting, not for this phase.

## Good to know

- **Memory on DX12 is nearly used up.** The game of Phase 2 needs 237 to 246 MB, and a window adds its own pictures: 9 to 18 MB (estimate). So find about 15 MB already in 3.1, not at the end. Call `Memory::return_unused` once after the start, as `scenes::Session` does.
- `dev render` shows a game from above. As soon as a game has a camera, use that one.
- Figures are not animated yet. They glide, and that is fine here.
- Rapier 0.36 promises the same bits for any number of threads, and tests it (`thread_count_determinism.rs` in its source). Check it with our own scenes on the first day of 3.2, because criterion 2 depends on it. Its fastest setting (`simd8`) cannot be combined with equal results on different processors (`enhanced-determinism`). Write down what each costs, because Phase 4 may need the second one.

## Not in this phase

Multiplayer, joints, vehicles, ragdolls, animation, interface elements beyond lines of text, menus, choosing keys, music, files with sounds, models of authors, terrain, water, navigation, screens with HDR, windows on Linux and macOS. Do not prepare for them beyond what this page says.

## Working rules

- **The desktop belongs to the user.** Automated tests use windows outside every monitor that never take the focus, or none at all, and never play a sound. Input comes from files and never goes through the operating system.
- **[The session with a person](phase-3-session.md)** is the only exception. Agree on a time, say what will happen and how to end it, and keep it under ten minutes. The program ends by itself when the time is over.
- **Storage.** Expect `build/` to grow by 1 to 2 GB (estimate).
- **Measurements** need a quiet computer. Say how fast frames follow each other.
- **You decide:** crate borders, marks, limits, the course of criterion 8, tick rates. **Ask first:** anything that contradicts an accepted decision, a new permission for the process of a game, a second physics library, and the time of the session.

## Report at the end

1. A section "Result" on this page: each criterion with number, command and verdict. Missed ones are named first.
2. New numbers in [evidence](../evidence.md), D-0006 and D-0011 confirmed or changed, answered [open questions](../open-questions.md) removed.
3. `STATUS.md` of the changed repositories, [status](../status.md) set to the next phase.
4. `dev verify`, then `dev lock write`.
5. A specification for Phase 4 in the same form.
