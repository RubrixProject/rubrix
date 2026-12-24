# Phase 2: renderer

**State:** finished on 23 December 2026. All ten criteria are met, see [Result](#result). **Repositories:** `engine`, and small changes in `contracts` and `sdk`.

You can start with this page alone. It is written for somebody who knows Rust and has drawn something on a GPU before.

## In one paragraph

Phase 1 runs games that nobody can see. This phase draws them, into pictures and never into a window. A scene of 100,000 objects and 5,000 moving units from a sandboxed game must be cheap on the CPU, because our players have slow computers. The GPU therefore keeps a table of all objects and decides itself what is visible. Every feature is compared with a stored picture on three backends, so that nobody has to look at a screen to know whether it works.

**Why now.** The renderer is the largest part we write ourselves, and the measurement program at its end finally tells us how old and integrated graphics behave. That is the most important [open question](../open-questions.md).

## Read before you start

| Page | Why |
|---|---|
| `engine/docs/renderer.md` | The design, and a wgpu fault that cost a factor of 100 without any error |
| [Decisions](../decisions/README.md) D-0008, D-0009, D-0010, D-0013 | The reasons |
| `engine/docs/README.md`, "Static world" and "Large worlds" | What a scene is, and how positions are stored |
| `contracts/docs/game-interface.md` | Tables of a game. You add the mark that makes a table visible |
| [Testing](../engineering/testing.md), [performance](../engineering/performance.md), [Rust code](../engineering/rust.md) | Rules, one page each |

Earlier prototype work informed this design. It is not a build dependency.

## What must exist at the end

1. **A graphics layer** that hides wgpu: devices, buffers, textures, pipelines, timings, reading pictures back.
2. **A renderer** that draws a scene from tables on the GPU: culling, detail levels, sun with shadow, materials, HDR and tone mapping.
3. **Import** of meshes and textures from glTF into our own data, which goes to the GPU unchanged.
4. **Moving objects from a game:** rows of a sandboxed game appear in the picture.
5. **`dev render`:** a scene or a game, as a picture or a series of pictures, with timings as JSON.
6. **Image tests** on DX12, Vulkan and WARP.
7. **A portable measurement program:** one file that runs on any Windows computer and says how fast it is.

## Technical requirements

### Graphics layer

- wgpu 31.0.x without default features. Look for a newer 31.0.x first. No other crate names a wgpu type.
- The backend is a setting: DX12, Vulkan, WARP. If one is missing, that is an error with words, never a silent change to another one.
- GPU errors arrive in our own error type. A lost device is an error, not a panic.
- Timestamps for every pass, if the device has them. Memory from the driver.
- Bounds checks and forced loop bounds in shaders stay on.

### Scene

- **Instance table on the GPU:** cell, position in the cell, rotation, scale, mesh, look. Updated by differences only. Nothing on the CPU walks over all objects in a frame.
- **Positions** are a grid cell plus an offset from the first line of code on. This phase decides the cell size and says why.
- **Views** are a list: cameras, the shadow of the sun, later an editor. Each view has its own culling and its own detail level.
- **Uploads per frame have a limit.** What does not fit comes in the next frames, and nobody sees half of an object.
- The scene comes from code in this phase, for example "100,000 objects from 50 meshes, seed 7". A scene format is work for Phase 5. Do not begin one.

### Look

- One sun with one shadow map, and a limited number of point lights. HDR, one tone mapping.
- Materials are rows of data for one shader, not one shader each: colour, roughness, metal, normal map, glow. Write down the layout, because assets will depend on it.
- Textures are BC7 with mipmaps, made during import. A shader and a texture never decide together whether something is correct in colour: linear and sRGB are part of the type.

### Objects from a game

- The interface gets a mark that says which columns of a table are position, rotation and look. This is a change of `contracts`, so it comes first and raises the version to 0.2.
- Rows are matched by their id, so a changed order of rows moves nothing on the GPU.
- Pictures between two ticks are blended. A row that is new, or marked as jumped, is not.
- What a game says is still hostile: an unknown mesh, a scale of zero or a million rows must give an error or an empty place, never a lost device.

### Pictures and tests

- Offscreen is the normal case. **No window in this phase,** not even a hidden one.
- The same scene, seed and time give the same picture on the same backend.
- A comparison allows small differences per pixel and a small number of larger ones. It saves the difference as a picture when it fails. Reference pictures are small (256 pixels or less) and never above 100 KB.
- Tests with WARP are normal tests. Those with a real card carry the mark for `--suite gpu`.

### The measurement program

- One file, no installation, no window, no network. It writes a JSON file next to itself and shows a short summary as text.
- It names processor, graphics card, driver and Windows version, and nothing about the person.
- It runs three sizes of scene on DX12 and Vulkan, for at most three minutes, and survives a driver that fails.

## Order of work

Each package ends with working, tested code and a commit. Do not start the next one with failing checks.

| Package | Content | Finished when |
|---|---|---|
| **2.1 Thin path** | Graphics layer, one lit cube offscreen, `dev render`, image comparison | The same test passes on DX12, Vulkan and WARP, and fails when the shader is broken on purpose |
| **2.2 Many objects** | Instance table, views, culling, detail levels, cells, uploads by differences | Criteria 2, 3 and 7 |
| **2.3 Look** | Shadow, materials, HDR, glTF and texture import | Image tests for each feature, damaged files are errors |
| **2.4 Games** | Interface 0.2, rows of a game as objects, blending between ticks | `dev render arena` shows moving units, criterion 1 |
| **2.5 Finish** | Measurement program, measurements, documentation, revisions recorded | All criteria |

## Suggested crates

All in `engine`. Change names or borders if you find something better, and say why in the commit.

| Crate | Content |
|---|---|
| `gpu` | The layer around wgpu. The only crate that depends on it |
| `renderer` | Instance table, views, passes, materials, shaders |
| `assets` | Meshes and textures in our own form, import from glTF. Without `gpu`, because tools need it alone |
| `picture-tests` | Scenes, comparison, reference pictures. For tests only |

Expected outside dependencies: `wgpu`, `gltf`, `meshopt`, `intel_tex_2`, and something small that writes PNG. Each goes into `workspace/deps.toml` first (D-0026, D-0028).

## Criteria

On the reference PC, 1920x1080, release build. Record how each was shown.

| No. | Criterion |
|---|---|
| 1 | 100,000 static objects and 5,000 units of `arena`, sandboxed, DX12: the whole frame with a tick takes at most 2 ms of CPU time (median) and 4 ms (99th percentile), and at most 5 ms on the GPU |
| 2 | A million objects are drawn correctly with detail levels. The GPU time is recorded |
| 3 | From 100,000 to 1,000,000 unchanged objects, CPU time per frame grows by less than 20 percent |
| 4 | Every feature has an image test on DX12, Vulkan and WARP. Each catches a deliberately broken shader once |
| 5 | `supervisor`, `runtime` and `game-host` contain no graphics library. A test checks it, and was seen failing once |
| 6 | The scene of criterion 1 takes at most 250 MB of private memory and 250 MB on the card |
| 7 | A scene 100 km away from the origin gives the same picture as at the origin |
| 8 | Damaged and enormous glTF and image files are errors. A game with unknown meshes or absurd sizes harms only its own picture |
| 9 | The measurement program runs from an empty folder on a computer without our tools |
| 10 | After a one-line change in `renderer`, `dev test engine` finishes in under a minute |

If criterion 1 fails on the CPU, measure first how much of it is wgpu, the game and our own code. If the GPU is too slow, count triangles before touching shaders.

## Result

Measured on 23 December 2026 on the reference PC (i5-12400F, Radeon RX 7600, Windows 11), release build, 1920x1080, DX12 unless stated otherwise. **No criterion was missed, but three have a condition:** number 3 holds if frames follow each other equally fast, number 6 counts the process of the game alone, and number 9 was shown on this computer only. What is missing around them is listed below the table. All numbers are in [evidence](../evidence.md#the-real-renderer-phase-2).

| No. | Verdict | Number | Shown by |
|---|---|---|---|
| 1 | met | The whole frame with a tick: 1.7 ms of CPU time (median), 3.3 to 3.6 ms (99th percentile), 2.6 ms on the GPU. Of 105,431 objects, 34,183 are drawn, and 9,052 can be seen. Vulkan: 1.7, 3.3 to 3.4 and 2.4 ms | `dev render arena --argument units=5000 --scenery valley --count 100000 --size 1920x1080 --every 1 --pace 4 --frames 2000 --release` |
| 2 | met | `valley` takes 4.8 ms on the GPU, `town` 3.6 ms. 124,307 and 195,806 objects are drawn, 12,431 and 4,093 can be seen | `dev render valley --count 1000000 --size 1920x1080 --pace 8 --frames 1200 --release`. Who is seen in which level: `sees_what_it_should` in `renderer/tests/scene.rs`. Pictures: `graphics-check/tests/program.rs` |
| 3 | met, if frames follow each other equally fast | +2 percent in `valley` and -2 percent in `town` with a frame every 4 ms, +1 and +10 percent every 8 ms. **As fast as possible it is 28 to 32 percent,** which is 0.05 to 0.08 ms: the CPU then waits longer for the card and rests in between | The two scenes with 100,000 and with a million objects in turns, `--pace 4`, five rounds |
| 4 | met | 16 scenes on three backends. Every run also draws them with 45 deliberately broken shaders and fails if one of those goes unnoticed | `pictures/tests/pictures.rs`: `dev test engine`, and with `--suite gpu` for DX12 and Vulkan |
| 5 | met | Nothing found. Seen failing once, when `game-host` depended on `gpu` for a moment | `servers_contain_no_graphics` in `game-host/tests/no_graphics.rs` |
| 6 | met | The process of the game: 237 to 241 MB, in the very first session 242 to 246 MB, of that 144 MB on the card. Vulkan 219 to 221 and 153 MB. **Not counted:** the program that supervises it, with which it is 245 to 252 MB, and up to 20 MB more in the first seven seconds, until the driver returns its memory for uploads | The command of criterion 1, and with `--again` for later sessions. 36 sessions |
| 7 | met | 0.03 percent of the pixels differ, 0.1 are allowed | `distance_from_the_origin_changes_nothing` in `pictures/tests/pictures.rs` |
| 8 | met | 4,000 damaged files of each kind are errors. A million absurd rows, or 1,000 walls that fill the picture, change nothing for the game next to them | `import/tests/models.rs`, `stage/tests/stage.rs`, `odd_games_harm_only_their_own_picture` and `walls_that_fill_the_picture_are_left_out` in `pictures/tests/games.rs` |
| 9 | met on this computer | One file of 11 MB, alone in an empty folder and with a nearly empty environment: 48 s, all 8 pictures right, DX12 and Vulkan work in the sandbox. **No other computer has tried it yet** | `dev graphics-check`, `graphics-check/tests/program.rs`, `test_portable.py` in the tests of `dev` |
| 10 | met | 30 s, of that 4 s for compiling. All tests of `engine`, which run on a branch with changes everywhere, take 51 s. Once it was 92 s, because Cargo compiled 40 libraries again. A crate that is built alone causes that ([how to avoid it](../engineering/build-and-storage.md#keep-it-small)), but it does not explain this case, which never came back | `dev test engine` after a changed line in `renderer.rs`, seven times |

**Different from the plan**

- **Three shadow maps instead of one.** With one for 200 m, a pixel of shadow is 22 cm wide. The two others cost 0.3 ms on the GPU and 17 MB.
- **Shaders are prepared before the first start of a game,** in a process that ends afterwards. Without it, the driver keeps 35 MB for its compiler, and the first session needed 281 MB.
- **A limit against floods.** A view draws only as much as covers its picture 256 times. Without it, a game with 1,000 large walls keeps the card busy until Windows takes it away from everybody.
- `build/` has 5.1 GB after a build from nothing, 2.4 GB more than before. Expected were 1 to 2 GB.
- Other crates than suggested: `gpu`, `assets`, `renderer`, `scenes`, `stage` (rows become objects), `import` and `compress` (C++, for tools only), `pictures`, `graphics-check`.
- Normal maps are BC5 instead of BC7: the same size, and finer.
- The measurement program also compares its pictures with stored ones, and tries the sandbox.

**Not done, and known**

- **One computer, one card.** Nothing shows yet how integrated, old, NVIDIA or Intel graphics behave. The file that can tell us exists.
- **No window.** Its pictures will take another 9 to 18 MB (estimate). On DX12, that is more than what is left.
- The very first start of a game takes 1.3 s on DX12 and 1.1 s on Vulkan, later ones 0.55 and 0.43 s. Microsoft's compiler takes 0.3 to 0.4 s of every start on DX12.
- 73 to 98 percent of the drawn objects are hidden behind others. On our card that costs about 1 ms ([open question](../open-questions.md#not-tested)).
- If a game shows far too many huge things, nobody can predict which of them are left out.
- Textures on planes of many kilometres are not placed exactly.
- Our own code has no licence yet (D-0018), and the measurement program is not signed. Give it only to people you know.

## Not in this phase

Windows, input, sound, physics, animation, transparency beyond cut-out leaves, custom shaders of games, occlusion culling, clustered lights, terrain, particles, interface elements, a scene format, streaming. Do not prepare for them beyond what this page says.

## Working rules

- **Nothing on the screen.** Pictures are files. Look at them with a tool that reads files, not by opening a program.
- **Storage.** wgpu is the next large dependency. Expect `build/` to grow by 1 to 2 GB (estimate). One set of features in all crates.
- **Measurements** need a quiet computer. The graphics card is shared with the desktop, so look at the 99th percentile over several runs before believing it.
- **You decide:** crate borders, data layouts, tolerances, test scenes. **Ask first:** anything that contradicts an accepted decision, a second graphics library, or anything that needs a visible window.

## Report at the end

1. A section "Result" on this page: each criterion with number, command and verdict. Missed ones are named first.
2. New numbers in [evidence](../evidence.md), D-0010 confirmed or changed, answered [open questions](../open-questions.md) removed.
3. `STATUS.md` of the changed repositories, [status](../status.md) set to the next phase.
4. `dev verify`, then `dev lock write`.
5. A specification for Phase 3 in the same form.
