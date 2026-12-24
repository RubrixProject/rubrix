# Phase 1: sandboxed game runtime

**State:** finished on 22 December 2026. All 11 criteria are met, see [Result](#result). **Repositories:** `contracts`, `sdk`, `engine`.

You can start with this page alone. It is written for somebody who knows Rust and has never heard of the project.

## In one paragraph

We are building an open platform for games. Games come from strangers, so their code runs as a WebAssembly module inside a restricted process. This phase builds that foundation without graphics, physics or network: a small game written with our SDK is compiled to a module, runs at a fixed rate, and the engine reads its state. When the game hangs, crashes, or lies about its data, only that game is affected, and it continues from its last checkpoint.

**Why this comes first.** Every later part depends on the interface between game and engine, and safety cannot be added afterwards. It needs no special hardware.

## Read before you start

| Page | Why |
|---|---|
| `engine/docs/runtime.md` | How a tick works, and what Wasmtime allows |
| `contracts/docs/game-interface.md` | What the interface must do. You write its version 0 |
| `sdk/docs/design.md` | What game authors should see |
| `engine/docs/player-process.md`, the parts on Windows and supervision | The restricted process |
| [Rust code](../engineering/rust.md), [testing](../engineering/testing.md), [security](../engineering/security.md) | Rules, one page each |
| Decisions D-0002 to D-0008 and D-0027 | The reasons |

Earlier prototype work informed this design. It is not a build dependency.

## What must exist at the end

1. **Game interface, version 0** in `contracts`: a short specification, the Rust types for both sides, and tests that notice every accidental change of layout.
2. **SDK** in `sdk`: typed tables, a game trait, reading the inbox, sending commands. No game author writes `unsafe`.
3. **Runtime** in `engine`: checks, compiles, caches, runs, checkpoints, restores and reloads a module.
4. **Restricted processes** in `engine`: one compiles, one runs the game, both without files, network or other programs. A supervisor starts and watches them.
5. **Three test games:** `counter` (smallest possible), `arena` (realistic load), and a set of hostile modules.
6. **Two commands:** `dev run` and `dev bench`.

## Technical requirements

### Interface between game and engine

- The engine can read interface version and table descriptions **without running the module**, for example from a custom section. Hub and tools need that later.
- The game exports a few functions: start, tick, optional migration, and one that reserves space for the inbox. It imports only a log function and a panic message. No WASI.
- Time, random seed and inputs come from the inbox. The same inputs always give the same result.
- Tables are columns with a field number, a type and an address. Rows have ids with a generation.
- Commands are a list of records with type and length. This phase needs only two or three simple ones, to prove the path.
- Everything is little-endian with fixed layout. No pointers beyond 32-bit offsets.

### Runtime

- Wasmtime 48.0.x, at least 48.0.12, without default features. Needed: `cranelift`, `runtime`, `parallel-compilation`, `std`. Check for a newer 48.0.x first.
- Only safe functions touch game memory. **One** place may use `unsafe`: loading machine code from the local cache.
- Before using anything, check addresses, lengths, alignment, overflow, row counts and command contents. Reject numbers that are not finite where a position is expected.
- Read table addresses again after every tick.
- WebAssembly threads and relaxed SIMD are off. Memory growth, stack, module size and log volume are limited.
- The cache key contains module hash, full Wasmtime version, engine build, compiler settings and processor features (D-0003).
- Development builds use interruption checks and name the line of an endless loop. Release builds have none (D-0007).
- A mode without a separate process exists for unit tests and measurements, on every operating system.

### Processes

- The supervisor is a library. Launcher and server will use it later, so it knows nothing about windows or logins.
- On Windows: an AppContainer without capabilities plus a job object that limits memory and forbids child processes. One permanent profile per game. Test profiles are removed after the tests.
- The game process receives module, inputs and checkpoints through handles or pipes from the supervisor. It never opens a file.
- An AppContainer may only start programs it is allowed to read. Grant that on a folder below `build/`, never anywhere else.
- Two deadlines, for start and for a tick, both adjustable. When one passes, the whole job ends and the game restarts from its last checkpoint. After several failures in a row the supervisor gives up and says so.
- Other systems: the same interface, which refuses to run untrusted games. An explicit development switch allows it without a sandbox.

### State

- **Same code:** a checkpoint is a copy of the module's memory, plus what the engine holds for it.
- **Changed code:** tables move by field number, new fields get defaults, `migrate` handles special cases (D-0027). State outside tables starts fresh, and the documentation says so.

## Order of work

Each package ends with working, tested code and a commit. Do not start the next one with failing checks.

| Package | Content | Finished when |
|---|---|---|
| **1.1 Thin path** | First crates in all three repositories. `counter` compiles to a module, the runtime loads it, ticks it, and reads one table | The value read by the engine is right, and a module with a wrong version or broken description is refused with a clear message |
| **1.2 Complete tick** | Inbox, commands, checks, row ids, macros. `arena` runs native and sandboxed. `dev bench` | Both builds give identical results. Speed is recorded |
| **1.3 State** | Checkpoint, restore, reload with unchanged and changed tables | Criteria 5 and 6 |
| **1.4 Processes** | Sandbox, supervisor, compile process, cache, deadlines, hostile modules. `dev run` | Criteria 3, 4 and 7 |
| **1.5 Finish** | Specification text, measurements, documentation, revisions recorded | All criteria |

Package 1.4 can be worked on next to 1.3 in a second checkout once 1.2 is merged. It is the part with the most unknowns.

## Suggested crates

Change names or borders if you find something better, and say why in the commit.

| Repository | Crate | Content |
|---|---|---|
| `contracts` | `game-interface` | Types, constants, layout tests. No dependencies except `bytemuck`. `no_std` |
| `sdk` | `sdk`, `sdk-macros` | Tables, game trait, exports, `#[table]` |
| `sdk` | `samples/counter`, `samples/arena` | Test games |
| `engine` | `runtime` | Wasmtime, checks, tick, checkpoint, reload |
| `engine` | `sandbox` | Restricted process per operating system |
| `engine` | `supervisor` | Starting, watching, restarting, talking to the game process |
| `engine` | `game-host` | The program that runs inside the sandbox |

- Mark crates that also compile to WebAssembly with `[package.metadata.dev] targets = ["wasm32-unknown-unknown"]`. `dev check` and `dev build` then cover both.
- Engine tests need compiled sample games. Build them from the test itself (run `cargo build --release --target wasm32-unknown-unknown` in `../sdk` once per test run), not from a build script. Cargo would wait for itself there.
- Expected outside dependencies: `wasmtime`, `bytemuck`, `blake3`, `windows-sys`, `serde` and `serde_json` for reports, `syn` and `quote` for macros, `wat` for tests. Each goes into `workspace/deps.toml` first (D-0026).

## Hostile modules

Each of these must end in a clear error for that game. A second, healthy game must keep ticking during the whole test.

1. Endless loop in start, in tick, and in migration
2. Growing memory without end
3. Endless recursion
4. A trap in the middle of a tick, after half of the changes
5. Table addresses outside memory, overflowing, misaligned, overlapping, or with four billion rows
6. Unknown, truncated and oversized commands
7. Positions that are infinite or not a number
8. A wrong interface version, a missing export, an unexpected import
9. A damaged and an enormous module
10. Flooding the log
11. A game process that ends, crashes, stops answering, or sends garbage to the supervisor
12. A manipulated file in the machine-code cache

Write some of them as WebAssembly text, because the SDK will not let you do these things.

## Criteria

All on the reference PC. Record how each was shown.

| No. | Criterion |
|---|---|
| 1 | `arena` with 5,000 units, sandboxed and without interruption checks, takes at most 1.3 times the native time (prototype: 1.15) |
| 2 | `runtime` contains `unsafe` in one place only, and it is explained |
| 3 | All hostile cases end as described. Supervisor and healthy game are unaffected |
| 4 | Inside the game process, reading a user file, connecting, starting a program and reading the clipboard fail. The same probes succeed without the sandbox, which proves that they test something |
| 5 | After its process is ended, a game continues from the last checkpoint. With the same inputs, the next 600 ticks are bit for bit those of an uninterrupted run |
| 6 | Reload keeps state with unchanged tables, and with a field added, removed, reordered or changed in type, as documented. From saving a source file to the running game: 3 s |
| 7 | Loading from the cache takes at most 5 ms for `arena` (prototype: 0.5). An entry is refused when any part of its key differs |
| 8 | The game process with `counter` stays under 20 MB resident, using cached code |
| 9 | A checkpoint of 6 MB takes at most 1 ms, restoring at most 5 ms |
| 10 | Changing a type in `game-interface` without a version change makes a test fail. Shown once by trying |
| 11 | After a one-line change in `runtime`, `dev test engine` finishes in under a minute |

If criterion 1 fails, look at the movement loop first: separate columns for x, y and z vectorise, `xyz` structs did not. If 6 cannot be met, record where the time goes.

## Result

Measured on 22 December 2026 on the reference PC (i5-12400F, Windows 11), release build unless stated otherwise. **No criterion was missed.** What is missing around them is listed below the table.

| No. | Verdict | Number | Shown by |
|---|---|---|---|
| 1 | met | 1.15 times native: 0.63 against 0.55 ms. With 20,000 units 1.17 times. Same result bit for bit | `dev bench "arena 5000"`, `crates/headless/tests/same_result.rs` |
| 2 | met | One place, `runtime/src/cache.rs`, for loading machine code | Search for `unsafe` in `runtime` |
| 3 | met | About 60 kinds of misbehaviour in all 12 groups. A healthy game ticked next to them, longest tick 15 ms on a processor under full load | `runtime/tests/hostile.rs` and `cache.rs`, `supervisor/tests/hostile_process.rs`, `game-host/tests/supervised.rs` |
| 4 | met | Inside: file, folder, writing, program, internet and clipboard are denied, a connection to the same computer never arrives. Outside: all of them work | `sandbox/tests/restricted.rs` |
| 5 | met | Ended three times from outside. The 600 ticks after the last time are identical to an uninterrupted run | `a_killed_game_continues_bit_for_bit` in `supervised.rs` |
| 6 | met | All kinds of change as documented. From saving to the running game 1.3 s, of that 1.2 s Cargo and 0.1 s ours. With `--release` 1.4 s | `runtime/tests/state.rs`, `dev run arena --watch` (six saves) |
| 7 | met | 0.18 ms. Another module, engine, Wasmtime, setting or processor, and any changed byte, is refused with its name | `dev bench code`, `runtime/tests/cache.rs` |
| 8 | met | 7.9 MB resident, 3.7 MB private | `dev bench process` |
| 9 | met | 7.7 MB: 0.26 ms to save, 1.3 ms to restore | `dev bench checkpoint` |
| 10 | met | Two fields swapped, and `u32` changed to `i32`: both make the test `layout` fail and name the field | Tried once and undone |
| 11 | met | 15.7 s with compiling | `dev test engine` after adding a line to `tables.rs` |

**Different from the plan**

- `unsafe` also exists in the crate `sandbox`, for calls to Windows. Criterion 2 speaks of `runtime` only.
- The compile process has the identity of its game, not one of its own. Otherwise a game that takes over the compiler could reach into the compiling of another game.
- Any new code moves tables, even if no table changed, because the memory of new code can look different (D-0027).
- Results may contain a NaN with other bits on another kind of processor. Preventing it costs 55 percent of the speed, so we did not (`engine/docs/runtime.md`).
- `counter` is a module of 38 KB, not of a few. Most of it is Rust's standard library.

**Not done, and known**

- No sandbox on Linux and macOS. Untrusted games are refused there. The code for other systems was compiled and tested on Windows only, never run elsewhere.
- One computer, one processor. Nothing shows yet that different processors compute the same.
- Bodies, queries and saves in files have no engine part behind them. The interface has room for them.
- All hostile tests are our own ideas. An outside review before open uploads stays necessary.

## Not in this phase

Graphics, windows, sound, physics, networking, packages, signatures, hub, Studio, Luau, ECS integration, worker instances, Winch, Linux and macOS sandboxes, a frozen interface. Do not prepare for them beyond what this page says.

## Working rules

- **Without a window.** Every test runs in the background. Crashing test programs must not open dialogs (`dev test` takes care of that).
- **Storage.** Wasmtime is the largest dependency so far. Expect 1 to 2 GB in `build/` (estimate). Use one version and one feature set in all repositories. Look at `dev disk` after package 1.1 and at the end. Above 4 GB, find out why.
- **Speed measurements** need a quiet computer: no other build, release profile, medians of several runs ([performance](../engineering/performance.md)).
- **Interfaces.** Until 1.5 the interface may change daily. Commit `contracts` first, then `sdk`, then `engine`.
- **You decide:** encodings, names, crate borders, test tools, limits. **Ask first:** anything that contradicts an accepted decision, a new permission for the game process, or a dependency with an unusual licence.

## Report at the end

1. A section "Result" on this page: each criterion with number, command and verdict. Missed ones are named first.
2. New numbers in [evidence](../evidence.md), D-0027 accepted or changed, answered [open questions](../open-questions.md) removed.
3. `STATUS.md` in the three repositories, [status](../status.md) set to the next phase.
4. `dev verify`, then `dev lock write`.
5. A specification for Phase 2 in the same form, if nobody has written it yet.
