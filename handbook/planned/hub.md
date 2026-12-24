# Hub (design)

Planned for the time after the prototype, repository `hub`, intended licence AGPL-3.0-or-later. Decisions: D-0016, D-0017, D-0018. Nothing here is built.

One program that serves website, catalogue, accounts and downloads. Anyone can run it: one executable and one data folder.

- **Technology:** `axum`, SQLite, files in a folder or in S3-compatible storage. HTML is rendered by the program, with small TypeScript parts and no second runtime.
- **One public API** for website, launcher, command line and other sites. Its types come from `contracts` and are generated for TypeScript.
- **Publishing:** the creator's computer builds and signs. Only missing files are uploaded. The hub checks hashes, sizes, allowed imports, and that module and schemas are valid. It never runs a game and never compiles for players.
- **Versions** stay reachable after an update.
- **Accounts** belong to one hub. Everything can be exported.
- **Matchmaking** starts as one query: the nearest room with free places. It becomes a service only when that fails.
- **Game servers** are separate processes and may run anywhere. A server can announce itself to a hub, but does not have to.
- **Compatibility:** a public test set tells independent hosts whether their hub fits.

## The official hub

- It competes on service: fast downloads, discovery, moderation, hosting with one click, statistics, crash reports. Never by locking anybody in.
- Each of these uses the public API that independent hubs can use too.
- Possible income: managed servers, storage, build machines, statistics, support, sponsors. Never royalties on the engine. Donations alone are not a plan.

**Cost (estimate).** A small rented server for 5 to 9 euros a month should carry roughly 8 to 10 rooms with 16 players. Files belong in storage without traffic fees.

**Before any official upload is possible:** legal advice on accounts, children and strangers' content, and working moderation.
