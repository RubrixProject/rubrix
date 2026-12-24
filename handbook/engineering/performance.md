# Performance

Budgets are in [targets](../targets.md), results so far in [evidence](../evidence.md).

**The rules of measuring**

1. **Ask one question.** "Is a complete tick faster?" beats "is this loop faster?". Small loops misled us repeatedly: storage that looked twice as fast gained 13 to 32 percent in a complete game.
2. **Optimised build, quiet computer.** No other build or test at the same time. If another session is working, wait or say so in the result.
3. **Compare like with like:** same work, same data layout, same settings, same graphics interface. Most wrong conclusions of the first research pass came from breaking this rule.
4. **Several runs.** Report the median and the 99th percentile. Differences below 10 percent are noise on the reference PC.
5. **Do real work.** Check that both variants produce the same result, and that the compiler did not remove the work.
6. **Write down** command, revision, hardware, settings. Mark estimates as estimates.
7. **For pictures, say how fast frames follow each other** (`dev render --pace 8`). Card and processor lower their clock when they have little to do. The same frame took 2.2 ms as fast as possible and 3.7 ms at 125 pictures per second.
8. **Memory of a process that draws:** wait 8 seconds, because drivers give back uploads late. Look at the very first session and at later ones (`--again`), several times each. The first one needs about 5 MB more, and sessions of the same kind differ by as much. Compare two versions in turns, not one after the other.

**Before optimising,** find out where the time goes. Use timings built into the engine first, then Tracy. For graphics, use timestamps on the card, because CPU time says little.

**What to watch**

| Area | Number |
|---|---|
| Simulation | Tick time, median and 99th percentile, by phase |
| Rendering | CPU per frame, GPU per pass, triangles, objects drawn |
| Memory | Resident, private and graphics memory. Windows counts graphics memory as private too |
| Network | Bytes per player and second, server CPU per player |
| Start | Process start to first frame, also the very first time |
| Building | Edit to running program, size of `build/` |

**Regressions.** `dev bench` runs fixed scenarios and compares them with `engine/measurements/bench.json`. It takes about half a minute and checks first whether the computer is quiet. If something got more than 10 percent worse, everything runs a second time. If it stays worse, the command ends with code 1. Explain or correct it before the phase ends. `dev bench --record` stores new results, in the commit that caused them.

Before you search for the cause, measure the old revision again: in a checkout of its own (`dev task new`), in turns with the new one. At the end of Phase 2, two numbers were 14 and 29 percent worse, and the old code had become just as slow. The computer was the cause.

    dev bench                      everything
    dev bench "arena 5000"         only scenarios whose name contains this

The scenarios are in `engine/crates/headless/src/bin/bench/`. Each runs in five rounds, variants take turns, and the median of the rounds counts.

**Pictures.** `dev render <scene or game> --release` measures frames, memory and the time to the first picture. `dev graphics-check` does it on computers that are not ours. Neither compares with stored numbers yet.

**Allocation.** Per-tick and per-frame code should not allocate after start-up. Count it with a counting allocator in tests rather than by reading code.
