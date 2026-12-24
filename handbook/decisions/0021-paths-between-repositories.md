# D-0021: Repositories use each other through relative paths, with a recorded set of revisions

**Status:** accepted, extended by [D-0037](0037-public-workspace.md). **Applies to:** all Rust repositories.

**Decision**
- A repository names a crate of another one in its root `Cargo.toml` with path and version: `x = { path = "../contracts/crates/x", version = "0.1.0" }`.
- `workspace.toml` lists which repository may use which. `dev deps` enforces it.
- `workspace.lock` records revisions that work together. `dev task new <name> --at-lock` restores them into a separate checkout.

**Why.** Editing contracts, SDK and engine together works at once, offline, without publishing or pushing. The version is ignored locally and used when crates are published, so nothing has to change on release day.

**Rejected**
- *Git dependencies with local overrides:* `Cargo.lock` then differs between a full workspace and a single repository, and a network is needed.
- *Submodules:* detached heads and forgotten updates, worst of all with several agents.
- *One Cargo workspace above all repositories:* Cargo does not allow nested workspaces, so single repositories could no longer be built.

**Cost.** One repository alone does not build. `dev bootstrap` fetches the others next to it.

**Reconsider when.** `contracts` and `sdk` are published and outsiders work on the engine alone.
