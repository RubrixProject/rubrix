# Contributing

For people and coding agents alike.

## One change

1. Read `STATUS.md` and `AGENTS.md` of the repository. Know what "finished" means before you start.
2. Work on a branch or in a task checkout if the change takes more than one commit ([parallel work](parallel-work.md)).
3. `dev check` and `dev test` while you work.
4. Update documents that became wrong, and `STATUS.md`, in the same commit.
5. Open a pull request. CI and the relevant human reviews must pass before integration. Read [independent development](develop.md) for the commands in a single clone.

**Commits** are small and complete. The first line says what changes for the reader, in the imperative, up to about 70 characters: `Refuse modules with overlapping tables`. The body says why, if that is not obvious. No ticket numbers or prefixes are needed.

**Sign off** with `git commit -s`. It adds a line that says you may contribute this work under the project's licence ([Developer Certificate of Origin](https://developercertificate.org/)). Whoever makes the commit is responsible for its content, also when an AI tool wrote it. A hook reminds you.

**Commit address.** Commits will be public one day. Use a no-reply address: put `commit_email` into `dev.local.toml` and run `dev bootstrap`.

## Working with AI tools

- Read by a person before merging: `unsafe` code, sandbox, package loading, everything that handles keys or logins.
- Everything else must be verifiable by a command. If a change cannot be checked that way, say so.
- Do not copy code from projects with an unsuitable licence, and name the source if you adopt permitted code.
- Nothing enters the engine before a phase or its test game needs it.

## Documents

- Plain words, short sentences, the result first. Explain why, not only what.
- One place for each fact ([handbook](../README.md#how-certain-is-a-statement)). Link inside a repository. Write other repositories as `engine/docs/runtime.md`, because links between repositories break on GitHub. `dev check` tests both.
- `AGENTS.md` stays under one page. Details go into `docs/`.
- Mark numbers as measured, target or estimate.

## Unfinished work

Stop in a state that somebody else can pick up. Fill in "In progress" in `STATUS.md` with these four points:

> **Branch** and what it is for. **Done** so far, with how it was checked. **Next** step, concrete enough to start. **Known problems** and ideas already tried.

That is the complete handoff. No other document is needed.
