# D-0026: Few dependencies, exact versions, updated together

**Status:** accepted. **Applies to:** all Rust repositories.

**Decision**
- `workspace/deps.toml` holds one approved version for each direct dependency. Adding one is a visible decision with a reason.
- Versions are exact. `Cargo.lock` is committed.
- Updates happen in one window a month for all repositories, with image, replay and performance tests. Security fixes happen at once.
- Cargo ignores versions younger than seven days, unless told otherwise for an urgent fix.
- Licences are checked against a list in `deps.toml`.
- `dev deps --advisories` compares every locked version with the public list of known vulnerabilities (OSV, which contains RustSec and GitHub's entries). `dev verify` does the same. Run it at the start of a session that touches dependencies, and in every update window.
- Libraries that shape our architecture (wgpu, Rapier, audio, storage, the operating-system sandbox) sit behind an interface of ours.

**Why.** wgpu, egui and Rapier break something in most releases. Unplanned updates would interrupt work constantly, and different versions compile and store everything twice.

**Why not `cargo-deny`.** It would be one more program to install and update. Licences and versions are checked by `dev` already, and the comparison is 80 lines. The list is downloaded as a whole, so nobody learns what we use.
