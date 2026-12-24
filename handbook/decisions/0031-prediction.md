# D-0031: Predict from visible rows

**Status:** accepted. **Evidence:** the recorded Phase 3 course in two sandboxed processes, see [Phase 4](../phases/phase-4.md).

**Decision.** Reuse the module, its table migration layout and the character controller. Put the visible tables and previous buttons back into the client instance, rewind the local capsule and moving floors, replay pending input, then ease the position difference over several pictures. The server alone decides game results. Only the local character comes from prediction. Other characters and loose objects come from the server.

**Why.** The controller knows about stairs, but the game chooses speed and jump rules. Games can reuse their tick or select the movement part in `predict` when a full tick would need private rows. Replaying a request must never send it again.

**Rejected.** Another movement model in the client would drift from the game. Sending memory would disclose private state. Rebuilding the whole physics world on each correction would repeat work for scenery and resting objects.

**Reconsider when** corrections exceed the budget in games with moving platforms, vehicles or many interacting bodies.
