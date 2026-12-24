# D-0008: Typed tables in the SDK, `bevy_ecs` as an option, no ECS of our own

**Status:** accepted. **Evidence:** [measured](../evidence.md#entity-storage). **Applies to:** sdk, engine. **Details:** `sdk/docs/design.md`.

**Decision.** Games store their state in typed tables: columns of values, stable ids, cheap deletion. Marks such as `replicated` and `saved` on a table drive networking, saves, the inspector, hot reload and debugging. A larger game may use `bevy_ecs` inside its module and copy results into tables.

**Why.** Plain tables are the fastest and smallest option (2.67 ms, 6 MB and 78 KB, against 3.44 ms, 23 MB and 700 KB for `bevy_ecs`). One declaration that serves every engine service is the real gain, and no ECS library offers it across a sandbox.

**Rejected.** An ECS of our own: existing ones cost only 13 to 32 percent more in a complete game, not the factor of two the first report expected.

**Reconsider when.** Several real games rebuild the same relations or scheduling on top of tables.
