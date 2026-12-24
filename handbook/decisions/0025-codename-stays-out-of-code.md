# D-0025: The codename stays out of code and formats

**Status:** replaced by [D-0030](0030-rubrix.md). **Applies to:** all repositories.

**Decision.** "Rublox" appears in `workspace.toml` and in a few documents for people. It never appears in crate names, repository names, file extensions, protocol identifiers, environment variables or folder names that a program creates. Repositories and crates are named after what they do. Where a program must show a name, it reads one constant.

**Why.** The name will change before the first public release.

**On release day.** Crates that are published get the final name as prefix. `[lib] name` keeps the short name, so source code does not change.
