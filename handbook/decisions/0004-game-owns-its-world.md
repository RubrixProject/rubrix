# D-0004: The game owns its world

**Status:** accepted. **Evidence:** [measured](../evidence.md#memory-designs). **Applies to:** contracts, sdk, engine. **Details:** `engine/docs/runtime.md`.

**Decision.** All game state lives in the game module's own memory. The engine writes inputs into an inbox before a tick, calls the game once, and then reads tables and a list of commands. It checks every value before using it.

**Why**
- **Safe:** only safe Rust functions are needed.
- **Fast:** 2.84 ms for a complete tick with 20,000 units, against 2.76 ms for shared memory. The difference is noise.
- **Recoverable:** with one owner, one copy of the memory is the whole state. When a game fails halfway, the engine drops its commands and restores that copy.

**Rejected**
- *Engine memory mapped into the game* (recommended by the first report): an ordinary slice copy into a read-only page killed the host process on both tested Wasmtime versions, and Wasmtime's documentation forbids it.
- *One engine call per value:* twice as slow for a complete tick.
- *Copying for every system:* works, but adds complexity without a gain.

**Allowed variations.** A copy of the memory after every tick, for rollback. Input copies for worker instances.

**Reconsider when.** A real game spends more than a tenth of its tick on moving data across the border.
