# Rubrix

Rubrix Engine runs portable games written with rubrix-sdk. Rubrix Studio is the planned editor. Rubrix Hub will provide discovery and community services. A player can host a game without operating a hub.

An open platform where people make, share, host and play games together. Creators write fast, safe code. Players start a game with one click. Nobody depends on a single company.

## The whole product

Native engine · sandboxed runtime · player and launcher · visual Studio · authoring without a window, for scripts and AI tools · SDK and command line · multiplayer and dedicated servers · self-hosting of games and hubs · website for discovery · asset pipeline · documentation · community.

It is built in order of risk, not all at once. See the [roadmap](roadmap.md).

## What guides us

1. **Safe by construction.** A stranger's game cannot harm the player, even with a bug in one layer.
2. **Low overhead.** Cheap computers and small servers count. Every subsystem has a [budget](targets.md).
3. **Independent.** Creating, hosting and playing work without us, without an account and offline. Games can be exported and sold.
4. **Everything can be automated.** What a person can do in Studio, a script or an AI tool can do without a window.
5. **Small things stay small.** A simple multiplayer game is one short file.
6. **Honest numbers.** Measured results, limits and failures are stated plainly.

## Creators should see something like this

None of this exists yet. It shows the size a simple task should have. `kit` is a placeholder name.

```rust
#[table(replicated, saved)]
struct Coin { pos: Vec3, value: u32 }

impl Game for Arena {
    fn tick(&mut self, w: &mut World) {
        for player in w.players() {
            let hero = w.character(player);
            w.walk(hero, w.input(player).stick * 6.0);
            let here = w.position(hero);
            for coin in self.coins.take_if(|c| c.pos.distance(here) < 1.5) {
                self.scores.of(player).points += coin.value;
            }
        }
    }
}
```

```bash
kit new arena --template coins && cd arena && kit dev    # runs, reloads when you save
kit test                                                 # simulated players, delay and loss
kit render level1 --camera overview -o after.png         # no window
kit pack -o arena.game                                   # one file, share it anywhere
```

The word `replicated` is the whole network code of this game.

## What makes it different

Each piece exists somewhere already. As of December 2026 we found no project that combines sandboxed compiled gameplay, compilation on the player's computer, a self-hosted hub, a permissive licence, and scene work without editor, account or graphics card. That describes the projects we looked at. It is not proof of uniqueness.
