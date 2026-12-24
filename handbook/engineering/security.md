# Security

The normal case is code and files from strangers. Design every border as if the other side were hostile.

## Borders

| Border | What crosses it | Rules |
|---|---|---|
| Game module → engine | Tables, commands, log text | Check every address, length and value. Limit amounts. Never call back into the game |
| Game process → launcher or server | Messages, checkpoints, network traffic | Fixed formats, size limits, deadlines. Assume the process was taken over |
| Network → server | Inputs, requests | The server decides. Check rights and rates. Limit work per message |
| Package → everything | Module, assets, manifest | Check hashes and sizes before opening. Parsers run in a restricted process where possible |
| Hub → launcher | Catalogue, tickets, packages | Never native code. An unknown hub causes a warning |
| AI tool → authoring core | Operations, file imports | Separate permissions, everything undoable, publishing asks a person |
| Browser → hub | Requests | Ordinary web security. Written down when the hub is specified |

**Two barriers.** WebAssembly and the process sandbox must each hold alone. Never weaken one because the other exists.

**Hard rules**
- Machine code is loaded only from the local cache, never from a network, package or hub.
- The launcher holds the login token. No game process ever sees it.
- A game sees a player id made for that game, not the account.
- A game process gets no new permission without a decision record.
- Security fixes for Wasmtime are adopted at once. `dev deps --advisories` finds them.

**New parser or protocol?** It needs size limits, a version, tests with damaged input, and later fuzzing. Parsers of downloaded data are the first place an attacker looks.

## Secrets and personal data

- Nothing secret in Git: no keys, tokens, passwords, private addresses, or paths from a user folder. The commit hook looks for them, but it does not find everything.
- Local settings go into `dev.local.toml` in the main folder, outside every repository.
- If a secret was committed, replacing it at its source is the only cure. Removing the commit is not enough.
- Test data is invented.
- The research archive stays local.

## Portable games

The account that exports a game owns the private signing key. Keep it outside repositories, web roots, player libraries and backups of a project. A title, creator name or LAN advertisement never proves identity. A recipient can compare the displayed fingerprint with the creator. See [D-0035](../decisions/0035-portable-releases.md), `launcher/docs/design.md` and `contracts/docs/packages.md`. Local runtime installation requires a trusted channel independent of packages. Receiving a game can never request native export.

## Reporting a problem

Use GitHub private vulnerability reporting on the affected repository. The owner handles triage. While repositories are private, use a private report to the owner. Never put secrets, private invitations or exploit details in public issues. See [release gates](going-public.md).
