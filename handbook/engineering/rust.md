# Rust code

What we expect beyond ordinary good Rust. Formatting and lints are automatic (`dev fmt`, `dev check`), so they are not discussed here.

**Toolchain.** One pinned stable version for all repositories, in `workspace.toml`. No nightly features. Upgrading is its own change: edit the number, run `dev bootstrap --install`, then `dev verify`.

**Dependencies.** Follow D-0026. Before adding one: could fifty lines of our own do it? Is it maintained? What does it pull in (`cargo tree`)? Turn off default features you do not need, because every feature is compiled in every checkout.

**Crates.** A crate has one job that fits in one sentence at the top of `lib.rs`. Start with fewer and larger crates. Split one when it has a second user, a different compile target, or slows down rebuilding. Everything is private until another crate needs it. Crates below another repository's `Cargo.toml` path are public interfaces: treat them that way.

**Errors**
- Libraries return an error type that says what failed and with which input. Programs turn it into a message with a next step.
- Anything a game, file, network or user can cause is an error, never a panic. `unwrap` is linted. `expect("why this cannot happen")` is for our own mistakes only.
- Data from outside is checked once, at the border, and turned into a type that cannot hold a bad value.

**Unsafe**
- Denied by default. A crate that needs it allows it in one small module, wraps it in a safe function, and explains above each block why it is correct.
- Reasons that count: operating-system calls, and measured speed that safe code cannot reach.
- `unsafe` for reaching into a game's memory is never acceptable (D-0004).

**Performance-sensitive code**
- Know the budget first ([targets](../targets.md)). Measure before and after ([performance](performance.md)).
- Per-frame and per-tick code does not allocate once it runs steadily. Reuse buffers. Keep temporary data in one place per frame.
- Prefer flat arrays, indices and batches over objects that point to each other. Separate columns for x, y, z vectorise better than small structs.
- Cost follows what changed, not what exists.
- Simple code wins when the difference is smaller than the noise.

**Ownership of resources.** Everything that holds memory, threads, handles or files has one owner that frees it. Queues and caches have a limit. Background threads can be stopped, and stopping them is tested. No global mutable state, so that several engines fit in one test program.

**Threads.** Work goes to one shared pool. Results do not depend on timing: collect, then apply in fixed order.

**Logging.** Use the `tracing` crate from the first real program on. Errors name the subsystem and the thing concerned. Text that comes from a game is marked as such, shortened and rate-limited. No logging in per-row loops. Never log tokens or personal data.

**Interfaces.** Take and return plain data. Avoid generic parameters and traits until there are two real uses. Types of wgpu, Rapier and similar libraries never appear outside the crate that wraps them.

**Saved and sent data.** Every format has a version and numbered fields. Readers survive unknown fields and refuse absurd sizes before allocating. Never write the memory layout of a Rust type to disk. Formats that matter outside one repository belong into `contracts`.

**Platforms.** Differences sit in one module per operating system behind a common interface. A missing implementation fails with a clear message. It never pretends to work.

**Configuration.** Defaults work without any file. Settings come from command line, then environment, then file, and a program can print what it uses. No secrets in configuration files that belong to Git.

**Generated code** is marked at the top with the command that made it, and never edited by hand. Generate during the build only if it is fast. Otherwise commit the result and let a test compare it.

**Comments** explain why, not what. Public items of `contracts` and `sdk` have documentation with an example, because strangers will read them. Elsewhere, clear names are enough.
