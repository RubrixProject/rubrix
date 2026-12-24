# D-0010: DX12 is the default on Windows, and every backend has image tests

**Status:** provisional, looked at again in Phase 2 and kept. **Evidence:** [measured](../evidence.md#the-real-renderer-phase-2) on one card. **Applies to:** engine.

**Decision.** Windows uses DX12 unless the user selects Vulkan. Every rendering feature has an image test on DX12, Vulkan and Microsoft's software renderer (WARP).

**Why.** On the test card Vulkan is better in everything: first picture after 0.43 instead of 0.55 s, 220 instead of 241 MB, 9 percent less time on the card, the same time on the processor (Phase 2). But Godot and Mozilla both describe Vulkan on Windows as the weaker path, mainly because of Intel drivers (third party). We cannot test those yet, and a picture that is wrong or missing costs a player more than 0.12 s.

**Why the tests are not optional.** With wgpu's release settings, `instance_index` ignores the first-instance offset on DX12. The prototype silently took 343 ms instead of 3.4 ms, without any error. Pass the instance id as a vertex attribute instead.

**Reconsider when.** Intel, NVIDIA and older AMD hardware has been tested. `dev graphics-check` builds a file for that. If Vulkan draws correctly everywhere, it should become the default.
