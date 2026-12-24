# D-0005: Native code never travels

**Status:** accepted. **Evidence:** [measured](../evidence.md#compiling-and-loading). **Applies to:** engine, launcher, hub.

**Decision.** Packages contain portable modules only. The player's computer or the game server compiles them locally, in a restricted process, and caches the result. Phase 1 to 8 use Cranelift alone.

**Why.** A large module (2.2 MB) compiles in 0.3 to 0.9 s and is a third of the download size of machine code. Independent hubs and offline play work without a compile farm, and a Wasmtime security fix never requires recompiling a catalogue. Above all, nobody has to trust machine code from a stranger.

**Rejected.** Machine code compiled by our servers (recommended by the first report): saves at most 1.7 s per game version on a cheap computer, and fails offline and for independent hosts.

**Reconsider when.** Cheap computers wait more than a second after the download. Then start on Winch and switch to optimised code while playing, before thinking about servers again.
