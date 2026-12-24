# D-0036 · Developer preview licensing

**Status** Owner approved this direction in Phase 8, superseding D-0018 for these repositories. No native linking exception has been approved. The project owner confirmed source and Windows preview clearance on 24 December 2026. The [screening memo](../engineering/licensing-preview.md) records the issues considered.

| Material | Licence |
|---|---|
| Engine including player and server, Studio and Launcher | AGPL-3.0-only |
| SDK and macros, contracts and workspace tools | MIT OR Apache-2.0 |
| Example and template code including games and Studio example scripts | 0BSD |
| Original game artwork | CC0-1.0 |
| Handbook, specifications, community text and documentation | CC BY 4.0 |
| Names and marks | Reserved. No trademark grant |
| Third-party content | Original terms and notices apply |

**Why.** Studio and Launcher link Engine libraries. Copyleft on all three keeps corresponding source available when covered binaries are shared and protects users of modified network services under section 13. SDK and contracts can be used without the runtime in a game build. Portable game files contain the author's inspectable Wasm, assets and metadata. The platform takes no ownership or revenue share. The intended policy allows commercial games and private game source. Get legal review of explicit interface permission and attribution, including how game dependencies are credited, before promising an exception.

**Hold.** No distribution of native game exports in this preview. A native game statically links the engine. A narrow, reviewed additional permission would be needed to promise proprietary distribution. Do not remove obligations for engine changes. Continue DCO sign-off. Check contributors' authority, original notices and any earlier grants. Keep Cargo registry publication disabled.

**Alternatives.** A permissive core would offer less protection against closed platform forks. Strong copyleft on the SDK would complicate independent game licensing. Revisit after legal review or a change to the linking model.
