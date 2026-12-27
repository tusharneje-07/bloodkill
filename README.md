# BloodKill

BloodKill is a dependency-directory scanner and cleanup utility written in
[Blood](https://blood-lang.org/). It is intended as a fast, safety-first
alternative to npkill, with Linux as the initial target.

## Status

The repository currently contains the verified scanner milestone:

- recursive discovery of node_modules, venv, and .venv;
- custom names through --type;
- apparent file-size accounting;
- hard-link de-duplication by (device, inode, inode_hi);
- no symlink traversal;
- --full scanning from / with /proc, /sys, and /dev excluded;
- tabular and JSON output;
- Blood VM tests for pure scanner helpers.

The interactive TUI, safe deletion workflow, parallel traversal, and native
benchmark suite are subsequent milestones. They are deliberately not claimed
as complete yet.

## Build

Blood is pre-alpha and requires the matching toolchain plus Clang 16+:

    curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh
    sh install.sh
    export PATH="$HOME/.blood/bin:$PATH"

Then:

    blood check
    blood test --engine vm
    blood build

On a host with Clang 16+, run a scan with:

    blood run --release -- --path . --json

## CLI

    bloodkill --path PATH
    bloodkill --full
    bloodkill --type node_modules,venv
    bloodkill --include target
    bloodkill --json

The current milestone is reporting-only. It never deletes files.

## Size semantics

Reported sizes are apparent byte sizes (stat.len), not allocated blocks.
Hard-linked files are counted once during each process. Symbolic links are
reported neither as files nor as traversal targets.

## Design notes

The implementation uses Blood's verified std.sys.Fs.list and
std.sys.Fs.lstat APIs. Low-level getdents64/statx bindings and a native TUI
are not assumed until their Blood FFI and terminal APIs are validated.
See BENCHMARKS.md for the measurement policy.

## License

MIT; see LICENSE.
