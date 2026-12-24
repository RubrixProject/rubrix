# D-0006: One restricted operating-system process per game

**Status:** accepted. **Evidence:** [measured](../evidence.md#process-sandbox). **Applies to:** engine, launcher. **Details:** `engine/docs/player-process.md`.

**Decision.** Every game runs in its own process without access to files, network, other programs or the clipboard. A small trusted program starts it, relays its network traffic and restarts it. Compiling happens in another restricted process.

**Why.** WebAssembly is the first wall, the process is the second. A hole in Wasmtime or a graphics driver then gains nothing beyond that one game. It costs 7 MB for a server with 5,000 units.

**On Windows:** an AppContainer without capabilities plus a job object. Each game keeps a permanent profile, because the graphics driver stores its shader cache there. Without it every start takes 0.1 to 0.3 s longer.

**On Linux:** namespaces, seccomp and Landlock are planned and untested.

**Rejected.** Several untrusted games in one process: cheaper, but one escape reaches all of them. Virtual machines (Firecracker): too heavy for small hosts and useless on players' computers.

**Shown since.** Window, pictures, sound device, and the whole renderer run in the restricted process ([Phase 3](../phases/phase-3.md#result)). It is one process for game, physics, pictures and sound, and it is back 0.5 s after its end.

**Not proven yet.** Keyboard focus, holding the mouse, full screen, and Intel or NVIDIA drivers inside the sandbox ([open questions](../open-questions.md#not-tested)).

**Reconsider when.** One of these fails. Then the renderer moves into a process of its own.
