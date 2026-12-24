# D-0023: The `dev` tool is Python without extra packages

**Status:** accepted. **Applies to:** workspace.

**Decision.** `workspace/tool/` uses Python 3.11 or newer and its standard library only.

**Why.** The tool decides what gets built, cleaned and repaired, so it must not depend on a build. It has to work when the toolchain is broken, when `build/` was deleted, and while several sessions run it. A Rust program would need compiling first and cannot replace itself on Windows while it runs. Start-up is about 0.1 s.

**Rejected.** A Rust `xtask`: for the reasons above. `just` or `make`: another install, and still scripts underneath. PowerShell: weak on other systems.

**Reconsider when.** The tool grows into something creators use. That is the creator command line, which is part of `studio` and written in Rust.
