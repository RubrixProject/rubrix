# Build and storage

Reasons: D-0021 and D-0022. Measurements: [evidence](../evidence.md#building-this-project).

## How building works

- Every repository is its own Cargo workspace. Plain `cargo` commands work in each of them.
- `.cargo/config.toml` in the main folder sends all output to `build/cargo/` and includes the shared settings from `workspace/cargo/config.toml`.
- Dependencies from outside are compiled once for all repositories, as long as version, features and profile are the same. `deps.toml` and `dev deps` keep them the same.
- `rust-toolchain.toml` selects the same compiler everywhere.

| Setting | Value | Why |
|---|---|---|
| Debug information, our crates | Line tables only | Readable crash reports, much smaller files |
| Debug information, dependencies | None | The largest and least used files |
| Optimisation, dependencies | `opt-level = 2` in development too | A compiler, physics and graphics library without optimisation makes tests crawl |
| Optimisation, our crates | None in development | Fastest rebuild |
| Linker | Default | `rust-lld` was slower here |
| Incremental builds | Cargo's default: on for our crates in development | |
| Profiles | Only `dev` and `release`, `release` unchanged | Every further profile is another complete copy |
| Compiler cache (`sccache`) | None | A second store without gain while one folder is shared |

**Full debugger information** when you need it, for one run and in its own folder:

    CARGO_PROFILE_DEV_DEBUG=full cargo build -p <crate> --target-dir ../build/debugger

**rust-analyzer** uses the same folder and may wait for a build. If that hurts, give it its own folder in your editor settings. It costs a second copy.

## Disk space

    dev disk              what uses space, with recommendations
    dev disk --caches     also Cargo's and rustup's shared folders
    dev clean             shows what could be deleted, deletes nothing
    dev clean incremental --yes

| What | Expected size (estimate) |
|---|---|
| All repositories with documents and code | under 100 MB for a long time |
| `build/` after Phase 2, from nothing | 3.8 GB with all tests, 5.1 GB with the programs that draw in release (measured) |
| The same after a day of development | up to 18 GB, nearly all of it outdated (measured once) |
| `build/` with physics and Studio, from nothing | 8 to 12 GB |
| Each task checkout that builds | 1 to 6 GB, gone when the task is removed |

**Limits** are in `workspace.toml`: warning at 12 GB, strong warning at 20 GB, 8 GB for a task, and at least 40 GB free on the drive. A computer can have its own in `dev.local.toml`. `dev doctor` and `dev disk` report them. Nothing is deleted automatically.

**When space gets short,** in this order:

1. `dev task list`, and remove finished tasks.
2. `dev clean incremental --yes`: large, and rebuilt quickly.
3. `dev clean release --yes`, if you are not measuring.
4. `dev clean debug --yes`: the next build starts from zero. Also sensible after a toolchain update, because old output is never reused.

`dev clean` deletes only inside `build/` folders of this workspace. It never touches Cargo's shared cache or other projects.

## Keep it small

- A new dependency costs space in every checkout. Turn off its default features.
- **Do not build a crate of `engine` alone with `-p`.** Small libraries such as `serde` then get other features than in the whole repository, so Cargo compiles wgpu or Wasmtime again and keeps both: up to a minute and 450 MB for each new combination. Name the program or the test instead, which costs nothing extra:

        cargo test --workspace --test scene sees_what     tests/scene.rs of whichever crate has it
        cargo build --workspace --bin render

  `dev` does this. Two exceptions: `dev graphics-check`, because a file for strangers shall contain only what it needs, and `dev test` after changes in nothing but `headless` or `graphics-check`. Cargo has a setting that would end this, `resolver.feature-unification`, but it was not stable in Rust 1.100. When it is, put it into `workspace/cargo/config.toml`.
- Do not add profiles, feature combinations or compile targets for convenience.
- No large files in Git. Anything above 1 MB is refused. Test assets are generated or tiny.
- Keep temporary output in `build/`, never next to the source.
