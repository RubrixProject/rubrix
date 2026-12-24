# D-0007: A runaway game is stopped by ending its process

**Status:** accepted. **Evidence:** [measured](../evidence.md#sandboxed-game-code). **Applies to:** engine.

**Decision.** A watchdog outside the game process ends it when a tick does not return in time, and restarts it from the last checkpoint. Released games are compiled without interruption checks. Development builds compile them in, so an endless loop ends with an error that names the line.

**Why.** Interruption checks cost 5 to 38 percent on ordinary code and up to 3.4 times on tight loops.

**Exception.** Checks are required wherever several untrusted games share a process. We avoid that (D-0006).

**Reconsider when.** Wasmtime offers cheaper checks.
