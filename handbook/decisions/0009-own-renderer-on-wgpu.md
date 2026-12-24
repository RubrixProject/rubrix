# D-0009: Our own renderer, written on wgpu

**Status:** accepted. **Evidence:** [measured](../evidence.md#the-real-renderer-phase-2). **Applies to:** engine. **Details:** `engine/docs/renderer.md`.

**Decision.** We write the renderer. It uses wgpu 31 behind one internal module, so that no other code names wgpu types. The GPU decides what is visible and draws from tables that live on the GPU.

**Why.** For 105,000 objects our renderer of Phase 2 needs 0.2 ms of CPU time, 1.4 ms on the card and 231 MB, Bevy's 4.3 ms, 4.5 ms and 1,071 MB. Bevy does far more, so the gap will shrink, but on cheap computers the starting point decides. wgpu gives two Windows backends now and Linux, macOS and browsers later.

**Rejected**
- *Bevy's renderer:* see above. It stays a source of ideas.
- *Our own Vulkan and DX12 layers* (recommended by the first report): they would save about 0.03 ms per frame and create a second renderer to maintain.

**Known limits of wgpu.** One queue only, so no asynchronous compute. Mesh shaders are experimental. Its mistakes that we met, and how we avoid them, are in `engine/docs/renderer.md`. Nothing we needed was refused.

**Reconsider when.** wgpu costs more than 1 ms of CPU time per frame, or a feature we need is refused. First try to fix it in wgpu.
