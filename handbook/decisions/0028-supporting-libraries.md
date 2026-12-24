# D-0028: Supporting libraries

**Status:** provisional. Chosen by comparing projects, mostly not tested by us. Check once more at the first use. Checked so far: meshes and textures (Phase 2, `engine/docs/import.md`), window, gamepads and sound (Phase 3, `engine/docs/player-process.md`). **Applies to:** all repositories.

Exact versions are in `workspace/deps.toml` as soon as something is used.

| Need | Choice | Rejected | Look again when |
|---|---|---|---|
| Window and input | `winit`, `gilrs` for gamepads | SDL3 | Platform bugs keep returning |
| Sound | `kira` on `cpal`, behind our interface. The way from one to the other is ours, because that of `kira` ends the program when a device disappears at a bad moment | FMOD (closed) | Spatial sound is not good enough |
| Lines of text on the picture | `ab_glyph` for the outlines of letters, everything else is ours | `parley`: brings font search, layout and joining letters, which a line does not need | Boxes with text come. Then `parley` replaces it |
| Layout and text inside games | `taffy`, `parley` | A web view | Creators need full web styling |
| Maths, threads, memory | `glam`, `rayon`, `mimalloc` | | |
| Hashes and compression | `blake3`, `zstd` | | |
| Meshes and textures | `gltf` (its data types only), `meshopt`, `intel_tex_2` for BC7 and BC5, `png`, `zune-jpeg` | Basis Universal | Its Rust crate is maintained again |
| Navigation meshes, later | `rerecast` | | |
| AI access | `rmcp`, the official Rust SDK for MCP | A protocol of our own | The protocol is replaced |
| Installer and updates | Velopack: no administrator rights, small updates | An updater of our own | Linux packages need more |
| Profiling | Tracy | | |

**Two crates are replaced by our own** (`[patch.crates-io]` in `engine/Cargo.toml`). `kira` asks for `triple_buffer`, whose licence (MPL-2.0) is not on our list. `engine/crates/triple-buffer` has the same name and the four functions that `kira` calls, written by us. If MPL-2.0 is ever allowed for dependencies, it can go. Rapier's geometry asks for `rstar` and does not use it, but it brings `heapless` 0.8 with known vulnerabilities. `engine/crates/rstar` is empty. It can go when Rapier asks for a version without that, or for none.

**To watch:** `ttf-parser`, which `ab_glyph` uses, has no maintainer any more. We only give it our own font.

**Why so many small ones.** Each solves a finished problem better than we would. What makes this project different is written by us: game interface, runtime, renderer, replication, authoring core, packages, launcher and hub.
