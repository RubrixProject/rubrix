# D-0018: Permissive for everything a game touches, AGPL for the hub

**Status:** superseded for the preview by [D-0036](0036-preview-licensing.md). Historical proposal. **Applies to:** all repositories.

| Part | Intended licence |
|---|---|
| Engine, player, launcher, server, SDK, command line, Studio, contracts | MIT OR Apache-2.0 |
| Hub | AGPL-3.0-or-later |
| Blender add-on | GPL-3.0-or-later, in its own repository (Blender requires it for published scripts) |
| Templates and samples | 0BSD for code, CC0 for assets |
| Specifications, handbook, documentation | CC BY 4.0 |
| Name and logo | Trademark, not open |

**Why.** Games link the engine statically. A permissive licence lets creators sell closed games, change the player and ship anywhere. The AGPL makes anyone who runs a changed hub as a service publish the changes. Code that both sides share lives on the permissive side.

**Rejected.** MPL-2.0 for the engine: the strongest alternative, but every studio would have to track changed files. LGPL: Rust links statically, so "replace the library" does not work. GPL or AGPL for the engine: blocks closed games.

**Contributions.** Developer Certificate of Origin (`git commit -s`), no contributor agreement. This is one-way: after the first outside contribution to the hub, nobody can sell exceptions from the AGPL alone. That is given up in return for trust.

**Before it becomes final.** Answer the legal points in [going public](../engineering/going-public.md). Until then crates carry `publish = false` and no licence files.
