# D-0019: What must keep working, and what may change freely

**Status:** accepted. Nothing is frozen yet. **Applies to:** contracts, engine, hub.

| Contract | Promise once it is version 1 |
|---|---|
| Game interface | Old versions run through adapters. Every release runs a collection of old games |
| Package and save formats | Always readable. Fields have numbers, so memory layout does not matter |
| Project files and operations | Upgraded automatically, one version at a time |
| Hub API and join tickets | Versioned. Old and new versions overlap |
| Network protocol | Fixed within one release line of the engine |

**Free to change in any release:** renderer, physics interface, messages between launcher and player, machine-code cache, Studio's interface, crate structure.

**Not promised:** identical physics after an engine update. A game that needs that ships its own physics inside its module.

**When.** Version 1 of each contract is decided after the technical prototype ([roadmap](../roadmap.md)), based on at least three different games. Until then every contract is version 0 and may break.
