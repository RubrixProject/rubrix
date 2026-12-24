# D-0017: Games are packages that work without us

**Status:** accepted. Version 0 is in `contracts/docs/packages.md`. **Applies to:** contracts, engine, launcher, hub.

**Decision.** A game version is one signed set of files, each named by its hash (BLAKE3): module, assets, table schemas, manifest. It can be downloaded from any hub, copied as a file, or opened offline. The same source can also be exported as an ordinary native program without sandbox, hub or account.

**What must stay true**
- Creating, testing and playing need no account and no network.
- A server needs one program and one folder.
- The launcher accepts any hub address.
- A changed native engine never installs itself because someone joined a server. The user installs it like any other program.
- Accounts, games and saves can be exported.

**Rejected.** Anything that only works with an official service.
