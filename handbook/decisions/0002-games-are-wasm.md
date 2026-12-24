# D-0002: Games are portable WebAssembly modules

**Status:** accepted. **Evidence:** [measured](../evidence.md#sandboxed-game-code). **Applies to:** contracts, sdk, engine.

**Decision.** A game's code is a core WebAssembly module with 128-bit SIMD. It talks to the engine through a small, versioned interface of our own.

**Why.** The format is standardised, runs on any processor, and can be sandboxed. A complete game tick costs 1.15 times native code, 1.25 times with interruption checks. That is about twice as fast as Luau with native code generation on the same rules.

**Rejected.**
- *The component model:* it hides a game's memory from the host, so every table would be copied value by value.
- *Native libraries:* no sandbox, no portability.
- *WebAssembly threads:* second-class support in Wasmtime, without security fixes for older releases.

**Reconsider when.** Components can lend memory to the host without copying.
