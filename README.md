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
- interactive TUI navigation and multi-selection;
- explicit deletion confirmation with dry-run mode;
- revalidation of directory type and device/inode identity before removal;
- Blood VM tests for scanner and deletion guards.

Parallel traversal and the native benchmark suite are subsequent milestones.

## Build

Blood is pre-alpha and requires the matching toolchain plus Clang 16+:

    curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh
    sh install.sh
    export PATH="$HOME/.blood/bin:$PATH"

Then:

    blood check
    blood lint
    blood test --engine vm
    blood build

Convenience targets are also available:

    make check
    make lint
    make test
    make build
    make fixture
    make cli PATH_ARG=.tmp/bloodkill-fixture
    make json PATH_ARG=.tmp/bloodkill-fixture
    make tui PATH_ARG=.tmp/bloodkill-fixture
    make dry-run PATH_ARG=.tmp/bloodkill-fixture
    make clean-fixture

On a host with Clang 16+, run a scan with:

    blood run --release -- --path . --json

## CLI

    bloodkill --path PATH
    bloodkill --full
    bloodkill --type node_modules,venv
    bloodkill --include target
    bloodkill --json
    bloodkill --dry-run

The default mode opens the TUI. Use --no-tui for reporting-only output. In the
TUI, use arrows or j/k to navigate, space to select, d to request deletion,
and y/n to confirm or cancel. --dry-run runs the same confirmation flow but
does not modify the filesystem.

Deletion only permits the built-in dependency names, refuses protected parent
paths, never follows symlinks during scanning, and revalidates the target with
lstat immediately before remove_tree. Failures are reported per target.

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
