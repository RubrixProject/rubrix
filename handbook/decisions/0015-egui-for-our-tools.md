# D-0015: egui for Studio and launcher, a separate system for UI inside games

**Status:** accepted. **Evidence:** [measured](../evidence.md#studio-interface). **Applies to:** studio, launcher, engine.

**Decision.** Our own tools use egui permanently. We paint its triangles ourselves, because `egui-wgpu` lags behind wgpu. Interface code only draws state and sends operations. UI inside games is different: styled layouts, saved and edited as data, built later on `taffy` and `parley` and drawn by our renderer.

**Why.** An editor screen for 100,000 objects costs 0.75 ms per frame, and it can be tested without a window. The `rustudio` project ships a complete studio on egui.

**Rejected.** GPUI and Slint for tools. A web view inside games: too heavy, and a second sandbox to defend.

**Reconsider when.** Accessibility or text editing needs something egui cannot do.
