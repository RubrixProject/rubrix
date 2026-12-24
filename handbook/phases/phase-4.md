# Phase 4: multiplayer

**State:** implemented on Windows. **Repositories:** `contracts`, `sdk`, `engine` and `workspace`. See [results](#result) and [how to host or join](phase-4-session.md).

You can start with this page alone. It is written for somebody who knows Rust and has made a small game before.

## In one paragraph

Phase 3 lets one person play. In this phase sixteen people play together, through a bad connection, on a server that costs little. The server runs the game and is always right. Each player receives what is near them, and sees their own character move at once, although the server is 100 ms away. The greatest risk comes first: our physics lives outside of the game module, and nobody has shown yet that such a character can be moved ahead of the server and corrected afterwards without looking bad.

**Why now.** Everything after this phase, from packages to the hub, exists so that people can play together. If correction does not work, the interface for games has to change, and that gets more expensive with every game.

## Read before you start

| Page | Why |
|---|---|
| `engine/docs/networking.md`, `contracts/docs/later-contracts.md` ("Network protocol") | The design so far |
| `engine/docs/player-process.md` | Which process may do what. No game process has a network |
| `engine/docs/physics.md` | Characters, and what a copy of the state costs |
| `contracts/docs/game-interface.md`, `sdk/docs/design.md` | What a game can say and hear today. You extend both |
| [Decisions](../decisions/README.md) D-0004, D-0006, D-0008, D-0011, D-0012, D-0013, D-0029 | The reasons |
| [Testing](../engineering/testing.md), [performance](../engineering/performance.md), [security](../engineering/security.md), `contracts/docs/changing-a-contract.md` | Rules, one page each |
| [Phase 3](phase-3.md), "Result" | What was missed, and what a person has not seen yet |

## Scope agreed for Rubrix

Use the same headless authority for a local developer, a LAN host who plays through a normal client and a future independent or managed server. Everyone brings the same game. No account or official service is involved. Discovery, downloads and launcher integration belong to Phase 7. Automated connections stay on loopback. No Linux distribution or rented machine is authorised here.

The first default Rubrix character belongs in this phase. Animate an original block humanoid locally from movement, with idle, walk, run, takeoff, fall and landing. Preserve the controller and never send limb transforms. Leave polish for Phase 8 and skeletal animation, IK and customisation for Phase 11.

## What must exist at the end

1. **A server program** without graphics: one network address, several rooms, one restricted process for each room.
2. **Network protocol version 0** as a contract, with a page and tests for its layout.
3. **Replication:** tables marked `replicated` reach the players that are near, only what changed, within a budget.
4. **A client** that shows the game of a server: smooth movement of others, and prediction and correction of the own character.
5. **Requests** from players to the game, and **events** from the game to players. Both arrive exactly once and in order.
6. **Reconnect** after a lost connection, as the same player.
7. **A network simulator** with delay, jitter, loss, reordering and a fixed random seed.
8. **`dev serve <game>`:** a server with simulated players. `dev play <game> --join <address>` for people.
9. **`playground` for several people,** with things that everybody pushes and throws.
10. **The same server on Linux,** with a sandbox (see "Linux").

## Technical requirements

### Who does what

```
 CLIENT                                          SERVER
 trusted program: connection                     trusted program: one endpoint, all rooms
   |  sealed pieces, not opened here               |  sealed pieces, not opened here
 game process (restricted): window, prediction   room (restricted): game, physics, replication
```

- **Only the trusted programs have a network.** They know who is connected, how much arrives, and nothing about tables. Whatever comes from the other side is opened in a restricted process, because parsing hostile data is the most dangerous thing we do.
- **A crate for the protocol without any input or output:** packets and time go in, packets come out. So the same code runs on `quinn`, on the simulator, and with a clock that a test turns by hand.
- `quinn` stays inside one crate, which only the trusted programs contain. The process of a game does not grow by it.
- **Rooms share one endpoint** and send in groups.

### Replication

- It works from the tables. A creator writes `replicated` and nothing else. How far a table is seen, and which rows matter more, are marks with good defaults.
- **For each player:** which rows are near, what changed since the state that this player has confirmed, and what fits into the budget. What does not fit waits and becomes more important with time, so nothing starves.
- A row that belongs to a player (`Player`) can be marked so that only this player gets it. A table without `replicated` never leaves the server, and a test looks for its values in all packets.
- Places and directions are sent with fewer bits than they have. Write down how much is lost.
- Cost follows what changed and what is near, not how many rows exist.
- Rows have a short number on the wire that is valid for one session.

### Time and movement of others

- The client follows the clock of the server slowly. `player::clock` does this for ticks already.
- Others are shown a little in the past, so that there are always two states to move between. How far depends on the jitter.
- When states are missing, movement goes on for a short moment and then stops, instead of jumping.

### Prediction

- **Only the own character,** and what it touches directly if that is cheap. Everything else is what the server says.
- **What moves the character ahead is open. Find it out first** (package 4.1). The game decides from the input where a character walks, so the client needs its rules. Proposal: the client has the module anyway, so it runs the ordinary tick with the rows it knows and the input of its own player, and keeps only the rows of that player. It costs creators nothing, and mistakes are corrected by the server. The alternative is a function of its own for this in the SDK.
- **Correction:** go back to the state that the server confirmed, repeat the inputs since then, and let the difference disappear over some pictures. At 100 ms delay these are about 8 ticks.
- Server and client may calculate slightly differently, for example on another processor. That must only cost small corrections. Do not promise equal bits, and do not turn on `enhanced-determinism` before a measurement says that it is needed.

### Inputs, requests, events

- Inputs repeat the last few ticks, so that a lost packet does no harm.
- **The server uses one input per tick and player.** Whoever sends more does not become faster. If none arrives, the last one counts for a short time and then nothing is pressed.
- Requests have a size, a rate and a type that the game declared. A request that does not fit is refused before the game sees it.
- A player gets a number from the server and a secret for coming back. There are no accounts, and nothing in it says who somebody is.

### Address and encryption

- The server makes its own certificate. Its fingerprint is part of the address that people pass on, so no authority is needed (D-0017). Tickets of a hub come later.

### Linux

- Namespaces, seccomp and Landlock, behind the same interface as on Windows. The list of what is forbidden is the one of Phase 1, with the same hostile tests.
- **There is no Linux on the reference PC.** WSL is installed there, but without a distribution. Installing one, or renting a machine, needs the permission of the user. The owner declined both for this phase. If it stays closed, this part is reported as missing, and untrusted games stay refused on Linux.

## Order of work

Each package ends with working, tested code and a commit. Do not start the next one with failing checks.

| Package | Content | Finished when |
|---|---|---|
| **4.1 The risk** | Simulator, protocol crate with inputs and whole tables, no `quinn`. A character of `playground` in two places of one test program: predicted here, corrected from there, with delay and loss | Criteria 1 and 2 with one player. The way of prediction is written down as a decision |
| **4.2 Rooms** | `quinn`, server program, several rooms, joining, `dev serve`, `dev play --join` | Two players in two processes play over the loopback address |
| **4.3 Replication** | Distance, changes, budget, fewer bits, moving others smoothly | Criteria 3, 4 and 6 |
| **4.4 Requests, events, reconnect** | Interface 0.4, SDK, `playground` for several people | Criteria 7 and 8 |
| **4.5 Hostile sides** | Clients against the server, servers against a client | Criterion 9 |
| **4.6 Linux** | Sandbox, server, measurements there | Criterion 10 |
| **4.7 Finish** | Measurements, documentation, revisions recorded | All criteria |

4.6 is independent of 4.3 to 4.5.

## Suggested crates

All in `engine`, except the first. Change names or borders if you find something better, and say why in the commit.

| Crate | Content |
|---|---|
| `network` in `contracts` | Protocol version 0: messages, limits, checks, and a test for the layout |
| `replication` | State for each player, budget, prediction, clock. No input or output, no graphics |
| `transport` | The only one that knows `quinn`, and the simulator beside it |
| `server` | The program: endpoint, rooms, supervision |

Expected outside dependencies: `quinn` 0.11 with `rustls` and `tokio`. Each goes into `workspace/deps.toml` first (D-0026). **Look at the licences of everything they bring before you write code.** In Phase 3 one of `kira`'s was not allowed, and we had to replace it.

## Criteria

On the reference PC, release build, inside the sandbox, sample `playground`, unless stated otherwise. "Bad connection" means 100 ms from one side to the other and back, 20 ms jitter and 2 percent loss in each direction, from the simulator with a fixed seed. Record how each was shown.

| No. | Criterion |
|---|---|
| 1 | With a bad connection, a key moves the own character within 50 ms (median), as without a network |
| 2 | With a bad connection, a recorded walk through the course of Phase 3 reaches its end. Corrections move the character by less than 5 cm in 99 of 100 cases, as long as nobody else pushes it. A correction costs at most 4 ms |
| 3 | 16 players with a bad connection need at most 128 kbit/s each, with everything that the protocol adds, while they walk and throw |
| 4 | Others move evenly: in 99 of 100 pictures no jump and no stop, at most 200 ms behind the server |
| 5 | 64 players in one room without errors. Say how much traffic and processor time they need. There is no limit for this one |
| 6 | A room with 16 players and 100,000 solid objects takes at most 40 MB, and the tick with physics and replication at most a third of its time |
| 7 | A connection that is gone for 10 s comes back as the same player with the same things. When the process of a room dies, everybody goes on within 3 s |
| 8 | Requests and events arrive exactly once and in order, with 20 percent loss |
| 9 | Broken packets, floods, inputs from the future, too many inputs, huge requests, a thousand half-open connections, and somebody who never confirms anything harm only the one who sends them. The same for a hostile server against its client. Tables that are not replicated never appear in a packet |
| 10 | The server on Linux passes the same hostile tests, and its memory and processor time are measured |
| 11 | Ten rooms in one server program do not disturb each other. Processor time and memory for each are measured |
| 12 | A server contains no window, sound or graphics. The process of a game contains no network library |

Numbers are goals of a feasibility demonstration. A missed one is a result, not a reason for weeks of tuning.

**If 1 or 2 fails,** predict less: first without the things that a character touches, then only its movement without jumps. If that looks bad too, write down what the module would have to do itself, and propose a decision. **If 3 fails,** look at what is sent: usually too many bits for resting things. **If 6 fails,** share the solid scenery between rooms, or compress it.

## Good to know

- **Windows asks about its firewall** as soon as a program listens on anything but the loopback address. That is a window on the desktop. So automated work only uses `127.0.0.1`, and a real network is a session with a person.
- `Player` exists as a role already, inputs carry the number of a player, and `playground` gives every player a figure. So several players can be tried without any network on the first day.
- The supervisor and its pipe take 0.04 ms per tick. A client needs about that much for both directions.
- A checkpoint of a game takes 0.26 ms to save and 1.3 ms to restore at 7.7 MB. `playground` has far less, so going back is mostly the price of physics: 2.2 ms for an exact copy of 300 bodies, which is why only few bodies can be predicted.
- A server with `playground`, one player, 1,000 bodies and 100,000 solid objects needs 32 MB before it has any network. So criterion 6 leaves about 8 MB for 16 players.
- After a restart from a checkpoint, bodies are made again from their rows and are not equal bit for bit. Clients must live with that.
- Everything that waits has a deadline. This matters more with a network, so keep it.

## Not in this phase

Accounts, hub, matchmaking, tickets, voice, chat, lag compensation, rollback of whole games, vehicles, servers that share a world, saving of players, packages, downloading a game from the server, general skeletal animation. Do not prepare for them beyond what this page says.

## Working rules

- **The desktop belongs to the user.** Simulated players have no window. Tests with a picture draw it without one.
- **Time.** Tests turn the clock by hand where they can, so that ten minutes of play take seconds.
- **Storage.** Expect `build/` to grow by about 1 GB (estimate).
- **Measurements** need a quiet computer. Say how many players, which connection, and which seed.
- **You decide:** crate borders, wire format, distances, rates, how others are smoothed. **Ask first:** anything that contradicts an accepted decision, a new permission for the process of a game, installing Linux or renting a machine, and any traffic that leaves the computer.

## Report at the end

1. A section "Result" on this page: each criterion with number, command and verdict. Missed ones are named first.
2. New numbers in [evidence](../evidence.md), D-0012 confirmed or changed, answered [open questions](../open-questions.md) removed.
3. `STATUS.md` of the changed repositories, [status](../status.md) set to the next phase.
4. `dev verify`, then `dev lock write`.
5. A specification for Phase 5 in the same form.

## Result

**Open first.** Linux sandbox and measurements are missing. No Linux installation or rented host was authorised. A physical LAN session, internet path, additional hardware and human input checks remain unverified. A brief Phase 3 play session was positive with intermittent focus or capture trouble. Windows now ignores queued input after focus loss and only hides the cursor after a successful grab. The [manual checklist](phase-3-session.md) remains open.

The [measurements](../evidence.md#multiplayer-phase-4) use release binaries, restricted processes and one Windows PC. Tests used local sockets or a hand-driven clock as indicated. The simulator uses seed 73 plus the client index and 101 more in the reverse direction, except the recorded course which uses 73 and 97. Use the same build and game on each machine.

| No. | Verdict | What was checked |
|---|---|---|
| 10 | **Missing** | No Linux system. Untrusted games are still refused there |
| 4 | **Qualified** | The 16-player runs sampled one other walking character on every client's simulated picture tick. At least 99.3% of samples met both conditions. The estimated delay sometimes exceeded 200 ms, reaching 226 ms. These are pose measurements, not a human judgement or 16 displayed windows |
| 1 | Met in an off-monitor window | `dev play playground --join "IP:port#fingerprint" --away 1280x720 --silent --rate 60 --taps --seed 73 --lag 100 --jitter 20 --loss 2 --ticks 900` against a separate `dev serve playground --seed 73`. Taps went into the controls, never the operating system |
| 2 | Met on the recorded course | In engine run `cargo test --workspace --release --test course_online -- --ignored --nocapture`. Two restricted processes, hand-driven time, delayed ordered lifecycle traffic and impaired datagrams. The p99 correction was 4.46 mm and the longest replay took 1.296 ms. All 14 coins, first motion on input tick 32. See D-0031 |
| 3 | Met on loopback | `dev serve playground --players 16 --ticks 1800 --count 100000 --lag 100 --jitter 20 --loss 2 --seed 73`. Real UDP before QUIC recovery. Clients walked, jumped, threw and requested colour changes |
| 5 | Met for connection and simulation | `dev serve playground --players 64 --ticks 1200 --seed 73`, normal loopback. This is not a 64-player smoothness target |
| 6 | Met for the room | Same as 3, 100,000 solid scenery objects. Timings include module, physics, replication and pipe exchanges. Memory is the restricted room alone |
| 7 | Met for tested state | `session` with two clients, `--pause 10 --ticks 960`. One returned with the same id, character row and colour. In ten rooms with eleven clients, ending the first room's restricted process restored both occupants. No durable inventory or cross-crash delivery guarantee |
| 8 | Met on a live connection | `both_stream_directions_are_ordered_despite_loss` sent 192 numbered requests and 192 replies once in order over actual QUIC at 20% simulated UDP loss per direction. The playground also exercised the full module request and event path |
| 9 | Passed bounded cases | `dev test engine --all` includes bad lengths, illegal values, stale and future intent, repeated input, size and rate limits, a flood beside a healthy player, 1,000 incomplete handshakes beside an established connection, a silent recipient, private sentinels, range and owner filtering and hostile server rows. This is not a security audit |
| 11 | Met in this workload | `dev serve playground --rooms 10 --players 10 --ticks 710 --seed 73`, then eleven players with one worker ended deliberately. Other rooms stayed alive |
| 12 | Met | `servers_contain_no_graphics` examines the full dependency trees including the server and checks both restricted programs for transport libraries |

**Additional character work.** The same animated character appears locally and remotely. The stage uses eleven rigid pieces, ground and vertical speed, and distance-based stride. Collision remains a capsule. An image check covers the lit face and jump on all three backends. A separate three-client run was captured offscreen. See the [session](phase-4-session.md). Full skeletal work belongs to Phase 11.

**Implementation decisions.** [D-0012](../decisions/0012-quic-and-own-replication.md) stands and [D-0031](../decisions/0031-prediction.md) records the prediction choice. Interface 0.4 was needed during the first replay so that it could run movement from partial rows. Room replication, the clock and the controller run inside the sandbox. The simulator lives with the supervisor so both the fast replay and the socket proxy can use it without linking the runtime into the endpoint. See `engine/docs/networking.md` for bounds and failure cases. The [next specification](phase-5.md) is a handoff only.

**Checks.** The workspace checks, full verification, dependent tests, GPU suite, slow suite and benchmark comparison passed in the task checkout. The advisory check still warns that the existing font dependency `ttf-parser` is unmaintained. The updated block silhouette required a new arena reference, compared on WARP, DX12 and Vulkan with the same tolerances. The `arena` module is 101,819 bytes, above 100,000. A separate two-client run of that sample confirmed that the replication path also works without a predicted capsule.
