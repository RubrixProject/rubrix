# D-0035: signed playable releases and independent invitations

**Status** accepted for v0. [Human inspection confirmed](../phases/phase-8-review.md). **Evidence** [Phase 7](../phases/phase-7.md). Extends [D-0017](0017-packages-and-independence.md), [D-0005](0005-compile-on-the-players-machine.md) and [D-0012](0012-quic-and-own-replication.md).

**Decision.** A .rbix file contains one Ed25519-signed, numbered list followed by its BLAKE3 objects. A website can put the same list and objects side by side. The creator key and game slug determine the ID. A release number is immutable within it. A slot points to shared content by publishing a manifest after checks. An update creates another slot. A trusted runtime directory names a compatible engine line, game interface and network version. Several can coexist. Only one line ships now.

The independent `launcher` repository has a console operator program and a desktop front end. Both use the same installer. Discovery suggests a link. The offer digest in the link pins a manifest and an independent QUIC endpoint. Trusted helpers supervise the room, its ordinary host player and visitors. The package does not choose binaries. Only the separate trusted source export can produce a standalone native game.

**Why.** No catalogue, compiled-code distribution, login or online authority is necessary. A future catalogue could supply the same records. Reusing the level's serialized asset tail gives stable objects without defining another scene format. A fixed RGB preview costs 1.56 MB and bounds memory and parser complexity. Signing uses [ring Ed25519](https://docs.rs/ring/0.17.14/ring/signature/index.html), already in the transport stack. Ureq handles TLS and bounded HTTP reads on a worker. Versions are in `deps.toml`.

**Alternatives.** A general archive brings paths, extraction and expansion limits. A vendor namespace would need a registry. Authentication through an account would break offline distribution. Gameplay packets should not carry installations.

**Desktop choice.** Keep [egui](0015-egui-for-our-tools.md). Studio's input, fallback fonts, DX12, Vulkan, WARP and offscreen tests are reusable. Custom paint gives Launcher a quieter layout. GPUI has Windows, Linux and macOS platform backends and flexible native views. It would bring another platform and renderer integration, dependency review and maintenance. No measured memory benefit warrants it. We release the device on minimise. See [egui](https://github.com/emilk/egui) and [GPUI](https://www.gpui.rs/).

**Reconsider when** key rotation, larger media, incremental scenes, changes to the helper protocol or accessible desktop controls require a new version. See `contracts/docs/packages.md` and `launcher/docs/design.md`.
