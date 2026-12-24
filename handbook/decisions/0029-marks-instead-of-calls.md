# D-0029: Marked columns say what the engine does, questions are answered in the next tick

**Status:** accepted. **Evidence:** the sample `playground` uses all of it since [Phase 3](../phases/phase-3.md#result), and nothing in it needed an answer sooner. No outside author has tried it yet. **Applies to:** contracts, sdk, engine. **Details:** `contracts/docs/game-interface.md`.

**Decision.** Bodies, characters, cameras and words on the screen are rows with marked columns, as visible rows are. The engine compares rows after every tick and follows them. It writes moved places, turns and speeds back before the next tick. Only what has no duration is a command: sounds, effects, and questions such as "what is in this direction". Answers arrive with the next tick.

- Physics makes 60 steps per second. A game says in its description whether it ticks 60, 30 or 20 times.
- A game sees actions with a fixed meaning and the direction in which a player looks, never keys.
- The camera belongs to the player and is placed for every picture. A row only says what it follows.

**Why.** Everything that lasts is in the tables. So saving, reloading, restarting after a crash and later sending to players need no code of their own for bodies or cameras, and nothing can get lost between two copies of the truth. It also keeps D-0004: a game never calls into the engine, and equal inboxes give equal games.

**What it costs.** Answers are one tick old: 17 ms at 60 ticks, 50 ms at 20. Every row with a body is compared in every tick. A row has no place for what physics keeps to itself, such as which bodies sleep, so after a restart piles settle once more.

**Rejected.** Commands that create and remove bodies: after a crash, a reload or a lost message both sides disagree about what exists. Calls into the engine during a tick: faster answers, but the game then depends on what the engine does at that moment.

**Reconsider if** authors cannot build something that players expect because an answer comes a tick too late.
