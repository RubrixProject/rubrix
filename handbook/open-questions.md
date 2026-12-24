# Open questions

What we believe but have not shown. When a question is answered, move the result to [evidence](evidence.md), update the decision it touches, and remove it here.

## Not tested

| Question | Why it matters | Cheapest way to find out | When |
|---|---|---|---|
| Is the renderer fast enough on integrated and old graphics? | Those players are the main reason for low overhead | One used laptop and the file that `dev graphics-check` builds | As soon as hardware is available |
| Do keyboard focus, mouse capture, full screen and a change of the sound device work inside the sandbox? | Otherwise the renderer needs its own process (D-0006) | [Eight minutes with a person](phases/phase-3-session.md). Everything is ready for it | Before players see anything |
| Do NVIDIA and Intel drivers draw correctly, also inside the sandbox? | Same, and the choice between DX12 and Vulkan (D-0010) | The same file on two borrowed computers. It compares pictures and tries the sandbox | From Phase 3 on |
| Can the very first start of a game become faster? | It takes 1.0 s on DX12, of that 0.8 s for the driver, which compiles our shaders. AMD's does that again for every game, because each has its own sandbox | Preparing during a first LAN transfer met the automated join target. Check cold local launch on other cards | Hardware follow-up |
| Why did a game with bodies stand still once? | It would be seen as a pause of two seconds, before the supervisor starts the game again | Nothing found in two million steps. If it happens again, keep the process and look at its threads (`engine/docs/physics.md`, "Watch these") | When it happens |
| Is it worth leaving out what is hidden behind other things? | Up to 98 percent of what we draw cannot be seen. On our card that costs about 1 ms | Look at the time of the pass `surface` in results from slow cards | When slow hardware was measured |
| How does prediction feel when players push one another? | Loose objects and other players move only on the authority | [Play together](phases/phase-4-session.md) on two PCs and compare against the loopback measurements | Manual follow-up |
| How do Linux servers behave: CPU, memory, sandbox? | Almost all servers run Linux | A separately authorised Linux environment with the Phase 1 and 4 hostile tests | Outstanding after Phase 4 |
| Can outsiders build a game in Rust with our SDK? | Decides about a second language | Three developers, each a small game | Phase 8 |
| How does Wasmtime behave under a hostile module beyond our tests? | Untrusted code is the normal case | Hostile test games in every phase (the tests of Phase 1 have about 60 kinds), an outside review before open uploads | Phase 2 onwards |
| Do games give the same bits on different processors? | Prediction and replays across computers | The digest of `arena` after 400 ticks on an AMD and an ARM processor. A NaN is the only known difference (`engine/docs/runtime.md`) | As soon as hardware is available |

## Decided, but details are open

- Minimum hardware.
- The owner confirmed name and mark clearance for the developer preview. Revisit the scope before new uses or launches in other markets. See D-0033.
- When to split a large editable project into files. On this PC, saving one JSON source dominates small persistent edits at 100,000 objects. See [measurements](evidence.md#headless-authoring-phase-5).
- How a game gives work to several processor cores (worker instances with copied inputs worked in a prototype).
- Recovery and rotation of lost or compromised creator keys. Version 0 scopes identity to a signing key.

## Risks, most serious first

| Risk | What we do about it |
|---|---|
| Too much for one person | Fixed exit conditions per phase. Parts that are useful alone are released early |
| Creators do not want Rust | Test with outsiders before the platform is built |
| Old and integrated graphics are too slow | Measure as soon as hardware exists. A simpler lighting path, or say openly that it is not supported |
| Legal duties for strangers' content and children | No official uploads before legal advice |
| Escape through Wasmtime or a graphics driver | Two barriers, fast updates, hostile tests |
| Interfaces frozen too early | Three different games before any version 1 |
| AI-written code with tests that prove nothing | Tests must be shown to fail. See [testing](engineering/testing.md#a-test-must-be-able-to-fail) |
| wgpu, egui or Rapier break things often | One update window a month with image and replay tests |
| Another project gets there first | Release separate tools early |
| Cheating, because the client is open | The server decides everything that matters |

## Later, not worked on

Large worlds beyond one server, trading between games, moderation tools, creator payouts, mobile controls, accessibility of games, translation, long-term storage costs. They get attention when the catalogue does.
