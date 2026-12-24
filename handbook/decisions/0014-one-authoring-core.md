# D-0014: One authoring core for Studio, command line and AI tools

**Status:** accepted. **Evidence:** [the same project bytes through library, CLI and MCP](../phases/phase-5.md#result). **Applies to:** studio, contracts. **Details:** `studio/docs/design.md`.

**Decision.** Every edit is a named operation: checked, logged, undoable, groupable. Studio, the command line, AI tools (through MCP) and the Blender add-on send the same operations to the same library. Projects are text files.

**Why.** Everything a person can do is then scriptable and testable without a window. An AI change arrives as one transaction with a readable difference, and can be undone as one.

**Limits for AI tools.** Local by default. Reading, editing, importing files, running, network access and publishing are separate permissions. Publishing always asks a person.

**Confirmed in Phase 5.** The typed operation enum drives validation and schema discovery. Read-only inspection and execution use the same Rust router from the terminal and over stdio. [D-0032](0032-authoring.md) covers storage and undo.

**Rejected.** An editor with an automation interface added later: Roblox, Unreal and Unity all need the running editor for that.
