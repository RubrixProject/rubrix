# Parallel work

Several sessions, people or agents can work on this computer at the same time.

## Where to work

| Situation | Do this |
|---|---|
| One session | Work in the main folder |
| Two sessions in different repositories, small changes | Both in the main folder |
| Two sessions in the same repository | One of them in a task checkout |
| Work that builds for long, or changes several repositories | A task checkout |

**Start agents in the main folder or in the folder of the task,** not deeper. Some tools may only write below the folder they started in, and builds write to `build/`. Starting inside a repository works too if the tool may write to `../build`. The instructions are found either way: Claude Code reads the `CLAUDE.md` files of all parent folders, and every `AGENTS.md` in a repository points to the shared one.

**Never** have two checkouts build into the same folder. Cargo then runs the wrong program without any warning (D-0022). `dev task` takes care of this.

## Task checkouts

    dev task new lod-culling --repos engine            one repository on its own branch
    dev task new input-events --repos contracts,sdk,engine
    dev task list
    dev task remove lod-culling                        refuses if work would be lost

`tasks/lod-culling/` looks exactly like the main folder: same repositories, same `AGENTS.md`, same `dev`. Start the session there. The named repositories are on a branch called `lod-culling`. The others are for reading, and the commit hook refuses changes in them.

Each task has its own `build/` folder and its own block of 100 ports. Building there starts from zero once, so do not create tasks for tiny changes. It also uses half of the processor threads.

## Shared interfaces

Interfaces are where parallel work collides. Therefore:

1. **One session at a time changes a contract.** "In progress" in `contracts/STATUS.md` names it. Look there first.
2. Prefer additions. They break nobody, and other sessions can continue.
3. A breaking change is done in one task checkout with all affected repositories, and merged in the order contracts, sdk, engine, others.
4. Then `dev verify` and `dev lock write` record the new set.

Details: `contracts/docs/changing-a-contract.md`.

## Merging back

In the main folder: `git -C engine merge lod-culling`, then `dev check engine` and `dev test engine`, then `dev task remove lod-culling`. If `main` moved on, merge it into the branch first and test there.

## Sharing the computer

- Two builds in one folder with the same profile wait for each other. That is normal: "Blocking waiting for file lock on build directory".
- `dev` runs builds below normal priority.
- 16 GB of memory carry two builds at once, not four.
- Measure speed only while nothing else runs, and say so if you cannot be sure.
- Local servers use ports from `DEV_PORT_BASE` upwards. `dev status` shows the block. Tests take any free port.
- Temporary files belong into `build/tmp/` of your own checkout.

## Other people's changes

If you find changes that are not yours: leave them, mention them, and work around them. Never use `git stash`, `git reset`, `git checkout -- .` or `git clean` in the main folder.
