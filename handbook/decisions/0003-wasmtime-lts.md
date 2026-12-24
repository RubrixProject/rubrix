# D-0003: Wasmtime's long-term release, through its safe API only

**Status:** accepted. **Evidence:** documented and [measured](../evidence.md#sandboxed-game-code). **Applies to:** engine.

**Decision.** Wasmtime 48.0.x, at least 48.0.12, with the Cranelift compiler. Only safe functions touch a game's memory: `Memory::data` and `data_mut` between calls.

**Rules that follow**
- **The key of the machine-code cache contains the full version** of Wasmtime, our engine build, the compiler settings and the processor features. By default Wasmtime only compares the major version, so code from 48.0.11 would still load in 48.0.12 and a security fix would not take effect.
- **Machine code is loaded only from the local cache.** Loading prepared bytes can execute anything.
- **Table addresses are read again after every tick**, because growing memory can move it.
- **Host functions never call back into the game.**
- Memory growth is capped for each game.
- Security releases are adopted at once, everything else in the monthly window (D-0026).

**Why.** The long-term release gets security fixes for 24 months. It performed within 8 percent of version 52 and behaved the same in every safety test. In December 2026 Wasmtime fixed two critical holes and one high-severity one within two weeks, so quick updates matter, and so does a second barrier (D-0006).

**Rejected.** V8: larger, C++, hard to embed in small servers.

**Reconsider when.** Several sandbox escapes happen within a year.

**Held in reserve.** Winch, the fast baseline compiler. See [not chosen](../not-chosen.md#postponed).
