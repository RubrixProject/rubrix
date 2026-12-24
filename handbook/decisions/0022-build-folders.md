# D-0022: One build folder per checkout, shared by its repositories

**Status:** accepted. **Evidence:** [measured](../evidence.md#building-this-project). **Applies to:** all Rust repositories. **Details:** [build and storage](../engineering/build-and-storage.md).

**Decision.** All repositories of one checkout build into `build/cargo`. A second checkout (`tasks/<name>/`) always has its own.

**Why shared.** Outside dependencies are compiled once for all repositories, if version, features and profile match.

**Why never between checkouts.** With two checkouts of one repository in the same folder, Cargo 1.100 said "up to date" and ran the program built from the other checkout. That is a silent wrong result.

**Cost.** Two builds with the same profile in one checkout wait for each other. For long parallel work, use a task checkout.

**Rejected.** A folder per repository: wasteful. `sccache`: a second cache to store and explain, without a gain while one folder is shared.

**Reconsider when.** Cargo stabilises fine-grained locking or a cache shared between workspaces. Both are in development.
