# D-0027: Reload and saves move tables by field number, not memory

**Status:** accepted. **Evidence:** measured in [Phase 1](../phases/phase-1.md). **Applies to:** contracts, sdk, engine.

**Decision.** With unchanged code, state is one copy of the module's memory. With changed code, memory layouts differ, so only registered tables move to the new version, with their rows and ids. Fields are matched by number, new fields get defaults, and an optional `migrate` function handles the rest. Old saves take the same path.

**Why.** One mechanism for hot reload, updates of running servers and saves, and creators only think about tables.

**What was open, and how it works now.** The complete list is in `contracts/docs/game-interface.md`, under "Reload with changed code".

- **State outside tables starts fresh.** The SDK demands the mark `#[scratch]` on such fields, so nobody loses state by surprise.
- **Renamed:** numbers come from the first name of a table or field. `was = "old name"` keeps it. Without that, the engine reports one removed and one new field.
- **Retyped:** the engine converts if the new type can hold every value of the old one. Otherwise the field gets its default, and `migrate` can read the old values. Only the types decide, never the values, so an author sees the result on the first try.
- **Cost:** 1.6 to 1.9 ms for a game of 20,000 units with 7.7 MB of memory, plus starting the new process.

**Shown by** `engine/crates/runtime/tests/state.rs`: fields added, removed, reordered, renamed and changed in type, in a village whose people keep their lives.

**Not shown yet.** Real saves in files, which come with a storage format. Whether `migrate` stays pleasant over many versions.

**Reconsider if** authors regularly lose state that they expected to keep.
