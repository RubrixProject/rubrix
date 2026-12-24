# Phase 8: demo and decision

**State** Integrated Windows developer preview. [Sensitive code review](phase-8-review.md) and release clearance confirmed by the owner. See [remaining verification](../engineering/going-public.md). No spending authorized. The [roadmap](../roadmap.md#phase-8-demo-and-decision) sets the scope. Read [targets](../targets.md), [open questions](../open-questions.md) and the [Phase 7 result](phase-7.md#result) before planning work.

## Goal

Test the whole technical prototype with other people and hardware, then record a go, change direction or stop decision. Preserve the ability to host and play independently.

## Entry and participants

- Obtain the pending human reviews and account for open Phase 3, 4, 6 and 7 checks. Use a recorded compatible set for every run. List remaining misses explicitly.
- Create the planned games repository only on authorization. Keep the creator boundary intact. A sample depends on the public SDK and builds through the ordinary tools.
- Arrange three independent creators, a sixteen-player group, a second LAN machine and a low-end integrated-graphics computer. Agree on consent, reproduction details, a host budget, duration and teardown with the owner before obtaining an independent rented server. No spending follows from this document.
- Verify isolation on the server OS before admitting untrusted games. If Linux is unavailable, state that fact and identify the actual OS. A loopback run is a rehearsal.

## Acceptance

| Work | Evidence to record |
|---|---|
| 8.1 Build the playable test | A physics arena using an authored scene with 100,000 static objects. An ordinary project builds, exports and reopens offline. Show a polished default character through ordinary movement and replicated play. Full skeletal work remains scheduled separately |
| 8.2 Join independently | Sixteen players enter an authoritative room on an independently operated rented host through its invitation. Include fresh and cached installs. Record join times, input response, distribution bytes, tick costs, traffic, memory, prediction corrections, reconnects and visible failures. Compare real traffic and the controlled 100 ms / 2 percent loss case separately |
| 8.3 Change while playing | A permitted AI tool rebuilds part of the level through authoring operations while the session continues. Inspect and undo the change in Studio. Export the next release, show explicit adoption and the previous version still playable. Document the version boundary and any interruption |
| 8.4 Try independent creation | Each of three outside developers starts with published-to-them instructions, builds a small distinct game and gives a playable package to someone else. Record where they needed help, setup time, first play, bugs and friction. Capture feedback with consent |
| 8.5 Check the targets | Account for every row of the [prototype targets](../targets.md#technical-prototype-must-be-reached) with measured, missed or untested status, hardware and settings. Reproduce the reference workloads and low-end tests under the [measurement rules](../engineering/performance.md). Report cost, simultaneous users and setup of the server separately |
| 8.6 Decide | After at least three different games, review each proposed v1 contract and migration burden. Decide minimum hardware, the future of wgpu, Rapier and Rust-only gameplay, and whether to continue. Give reasons, the revision set, remaining blockers and the next proposed scope. Verify teardown of rented resources |

## Boundaries

The owner expanded this phase to include the open-source preview, organization, independent development, CI, releases and comparison. Existing human review gates remain. No spending, central services, payments, stage course, website, dedicated Phase 9 reviews, character customization or general optimization campaign.

## Result

**Local rehearsal passed on the reference Windows PC. Phase 8 remains open.** See the [review pins](../../preview/review.json), [review packet](phase-8-review.md), [external checklist](phase-8-session.md) and [publication gates](../engineering/going-public.md). The [official organization](https://github.com/RubrixProject) and its eight repositories use GitHub Free.

| Criterion | Evidence and limits |
|---|---|
| 8.1 | Tideball at Breakwater. Three rigid-body balls, two goals, timed rounds, score, team allocation, ability cooldowns, new serves, rematches and a solo challenge. The SDK game uses the existing articulated character with team jackets, predicted movement and per-player cameras. The scene generator uses Studio operations for 100,000 static visuals. Only 17 static bodies are needed. Reopening, exporting and offline play passed. Two identical 6,000-tick replays scored on tick 89, ended on tick 5,401 and scored from a reset tally on tick 5,850. Run `python games/replay.py build/cargo/release/kit.exe build/example build/rematch`. |
| 8.2 | Six 900-tick runs of 16 simulated clients each, 3 direct and 3 at 100 ms RTT and 2% simulated loss. All finished with 16 clients. Separate two-client invitation runs saw 387 remote frames fresh, 73 on the repeat. No physical LAN, independent rented host or real players. No spending, no rental to tear down. |
| 8.3 | During an active v1 session the restricted local MCP client previewed and applied 42 pennants in one edit. Studio’s offscreen harness opened the changed scene, inspected history and undid that edit. The original level hash returned. Redo restored the new hash. Export alone left one installed version. The host and original guest stayed alive. The same invitation still served v1. After ending the session, explicit v2 installation left both versions independently playable. No live world migration. |
| 8.4 | Pending three independent creators. The developer rehearsal found and fixed an empty start argument that made an invalid input recording. A second rehearsal edited and exported with no Rust or Python on the product PATH. No external ease-of-use claim. |
| 8.5 | Results and misses below. Roblox Studio was not connected. Matching Luau code is prepared and unexecuted. No low-end GPU or other OS results. |
| 8.6 | Recommendation is to continue the limited preview and defer v1 and minimum hardware. Independent games and field sessions are still needed for the prototype decision. Phase 9 is [specified](phase-9.md), not started. |

![Tideball over loopback](../media/tideball.png)

### Prototype targets

The table distinguishes current measurements from earlier evidence. Methodology and raw data for the comparison are in `games/compare/README.md`. Reference PC is i5-12400F, RX 7600, Windows 11, 16 GB. See [previous measurements](../evidence.md) for all historical figures.

| Target | Status |
|---|---|
| Hostile input, isolation and recovery | Earlier Windows tests plus regression suites. Human review outstanding. Linux and macOS refuse protected games. No claim of complete safety. |
| Sandboxed to native tick ≤1.3 | Measured 1.164 for 5,000 units, 1.153 for 20,000. [Current results](../../preview/reference/bench.txt). |
| State-preserving edit ≤3 s | Earlier measured 1.3 s. Checkpoint reload is a separate sub-operation. |
| 100,000 static and 5,000 moving, CPU median 2 ms and p99 4 ms, GPU 5 ms | [Five new 2,048-frame runs](../evidence.md#reference-rerun) gave medians of 1.88 ms, 3.96 ms and 2.53 ms. Two runs missed the CPU p99 limit. Regatta is separate. |
| 10,000 at 900p and 30 FPS on inexpensive hardware | Untested. |
| Player private and GPU ≤250 MB each | Earlier private 254–260 MB missed, GPU 156 MB passed. The new arena reference measured 255.2–263.3 MB private and 148.6–148.7 MB GPU. The paced control’s 232.9 / 130.1 MB is a different offscreen workload. |
| Restricted room ≤40 MB with 16 players | Tideball peak reported resident 10.64 MB. Excludes supervisor, clients, installer and operating system. |
| 16 players at 100 ms and 2% loss ≤128 kbit/s each | Simulated wire average 88.88 and maximum per-client average 91.28 kbit/s. Human playability unknown. The largest client p99 correction reached 0.51 m. Replay peaked at 12.92 ms with impairment and 15.62 ms direct, missing 4 ms. No forced reconnect in these runs. |
| Authoring parity and 1,000 reversible operations | Earlier parity and randomized undo tests passed. New MCP, Studio undo and explicit adoption rehearsal passed. |
| Cached ≤1 s, first 8 MB at 50 Mbit/s ≤2.5 s | Earlier local proxy medians 0.468 and 2.169 s. Five visits per condition, no tail inference. New demo has a different size and was not rate limited. |
| Account-free creation, offline installation and play | Extracted software with a system-only PATH, no repository inputs, successful edit/export/install/replay. A genuinely disconnected independent test is pending. |

Other misses carry forward. The earlier solids memory counter is unstable. Phase 3 particles took 1.5 ms against 1 ms. The first cold frame, input, sound and hardware matrix need follow-up. Phase 6 measured 12 ms for copying, 14–20 ms for search at scale. Screen readers are not connected. Launcher measured 46.5 MB private just after releasing its graphics owner against a 30 MB estimate. Neither engine timing nor Studio parity proves usability.

### Compatible-set recommendation

Keep ABI 0.4 while refining migration of saved table fields and game inputs. Keep network v0 scoped to its exact engine line while reviewing replay, resumption and the implications of changing replication. Keep projects and cooked levels v0 while establishing text upgrades and ensuring old levels can be rebuilt. Keep package and invitation v0 until key recovery, new runtime selection and old-reader tests are settled. Keep saves provisional and defer hub tickets and APIs. D-0019 requires independent game evidence before version 1. Do not assign new version promises based on variants of one arena.

Retain wgpu and Rapier provisionally. The reference GPU and authority are within several measured budgets, but integrated graphics and replay spikes need data. Keep Rust as the only supported source language pending independent creator feedback. Windows 11 x64 is a test baseline, not a hardware minimum. Do not begin the broader optimization campaign.

### Verification record

- On the final product branches, `dev check --all` and `dev verify` exited 0 with the expected Phase 6 lock difference. Normal Rust suites passed 381 tests across six repositories. Twelve Python test groups passed. The dedicated slow and GPU passes added 4 and 69 tests respectively. Empty groups were not counted. No interactive group ran.
- An earlier full run exposed a missing community entry, incomplete test fixture copies and [one WARP process failure](phase-8-review.md#phase-8-evidence-and-follow-up). Five repeated runs of the affected binary and the later full run passed. No startup exception was explained away. The ttf-parser maintenance warning and split cc, libc, rustix and smallvec versions remain.
- Every component completed independent Windows verification in an empty temporary parent using local Git mirrors, a populated registry cache and new Cargo targets. The Engine run exposed missing debug line tables and the Launcher formatter originally crossed into unrelated SDK samples. Both failures were reproduced and corrected. Cold builds were performed during the revisions, including earlier setup script versions for Studio and Engine. The final source trees received integrated verification. The staged set also passed fresh bootstrap, dependency graph, local artwork and navigation checks. No external runner or published clone was used.
- Local ZIPs passed checksum verification and the extracted smoke test twice, including offline replay, operator startup, opening and editing a project, export, installation and undo. Reassembly from identical inputs reproduced all four ZIP hashes. The local-only test signer is disposable. The release guard refused the old Phase 6 integration lock before network access. The six-component lock was written after owner approval.
- All 21 Actions workflow files passed actionlint 1.7.9 locally. The repository and branch administration policy was exercised against a stand-in. The controlled propagation test in `tests/test_propagation.py` showed a feature branch had no effect, a mixed set failed, an engine change propagated to Studio and Launcher, an incompatible compilation failed and the earlier set could be restored. See the live verification runs in each repository and the [release channel](https://github.com/RubrixProject/rubrix/releases) for distribution status.
