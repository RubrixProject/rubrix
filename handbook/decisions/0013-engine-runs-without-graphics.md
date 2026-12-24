# D-0013: The engine runs without graphics, a window or sound

**Status:** accepted. **Evidence:** measured, and tested in every run. **Applies to:** engine, studio.

**Decision.** Simulation, networking and authoring build and run without a graphics library. Rendering, windows, audio and input are optional parts on top. Five modes stay separate: simulation without graphics, offscreen rendering, visual editing, interactive playtest, dedicated server. Only editing and playtesting open a window.

**Why.** Servers stay small (7 MB in the prototype), automated tests never disturb a desktop, and AI tools can work without a screen.

**How it is kept true.** A test fails when a crate of the server contains wgpu, winit or an audio library (`engine/crates/game-host/tests/no_graphics.rs`). Testing rules are in [testing](../engineering/testing.md#never-disturb-the-desktop).
