# BloodKill

BloodKill is a dependency-directory scanner and cleanup utility written in
[Blood](https://blood-lang.org/). It is intended as a fast, safety-first
alternative to npkill, with Linux as the initial target.

## Status

The current implementation includes:

- recursive discovery of node_modules, venv, and .venv;
- custom names through --type;
- parallel root-subtree traversal and concurrent dependency-size walks;
- live TUI discovery and per-directory size updates while scanning continues;
- apparent file-size accounting;
- hard-link de-duplication by (device, inode, inode_hi);
- no symlink traversal;
- --full scanning from / with /proc, /sys, and /dev excluded;
- tabular and JSON output;
- interactive TUI navigation and multi-selection;
- explicit deletion confirmation with dry-run mode;
- revalidation of directory type and device/inode identity before removal;
- automated scanner, TUI-state, and deletion-safety tests;
- reproducible comparisons with fd, npkill, BunKill, depsclean, cleandev,
  GNU du, dust, gdu, dua-cli, and ncdu.

The measurements in [BENCHMARKS.md](BENCHMARKS.md) (see [Benchmarks](#benchmarks))
separate exact-path discovery, cleanup-style scans, and general disk-usage
traversal. They are limited to the workloads, tool versions, and host recorded
there. The reports verify matching paths and identify tools whose byte totals
include additional directory metadata. Cold-cache runs and HDD comparisons
remain open benchmark work; BloodKill makes no general speed ranking claim.

## Build

Blood is pre-alpha and requires the matching toolchain plus Clang 16+:

    ./install.sh

Then:

    blood check
    make lint
    blood test --engine native
    blood build

## Install on Linux

Run the single installer from a checkout with `./install.sh`. It bootstraps
the official Blood toolchain when needed, then builds and installs BloodKill to
`~/.local/bin`. Set `BLOODKILL_INSTALL_DIR` to choose another absolute path.
Blood requires Clang 16 or newer.

The tagged Linux x86-64 release includes a standalone executable, a tarball,
and SHA-256 checksums. Linux ARM64 users can build from source with the same
single installer.

Convenience targets are also available:

    make check
    make lint
    make test
    python3 scripts/test_cli.py --bin "$HOME/.local/bin/bloodkill"
    python3 scripts/test_tui_cleanup.py --bin "$HOME/.local/bin/bloodkill"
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
    bloodkill --full --one-file-system
    bloodkill --type node_modules,venv
    bloodkill --include target
    bloodkill --exclude /path/to/skip
    bloodkill --threads 8 --no-tui
    bloodkill --sort size
    bloodkill --theme classic
    bloodkill --json
    bloodkill --dry-run
    bloodkill --clear-cache

The default mode opens the TUI. `--json` selects non-interactive JSON output;
use `--no-tui` for a human-readable report. Paths in result records are
resolved absolute paths, with control characters escaped by Blood's JSON
encoder. Each JSON match includes `size_status`: `complete`, `partial`, or
`skipped` for `--discovery-only`, and `deletion_status`, which is `not-attempted`
until an explicit cleanup, `deleted` after removal, `would-delete` in dry-run,
or `failed` when validation or removal fails. Cleanup progress shows these
per-directory outcomes in the TUI summary.
In the TUI, newly discovered rows show `sizing…` until their size walk ends,
so an in-progress row is not presented as an empty directory. Use arrows or
j/k to navigate, space to select, d to request deletion,
`s` to cycle size/path/type sorting, `/` to filter by path/name, and y/n to
confirm or cancel. Press `t` to cycle the blood, dracula, nord, and classic
themes. --dry-run runs the same confirmation flow but
does not modify the filesystem.

Click the AGE or SIZE column header to sort by that column. Repeated clicks
toggle ascending and descending order; the header arrow shows the direction.

`--threads N` bounds active root-subtree discovery tasks and size workers in
both modes. Omitting it uses Blood's work-stealing pool width. The TUI starts
its background scan after opening, streams each match from its parallel
traversal workers, and queues size work separately so a large directory does
not hold that traversal branch while it is measured. The bounded work queue
applies backpressure if size workers fall behind. Blood's task pool bounds the
native worker threads; `--threads` bounds the tasks scheduled for each kind of
work.
The header keeps the app name on the left and scan state on the right. The
project strip shows directories visited, matches, total and selected apparent
bytes, and elapsed scan time; elapsed time freezes when traversal and sizing
end. The dashboard places the three largest directory types beside a centered
BloodKill wordmark. Selected folders have a dot marker in the list. The type
summary includes custom names added with `--include` or specified with
`--type`.
Relative exclude paths are resolved from the current working directory.
The deletion confirmation lists selected paths and uses up/down to scroll them.
`--one-file-system` skips directory subtrees on a different device than the
scan root and applies that boundary during size calculation too.
`--clear-cache` removes only `$HOME/.cache/bloodkill` and exits without
starting a scan.

Deletion permits configured match names, refuses system-critical parent paths,
never follows symlinks during scanning, and checks the target's device/inode
against the identity captured during discovery immediately before remove_tree.
After confirmation, a cleanup screen shows each target as it is processed,
including skipped targets and a running apparent-byte total. It stays open on
the final report; press q, Enter, or Esc to close the popup and return to the
main screen. The same path is rescanned to refresh results, retaining the
theme and sort order. BloodKill also prints the deleted and skipped counts
after terminal restoration. The apparent-byte
estimate is measured immediately before cleanup; it is not allocated-block or
guaranteed physical-reclaim accounting.

## Benchmarks

Freshly measured warm-cache median wall times on this Linux x86_64 NVMe
(NTFS3) host (2027-01-02, 7 runs per row, one unmeasured warm-up run per tool).
Times include process startup and output capture, and every row verified
identical canonical target path sets. See [BENCHMARKS.md](BENCHMARKS.md) for
the full cross-tool suite, raw samples, tool versions, and measurement limits.

### BloodKill vs npkill

| Measurement | BloodKill | npkill | Relative to BloodKill |
|---|---:|---:|---:|
| Directory discovery, fixture (64 targets, same path set) | 14.82 ms | 205.45 ms | 13.87x slower |
| Directory discovery, real local Projects tree (1,922 targets, same path set) | 118.38 ms | 336.73 ms | 2.84x slower |
| Cleanup scan with size/metadata, fixture (64 targets, same path set) | 6.62 ms | 186.22 ms | 28.14x slower |

On the discovery fixture, `fd` returned the same 64 paths with a median wall
time of **18.63 ms** (1.26x relative to BloodKill). For the cleanup-scan row,
npkill reported 39,845,888 bytes vs the 33,554,432 apparent file-byte reference
(different size accounting), so this is an end-to-end scan comparison, not a
size-equivalent ranking.

### Discovery time vs npkill

```mermaid
xychart-beta
    title "Discovery time vs npkill (median ms, lower is better)"
    x-axis ["Fixture (64 targets)", "Real Projects tree (1,922 targets)"]
    y-axis "Median wall time (ms)" 0 --> 380
    bar "BloodKill" [14.82, 118.38]
    bar "npkill" [205.45, 336.73]
```

### Cleanup scan time vs npkill

```mermaid
xychart-beta
    title "Cleanup scan time vs npkill (median ms, lower is better)"
    x-axis ["BloodKill", "npkill"]
    y-axis "Median wall time (ms)" 0 --> 220
    bar [6.62, 186.22]
```

Values above were measured directly on 2027-01-02 using
`scripts/bench_discovery_compare.py` and `scripts/bench_cleanup_compare.py`.
For the broader release 0.1.3 cross-tool comparison (including `depsclean`,
`BunKill`, `cleandev`, `GNU du`, `dust`, `gdu`, `dua-cli`, and `ncdu`), see
[BENCHMARKS.md](BENCHMARKS.md).

## Size semantics

Reported sizes are apparent byte sizes (stat.len), not allocated blocks.
Hard-linked files are counted once within each dependency directory. Symbolic
links are reported neither as files nor as traversal targets.
The TUI Age column shows whole days since the dependency directory's last
metadata modification time.
Unreadable directories are skipped and counted in the scan error total.

## Design notes

BloodKill is split by responsibility across `config.blood`, `scanner.blood`,
`tui.blood`, and `cleanup.blood`; `main.blood` owns the entry point and tests.
These files share the `bloodkill` namespace and use Blood's native package
visibility, so the split adds no imports or runtime dependencies.

The implementation uses Blood's verified std.sys.Fs.list and
std.sys.Fs.lstat APIs. Low-level getdents64/statx bindings and a native TUI
are not assumed until their Blood FFI and terminal APIs are validated.
See BENCHMARKS.md for the measurement policy.
See RESEARCH.md for the source-backed reference review and design decisions.

## License

MIT; see LICENSE.
