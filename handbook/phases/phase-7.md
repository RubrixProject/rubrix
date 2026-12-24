# Phase 7: distribution and independent hosting

**State** — Windows implementation integrated after the [Phase 8 review](phase-8-review.md). The [original results](#result) describe the state before that approval. Two physical machines are still outstanding.

## Goal

Somebody makes a game in Rubrix Studio and gives it to a stranger. The stranger opens a file or a link and plays, alone or on a server that belongs to neither of us. No step needs an account, our servers or the internet. Read [D-0005](../decisions/0005-compile-on-the-players-machine.md), [D-0006](../decisions/0006-one-restricted-process-per-game.md), [D-0017](../decisions/0017-packages-and-independence.md), `launcher/docs/design.md`, `contracts/docs/packages.md` and the [Phase 6 result](phase-6.md#result).

## Starting point at Phase 6

- **A game is almost a package.** `Editor::build` turns a scene into one checked `.level` with everything it shows. The module is a portable `.wasm` file. Project files, history and caches never go to a game. What is missing is a list that belongs to all of it: identity, version, needed interface version, hashes and a signature.
- **A session needs no launcher yet.** The host prints an invitation with address and fingerprint, and both sides must already have the same module and level. The hash that they compare is there. Bringing missing files is not.
- **Processes.** `supervisor` compiles, prepares and starts restricted processes, keeps compiled code and relays the network. Studio, `kit` and `dev` already share it. The launcher uses the same library and no engine code.
- **Studio** starts the programs beside its own file, so a copied folder works without the repositories. Its catalogue of commands and `kit::actions` are the place for "make a package". Whatever Studio offers, the command line offers too.
- **The marks** leave room for a launcher: the red block and a new base (`workspace/brand/README.md`).

## Packages and acceptance

| Package | Evidence for completion |
|---|---|
| 7.1 Format, version 0, in `contracts` | One signed list of files, named by their BLAKE3 hashes, that works as a folder, on any web server and as a single file. The same source gives the same bytes. Test files for both forms. Damaged, changed, cut off, huge and wrongly named packages are refused before anything large is read. Choose the ending of the file |
| 7.2 Making one | One operation for Studio, CLI and MCP, with a permission of its own. Refuses a project with problems and says which. Contains no machine code and nothing about the computer or the person. Sunbell Quay as a package plays the same as in Studio |
| 7.3 Bringing files | A server, a web server or a folder gives what is missing, the module first. A second visit downloads nothing. An interrupted download goes on. The cache has a limit and a way to empty it. Simulated with 50 Mbit/s: control within 2.5 s for a first visit with 8 MB, within 1.0 s from the cache |
| 7.4 Launcher | Opens a file, a link or a server in the same network, shows what it is about to run and who signed it, and starts it restricted. Warns about unknown signatures without blocking them. Holds no graphics device while hidden. Decide whether it is a repository of its own |
| 7.5 Hosting | One program and one folder make a server from a package. Limits and rooms are settings of the operator. A computer that has neither our repositories nor the project joins through a link |
| 7.6 Without the sandbox | One command exports a game as an ordinary program for Windows, with its licence texts |
| 7.7 Finish | Everything again with the network switched off. Hostile packages and links as tests. A session of a person with a second computer. Measurements, decisions, revisions and the specification of Phase 8 |

## Result

The [decision](../decisions/0035-portable-releases.md) records format, signing, compatibility and the UI choice. The [two-computer session](phase-7-session.md) is prepared. The implementation and evidence below concern Windows only.

### Acceptance

| Criterion | Automated evidence | Still open |
|---|---|---|
| 7.1 Format | Signed .rbix, folder and static server agree. The fixtures pin the header and canonical fields. Truncation, oversized lengths, duplicate and wrong names, changed content and signature failures are rejected. The file is the web manifest followed by the same bodies | v0 can change. Deterministic output requires the same rendered cover pixels, signing key and game build |
| 7.2 Export | Studio's File menu via real offscreen input, CLI and an allowed MCP request produced identical Sunbell Quay files. An MCP process without export rights refused. The level hash matches the authored build. A second export of the existing Arena game uses its own portable module and a game screenshot | A human has not checked the authoring workflow. WebAssembly remains inspectable |
| 7.3 Delivery | Interrupted download resumed. Rejoin transferred zero game bodies. Hash reuse, selective repair, conflicting versions, cache clearing and version removal were tested. Fresh and cached joins met the automated budgets in all five pairs (2.169 s and 0.468 s median). See [measurements](../evidence.md#distribution-phase-7) | Missing files still require an available source. No physical network numbers |
| 7.4 Launcher | Separate repository. File, folder, website link and independent invitation all use one pipeline. Review shows the signing fingerprint. Missing runtime, restricted start, offline restart, settings and library exercised. A window outside every monitor presented real frames. The release path for minimising drops the GPU | Real minimisation, focus, file picker, accessibility, Windows shell and comfort need a person. The association script ran only with -WhatIf |
| 7.5 Hosting | One console command plus its trusted runtime folder. A two-room authority and separate clients used the existing QUIC protocol. Discovery, pinned join, live transfer, host participation, remote character observations and cached rejoin worked with independent profiles | Windows loopback only. No physical LAN, internet host, NAT traversal or Linux isolation verified |
| 7.6 Ordinary program | `dev native build/phase7/Quay` built a native game with licence texts. It ran 90 silent ticks with real rendered pictures and no development tools on PATH | Creator-trusted Rust only. This executable has no sandbox and is never provisioned by Launcher |
| 7.7 Finish | Automated checks, offline local replay, hostile inputs, evidence, decisions, [next specification](phase-8.md) and signed-off local commits | **Open** for two people on separate PCs, an actual disconnected network, required human code review and integration lock |

### Reproduce

1. Build the trusted folder with `dev bundle` and the creator tools with `dev kit`. Use a copy of the Studio example, leaving its editable source untouched. `studio/README.md` describes the export and private key. The first run of this work found a Rust panic location in the default module. The build now remaps paths before compiling, retains the remapped module beside kit and refuses common private paths and debug data during export.
2. Run `launcher/tests/distribution.py` as described in `launcher/docs/design.md`. It copies the bundle into two fresh roots. Child processes see only the system directory on PATH. The test removes the original input from the player's copy and starts new processes for offline play. Its static site is loopback HTTP. It exercises no outside HTTPS site. No machine network adapter was disabled.
3. In launcher run the release example `tour` with a package, absolute runtimes directory, fresh output directory, width, height and backend. Additional game arguments fill the library. It drives egui using program-local pointer events. Captures used DX12 at 1920×1080, Vulkan at 1280×720 and WARP at 960×620. The collection check installed Arena and nine actual Sunbell releases. The walkthrough combines actual Studio and Launcher frames and offscreen recorded gameplay. It is an edited demonstration.
4. For interactive checks follow the [session](phase-7-session.md). The optional HKCU handler declines to replace existing registrations. No registry, firewall, sound or display settings were changed by the tests.

### Review before merging

The [human review rule](../engineering/contributing.md#working-with-ai-tools) applies to package loading and key handling. No permission to bypass it was assumed. Read the contract parser and signature checks, Studio's `kit/src/export.rs` and MCP permission, Launcher delivery and links, runtime selection, Windows association script, and Engine's installed content, compiler preparation and session paths. See `launcher/docs/design.md` for trust boundaries. No new unsafe block or sandbox permission was needed. A signature identifies a key. The creator name and discovered server identity need independent confirmation. LAN files are public to anyone who can reach the host. A creator key is a private local file without revocation or recovery. The review build is unsigned. No Hub, accounts, publishing or automatic native updates.

Earlier items remain open. See [Phase 6](phase-6.md#result) for the human studio session, screen readers, large-scene performance and outstanding human inspection of sandbox and Windows calls. See [Phase 4](phase-4.md#result) for prediction corrections in crowds, Linux isolation, LAN and earlier input checks, and [Phase 3](phase-3.md#result) for player memory, first frames and particles. The Phase 6 and earlier manual checklists still apply. The dedicated reviews remain scheduled for Phase 9.

### Verification record

- Checked the actual clean starting revisions with `dev status`, `dev doctor`, `dev lock check` and the advisory check. The initial storage warning was 16.8 GB. After removing temporary QA copies, incremental output and the separate static compilation cache, build used 19.1 GB. This still exceeds the 12 GB warning level. The verified programs and archives remain available. All product commits have local sign-offs.
- `dev check --all`, contracts checks and tests with dependents, workspace tests, normal, slow and GPU suites passed on final runs. `dev verify` exited 0 with the expected difference from the integration lock. The font dependency ttf-parser is still unmaintained. The seven-day window still splits cc, libc, rustix and smallvec. The dedicated Launcher checks are the delivery tests, the offscreen tour and the two-library distribution test. A successful empty suite by itself is not evidence.
- Earlier overlapping Cargo jobs caused long lock waits, a 600-second test timeout, and a linker collision on a running storms test. The million-body test also hit a startup deadline under load. Separate engine GPU and normal reruns passed, including the million-body case. No test threshold changed. Formatting and lint errors and a temporary documentation link failure were corrected. The first native build selected the system Rust version. The generated crate now copies the project's pinned toolchain.
- The first large transfer cut off because Windows inherited nonblocking mode from the listener. Accepted streams now use blocking I/O with timeouts. The final distribution test passed, including actual interrupted partial data and a cached join. The extracted ZIP also ran with a system-only PATH. Both the default game and a trusted custom Arena crate produced standalone programs that rendered offscreen.
- `dev bench` initially reported 23 misses with 33 percent background CPU. A quiet rerun passed the original baseline. The [alternating comparison](../evidence.md#distribution-phase-7) also records a difference in checkpoint reload and the earlier unstable memory counter.

### Compatible review revisions

| Repository | Revision in this review |
|---|---|
| contracts | `d4654b6e71ee35e7263059d4dc66a22e868e8320` |
| sdk | `c210790cb9e0566bfc3efa90af9ea916d79bbb09` |
| engine | `6b70b2fd06ac6ea929891212eec075d09090b350` |
| studio | `14d5a09ec994756261d507b11c7f24e26ddf3895` |
| launcher | `56f8a1d2b8d80394bb7227d9e05dfab5feae6f53` |

This page travels with its workspace revision. The four changed product repositories and workspace are on `phase-7`. The SDK stayed on main. Launcher main contains only the initial repository setup. The original clean Phase 6 set matched `workspace.lock` on entry. `dev lock write` correctly refused a review branch. The current lock still restores Phase 6. Do not treat this table as a merged release. After human approval merge from contracts to engine, then Studio and Launcher, integrate workspace and run `dev lock write` on clean main branches. Repeat `dev verify` and check the new lock.

## Original questions for the owner

- A second computer in the same network, for 7.5 and 7.7. The open checks of [Phase 4](phase-4-session.md) can happen on the same day.
- Whether a Linux environment may be installed for the server and its sandbox. Without one, 7.5 is shown on Windows only and says so.
- An installer and signed programs cost money or an application for an open project. Until then: a folder that somebody copies.

## Not included

Accounts, a catalogue, a website, friends, payments, updates that install themselves, matchmaking, a hub, and everything that needs a rented computer. No publishing. The name, the marks and the licences are [cleared first](../engineering/going-public.md).

Follow the [desktop rules](../engineering/testing.md), the [security rules](../engineering/security.md) and the [measuring rules](../engineering/performance.md) throughout.
