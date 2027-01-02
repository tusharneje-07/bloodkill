# BloodKill

A fast, safety-first dependency-directory scanner and cleanup utility written in [Blood](https://blood-lang.org/), built for Linux as an alternative to `npkill`.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Overview

BloodKill finds dependency directories (such as `node_modules`, `venv`, and `.venv`), measures their apparent regular-file sizes in parallel, and lets developers inspect and selectively remove them through an interactive terminal UI or non-interactive CLI/JSON output.

It is designed for developers who want quick, repeatable workspace cleanup without following symlinks, miscounting hard links, or accidentally deleting protected system paths.

### Benchmarks

Freshly measured warm-cache median wall times on this Linux x86_64 NVMe (NTFS3) host (2027-01-02, 7 runs per row, one unmeasured warm-up run per tool). Times include process startup and output capture, and every row verified identical canonical target path sets. See [BENCHMARKS.md](BENCHMARKS.md) for the full cross-tool suite, raw samples, tool versions, and measurement limits.

```mermaid
xychart-beta
    title "Discovery time vs npkill (median ms, lower is better)"
    x-axis ["Fixture (64 targets)", "Real Projects tree (1,922 targets)"]
    y-axis "Median wall time (ms)" 0 --> 380
    bar "BloodKill" [14.82, 118.38]
    bar "npkill" [205.45, 336.73]
```

```mermaid
xychart-beta
    title "Cleanup scan time vs npkill (median ms, lower is better)"
    x-axis ["BloodKill", "npkill"]
    y-axis "Median wall time (ms)" 0 --> 220
    bar [6.62, 186.22]
```

| Measurement | BloodKill | npkill | Relative to BloodKill |
|---|---:|---:|---:|
| Directory discovery, fixture (64 targets, same path set) | 14.82 ms | 205.45 ms | 13.87x slower |
| Directory discovery, real local Projects tree (1,922 targets, same path set) | 118.38 ms | 336.73 ms | 2.84x slower |
| Cleanup scan with size/metadata, fixture (64 targets, same path set) | 6.62 ms | 186.22 ms | 28.14x slower |

On the discovery fixture, `fd` returned the same 64 paths with a median wall time of **18.63 ms** (1.26x relative to BloodKill). For the cleanup-scan row, `npkill` reported 39,845,888 bytes versus the 33,554,432 apparent file-byte reference (different size accounting), so that row is an end-to-end scan comparison rather than a size-equivalent ranking.

Values above were measured directly using `scripts/bench_discovery_compare.py` and `scripts/bench_cleanup_compare.py`. For the broader release 0.1.3 cross-tool comparison (including `depsclean`, `BunKill`, `cleandev`, `GNU du`, `dust`, `gdu`, `dua-cli`, and `ncdu`), see [BENCHMARKS.md](BENCHMARKS.md).

## Features

- Recursive discovery of `node_modules`, `venv`, and `.venv`, plus custom names via `--type` and `--include`.
- Parallel root-subtree traversal and concurrent dependency-size walks with bounded worker control (`--threads N`).
- Live TUI discovery and per-directory size updates while scanning continues (`sizing…` until measurement finishes).
- Apparent file-size accounting (`stat.len`), hard-link de-duplication by `(device, inode, inode_hi)`, and no symlink traversal.
- Full-system scanning with `--full` (skipping `/proc`, `/sys`, and `/dev`) and filesystem boundary restriction via `--one-file-system`.
- Tabular (`--no-tui`) and structured JSON (`--json`) output with explicit `size_status` and `deletion_status` fields.
- Interactive TUI with navigation, multi-selection, path/name filtering, clickable `AGE`/`SIZE` column sorting, themes (`blood`, `dracula`, `nord`, `classic`), and a centered wordmark dashboard.
- Explicit deletion confirmation popup with `--dry-run` support, protected-path rejection, and directory type plus device/inode revalidation immediately before removal.
- Centered cleanup progress and final report popup; pressing `Esc` closes the report and rescans the path.
- Automated scanner, TUI-state, and deletion-safety tests, plus reproducible benchmark scripts.

## Quick Start

### Prerequisites

- Linux (x86-64 or ARM64)
- Clang 16 or newer
- Blood toolchain (bootstrapped automatically by `./install.sh` when needed)

### Install

From a checkout of this repository:

```bash
./install.sh
```

This builds and installs `bloodkill` to `~/.local/bin`. Set `BLOODKILL_INSTALL_DIR` to choose another absolute path.

To build from source directly after bootstrapping:

```bash
blood check
blood build
```

Run your first scan:

```bash
bloodkill --path .
```

## Usage

### Common CLI commands

```bash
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
```

On a host with Clang 16+, you can also run directly via Blood:

```bash
blood run --release -- --path . --json
```

### Interactive TUI controls

- `Up`/`Down` or `j`/`k`: navigate matches
- `Space`: select or deselect the current directory
- `d`: open the deletion confirmation popup for selected directories
- `y` / `n`: confirm or cancel deletion
- `s`: cycle size/path/type sorting
- `/`: filter by path or name
- `t`: cycle `blood`, `dracula`, `nord`, and `classic` themes
- Click `AGE` or `SIZE` column header: toggle ascending/descending sort order
- `q`, `Enter`, or `Esc` on the finished cleanup report: close the popup, return to the main screen, and rescan

### Output and safety semantics

- Reported sizes are apparent byte sizes (`stat.len`), not allocated blocks. Hard-linked files are counted once within each dependency directory, and symlinks are neither reported nor followed.
- JSON output reports resolved absolute paths with `size_status` (`complete`, `partial`, or `skipped`) and `deletion_status` (`not-attempted`, `deleted`, `would-delete`, or `failed`).
- Deletion permits only configured match names, refuses system-critical parent paths, and re-checks the target's directory type and device/inode identity captured during discovery immediately before `remove_tree`.
- `--clear-cache` removes only `$HOME/.cache/bloodkill` and exits without starting a scan.
- Unreadable directories are skipped and counted in the scan error total.

## Project Structure

```text
.
├── main.blood        # Entry point, CLI dispatch, and unit tests
├── config.blood      # CLI parsing, configuration, and shared data models
├── scanner.blood     # Parallel directory discovery and apparent-size calculation
├── tui.blood         # Interactive terminal UI and event loop
├── cleanup.blood     # Path validation, identity re-check, and deletion worker
├── package.blood     # Blood package manifest
├── workspace.blood   # Blood workspace manifest
├── install.sh        # Linux toolchain bootstrap and installer
├── Makefile          # Convenience build, check, lint, test, and fixture targets
├── scripts/          # Integration tests and benchmark comparison scripts
├── vendor/           # Vendored TUI rendering dependencies (Batatui)
├── BENCHMARKS.md     # Full benchmark methodology, samples, and cross-tool results
├── CHANGELOG.md      # Release history
├── RESEARCH.md       # Reference review and design decisions
├── AGENTS.md         # Repository instructions for coding agents
└── LICENSE           # MIT License
```

## Development and Testing

Run the project checks and unit tests with Blood or `make`:

```bash
blood check
make lint
blood test --engine native
make build
```

Run the convenience `make` targets and Python integration tests:

```bash
make check
make test
python3 scripts/test_cli.py --bin "$HOME/.local/bin/bloodkill"
python3 scripts/test_tui_cleanup.py --bin "$HOME/.local/bin/bloodkill"
python3 scripts/test_tui_analytics.py --bin "$HOME/.local/bin/bloodkill"
```

Manage a local test fixture with `make`:

```bash
make fixture
make cli PATH_ARG=.tmp/bloodkill-fixture
make json PATH_ARG=.tmp/bloodkill-fixture
make tui PATH_ARG=.tmp/bloodkill-fixture
make dry-run PATH_ARG=.tmp/bloodkill-fixture
make clean-fixture
```

## Documentation

- [BENCHMARKS.md](BENCHMARKS.md): measurement policy, raw samples, and cross-tool benchmark results.
- [CHANGELOG.md](CHANGELOG.md): release notes and version history.
- [RESEARCH.md](RESEARCH.md): source-backed reference review and design decisions.
- [AGENTS.md](AGENTS.md): repository guidelines for coding agents.

## Contributing

Contributions are welcome. Please respect the project's focus on fast, safe dependency cleanup on Linux, keep changes scoped, update relevant documentation when behavior changes, and run `blood check` and `blood test --engine native` before submitting a pull request.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
