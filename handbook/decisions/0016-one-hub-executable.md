# D-0016: The hub is one program that anyone can host

**Status:** accepted, details provisional. **Evidence:** [measured](../evidence.md#hub-storage). **Applies to:** hub, launcher. **Details:** [hub design](../planned/hub.md).

**Decision.** One executable with `axum`, SQLite and a folder or S3 storage. Website, launcher, command line and other sites use the same public API. We run the same program we publish.

**Why.** Independence is only real if hosting is easy. SQLite handled 5,700 write transactions per second here, far above what a young catalogue needs.

**Rejected.** PostgreSQL, FoundationDB, NATS, Kubernetes and a compile farm from the first report: each one is another service for every independent host.

**Reconsider when.** More than one hub machine is needed, or writes stay above 1,000 per second. Then PostgreSQL.
