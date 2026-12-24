# D-0032: Canonical scene records and reversible changes

**Status:** accepted for version 0. **Evidence:** [Phase 5 measurements](../evidence.md#headless-authoring-phase-5). Follows [D-0014](0014-one-authoring-core.md).

**Decision.** A project has one sorted, versioned JSON source document with numeric 64-bit ids written as decimal strings. The project owns scenes, reusable hierarchies, asset metadata and shared materials. Instances refer to template objects by id. Authored source assets live alongside it. History, imported bytes and flattened levels live in an ignored cache.

A transaction retains the first old value of every touched id and the allocator state. Validate the tentative result, retain changed pairs and publish the source after the history. A revision check under a writer lock rejects stale saves. Graphics and physics consume the same flattened transforms. Only the engine reads the packed asset layout. No editor data structure or source path is required in a game.

**Why.** Stable keys make references and differences legible. JSON numbers alone cannot carry every id through JavaScript. One source file gives an atomic publication boundary across scenes and materials. Content-addressed binary levels avoid hierarchy work and foreign formats at play time. CLI and MCP operations share the same Rust dispatcher. The stdio client chooses the project and rights when it starts the server.

**Alternatives.** Copying all objects per undo step scales with world size. Separate files per object increase the cost of atomic publication and checkout. A binary source is difficult to review. A full catalogue of tools in every AI turn is unnecessary when three MCP tools expose the live schemas.

**Trade-off.** A source save still serialises every record. Structural edits revalidate the graph. Small edits in memory validate affected subtrees. Scene transforms compose position, orientation and scale without shear. The compiled cache is disposable and tied to the current build.

**Reconsider when** concurrent authors need independent scene merges, saving dominates interaction, or nonuniform scaling needs exact affine shear. For Phase 6 keep input gestures transient and commit on release.
