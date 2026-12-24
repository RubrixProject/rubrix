# D-0037 · Independent clones and integration

**Status** Accepted for the developer preview. Extends D-0020 and D-0021, replaces the private-only CI choice of D-0024.

**Decision.** Publish workspace once as rubrix, cloned into a folder called workspace for integrated development. Keep separate repository histories. A component's dependency lock names only its required source checkouts by full commit. A small standard-library helper materialises missing sources as siblings. Cargo continues to use path plus version and a locked registry graph. An explicit local choice keeps editable siblings untouched. The integration lock is a tested set, never a set of floating branches.

**Why.** Engine tests and native comparison programs actually read SDK samples and build their Wasm. Git package dependencies alone would not satisfy those paths. No registry account is needed. A second clone of the same upstream under a different Cargo source identity would also break type identity. A fresh directory allows independent experiments.

**Trade-offs.** The helper needs Python and Git on contributor machines. The security boundary is reviewed source or an isolated, unprivileged CI job. Only selected repository metadata can change in a proposal. A separate integrated test checks compatibility before the main lock can advance. Branches keep working offline once fetched. Use a past workspace tag to restore a release.

**Rejected.** Moving dependency heads in ordinary builds, automatic merges for sensitive work, personal CI tokens and combined histories. Reconsider if all needed crates and test fixtures have independent releases.
