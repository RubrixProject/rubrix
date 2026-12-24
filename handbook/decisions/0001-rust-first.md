# D-0001: Rust for the product, Python for the workspace tool

**Status:** accepted. **Applies to:** all repositories.

**Decision.** Everything we ship is written in stable Rust with a pinned toolchain. Exceptions: small TypeScript parts of the website, the Blender add-on (Python, required by Blender), shaders (WGSL), and the `dev` tool (Python, D-0023).

**Why.** Hostile games and strangers' files are the normal input of this product, so memory safety is a feature. One language also lets code move between engine, tools and servers.

**Rejected.** A C++ core: more libraries to choose from, but every parser and every interface becomes a security risk.

**Reconsider when.** Never for the core. Creators may get another language next to Rust (see [not chosen](../not-chosen.md#postponed)).
