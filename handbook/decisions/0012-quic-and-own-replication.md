# D-0012: quinn for transport, our own replication, the server decides

**Status:** accepted, confirmed for Windows loopback in [Phase 4](../phases/phase-4.md#result). **Evidence:** [measured](../evidence.md#multiplayer-phase-4). **Applies to:** contracts, engine. **Details:** `engine/docs/networking.md`.

**Decision.** QUIC through `quinn`. Tables marked `replicated` are sent by our own code: rows near the player, only what changed. The server is always right, and clients predict their own character.

**Why.** QUIC brings encryption, streams and datagrams. It cost 0.07 to 0.40 percent of a core per player. Creators mark a table and never write packets.

**Rejected.** `lightyear` and `bevy_replicon`: tied to Bevy worlds, while our state lives in a sandboxed module. A raw UDP protocol: we would rebuild encryption and flow control.

**Hosting.** A player can run the same room program as an independent host and join through the same authenticated transport. This avoids separate simulation and privilege rules for a host player. Discovery, game transfer, accounts and provisioning are separate from the protocol. A future host needs no change to the portable game.

**Reconsider when.** Packet handling dominates server CPU after rooms share one endpoint.
