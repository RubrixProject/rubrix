# Not chosen

Check here before proposing something that may have been examined already.

## Rejected

| Idea | Why not | More |
|---|---|---|
| Joining Polytoria or rustudio instead of building this | It would be cheaper if an open alternative soon were the only goal. Compiled sandboxed gameplay, very low overhead and permissive licences would mean redesigning either one | [similar projects](references.md) |
| Engine memory mapped into the game | A normal slice copy can kill the host process | D-0004 |
| One engine call per value | Twice as slow for a complete tick | D-0004 |
| Machine code compiled by our servers | Needs a compile farm, fails offline and for independent hosts | D-0005 |
| An ECS of our own | Existing ones cost only 13 to 32 percent more, tables cost less | D-0008 |
| Our own Vulkan and DX12 layers | Save about 0.03 ms per frame, double the maintenance | D-0009 |
| Bevy's renderer | Ten times the CPU time and three to six times the memory of our prototype | D-0009 |
| WebAssembly threads | No security fixes for older Wasmtime releases | D-0002 |
| The component model | Hides a game's memory from the host | D-0002 |
| PostgreSQL, FoundationDB, NATS, Kubernetes, Firecracker for the start | Each one is another service for every independent host | D-0016 |
| React with Node for the website | A second runtime for every host. The hub renders HTML itself | D-0016 |
| GPL, LGPL or MPL for the engine | Block or burden closed games | D-0018 |
| Basis Universal textures | Its Rust crate had no release since 2023. Use BC7 through `intel_tex_2` first | |
| `ozz-animation-rs` | Few users, needs a C++ converter. Basic blending is small enough to write | |
| `rust-lld` as linker on Windows | Slower than the default in our test | D-0022 |

## Postponed

Good ideas with a trigger. Do not build them earlier.

| Idea | Take it up when |
|---|---|
| Luau or visual scripting | Outside developers fail with Rust in Phase 8 |
| Winch at start-up, optimised code later | Cheap computers wait more than a second after the download |
| Jolt | Physics takes more than a third of the tick in a real game |
| Mesh shaders, asynchronous compute | wgpu supports them properly, and a scene needs them |
| Occlusion culling, clustered lights, static shadow caching, custom shaders, mesh streaming | The first scene that misses its budget without them |
| Full rollback for whole games, lag compensation, vehicle prediction, large crowds | The first game that needs it |
| Hosting from home without port forwarding (`iroh`) | Independent hosts ask for it after Phase 7 |
| PostgreSQL | A second hub machine, or more than 1,000 writes per second |
| Terrain, node graphs, timelines, plugin windows in Studio | After the first public Studio |
| Linux and macOS players | After the prototype works on Windows. Servers on Linux come earlier, in Phase 4 |
| Web player, mobile, consoles | After a desktop release. iOS and consoles may refuse compiled downloads |
| Voice, payments, creator payouts | After the official catalogue, with legal review |
| A foundation | There is money or a trademark to hold |

## Superseded statements of the first report

The first report recommended mapped memory, server-side compilation, a custom ECS, custom graphics backends, Box3D first, and a server landscape with PostgreSQL, FoundationDB and NATS. **All of these were withdrawn.** It also contained these numbers, which must not be used:

| Old claim | What is true |
|---|---|
| Gameplay 13 times faster than desktop Luau, 4 times faster than on a server | 5 to 8 times against interpreted Luau, about 2 times against its native code generation |
| 205 games and 4,100 players per server | A calculation, never a test |
| 1,000 games in one process | 1,000 small loops, not games |
| wgpu needs 90 MB against 30 MB | Compared two different graphics interfaces. Like for like it is about 15 MB |
| Copying data is 4.7 times worse than sharing | True for 12 MB at once. In a complete tick it costs 0.1 ms |
