# D-0020: Several repositories with `contracts` at the bottom

**Status:** accepted. **Applies to:** all repositories. **Details:** [repositories](../repositories.md).

**Decision.** Repositories are split where licence, audience, trust or release rhythm differ, not by subsystem. Today: `workspace`, `contracts`, `sdk`, `engine`, and the private `archive`. Others are created when their work starts.

**Why this split**
- `contracts` depends on nothing. An interface change happens in one visible place, and the AGPL hub can use it without mixing licences.
- `sdk` is what game authors depend on. It must never pull in the engine.
- `engine` keeps runtime, physics, renderer, networking, player and server together, because they change together. Crates are the borders inside.
- `workspace` holds what belongs to no single repository.

**Rejected.** *One repository:* simplest for changes, but it mixes licences, and outside contributors would have to take everything. *One repository per subsystem:* every feature would become four coordinated commits.

**Split again when** a part gets its own users and releases, for example the renderer as a stand-alone library. Until then it can be published as a crate from `engine`.
