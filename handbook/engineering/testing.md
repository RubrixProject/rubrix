# Testing

The goal is to find out quickly whether a change works. Few strong tests beat many weak ones.

## Which checks when

| Level | Command | When |
|---|---|---|
| 1. Fast checks | `dev check` | While working, and before every commit |
| 2. Tests of what changed | `dev test` | Before every commit that changes code |
| 3. Users of an interface | `dev check --dependents`, `dev test --dependents` | When a crate changed that another repository uses. `dev` tells you |
| 4. Special groups | `dev test --suite slow` or `gpu` | When you touched what they cover |
| 5. Speed | `dev bench` | When you touched per-frame or per-tick code, and at the end of a phase |
| 6. Everything | `dev verify` | At the end of a phase, before a release. Not for small changes |

`dev` compares with the main branch, finds the changed crates and everything that uses them, and leaves out the rest. Changed documents never cause a build. `--plan` shows what would run.

## Groups of tests

Normal tests are fast, need no graphics card, and run in any order at the same time. Others carry `#[ignore]` and live in a module named after their group:

| Module | For | Runs with |
|---|---|---|
| `slow` | More than about two seconds | `dev test --suite slow` |
| `gpu` | A real graphics card | `dev test --suite gpu` |
| `interactive` | A visible window or a person | `dev test --suite interactive`, and only after telling the user |

```rust
#[cfg(test)]
mod gpu {
    #[test]
    #[ignore = "needs a graphics card"]
    fn culling_matches_the_reference_image() { /* ... */ }
}
```

## Never disturb the desktop

The computer is in use while tests run. Automated work must not open visible windows, take the focus, move the mouse, press keys, change display settings, play sounds, or open dialogs.

| Need | Do this |
|---|---|
| Game logic, server, authoring | Run without graphics (D-0013) |
| Pictures | Render offscreen into a texture. WARP works without the graphics card |
| Video | Render frames offscreen at a fixed time step, encode from files |
| Input | From a recording (`--input <file>`), or into `window::Controls`. Never into the operating system |
| Window behaviour | A window outside every monitor, shown without activation: `dev play <game> --away 1280x720` |
| Sound | Render into a buffer, or play silence |
| Several players | Simulated clients in one or more background processes |
| Speed | Read timings and counters from the engine as data |

If something needs a visible window, put it in the `interactive` group, keep it short, and say what will happen before it starts. `dev` starts programs without console windows, below normal priority, and with crash dialogs switched off.

**Every program we write follows from this:** it can run without a window, take its input from files or pipes, print results as JSON, end by itself, and return a meaningful exit code.

## A test must be able to fail

A test that never failed proves nothing. Two examples from the research: a parity test with empty input that hid bugs in another project, and our own window test that read black everywhere until a control run exposed it.

- See a new test fail once: break the code on purpose, or run it before the correction.
- Test behaviour that a user would notice, not private details.
- A check for "not allowed" also shows that the same action works where it is allowed.
- A comparison of two implementations uses real, varied input.
- Never weaken or skip a test to get a pass. If it is wrong, correct it and say so.

## Useful kinds of tests

- **Replay:** same inputs, same result, bit for bit. Best value for simulation code.
- **Image comparison** on DX12, Vulkan and WARP, with a small tolerance and a stored reference.
- **Hostile input:** broken modules, packages, messages and files.
- **Undo:** random operations and back again give identical bytes.
- **Old versions:** files and games of earlier versions still load.

## Tests that need files, ports or time

Write below `build/` or into a temporary folder. Let the system choose the port (port 0). Where a fixed port is needed, start at `DEV_PORT_BASE`. Do not wait with `sleep`, wait for the event. Every wait has a limit.
