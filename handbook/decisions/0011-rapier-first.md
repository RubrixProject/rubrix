# D-0011: Rapier for physics, Jolt as the named replacement

**Status:** accepted, confirmed in Phase 3. **Evidence:** [measured](../evidence.md#the-first-playable-game-phase-3), before that [with a prototype](../evidence.md#physics). **Applies to:** engine. **Details:** `engine/docs/physics.md`.

**Decision.** Rapier 0.36 behind a narrow interface that no other code bypasses.

**Why**
- Hostile games feed it data, and it is written in Rust.
- It builds with `cargo` alone.
- A game can carry its own copy inside its module (1.3 times native cost). That keeps its physics unchanged for years.

**What it costs.** It was the slowest of three. Jolt was 1.7 to 1.9 times faster in the tested scenes, Box3D 2 to 3 times. Sphere casts are the weak point: 100 characters with 6 casts each cost about 3.2 ms per step. So our characters use rays, and 100 of them with 359 awake boxes take 1.5 ms per step, a tenth of a tick at 60 per second.

**Rejected for now.** Box3D: fastest, but alpha. Jolt: C++, and its Rust bindings are from 2024, so we would write our own.

**Reconsider when.** Physics takes more than a third of the tick in a real game. Then use Jolt.
