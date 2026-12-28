# Research notes

Reviewed on 2026-12-28. This note records the implementation details relevant
to BloodKill's traversal, sizing, UI, and benchmark design. It is not a claim
that the tools perform equivalent work.

## Blood and the local runtime

BloodKill pins Blood 0.0.24. The Blood guide describes a native task pool,
scoped parallel maps, dynamic work-stealing, bounded `for_n_bounded`, task
cancellation, and bounded MPMC channels. Blood's `std.sys.Fs.list` and
`lstat` are the filesystem APIs used here. The current `std.sys.Stat` carries
file kind, apparent length, timestamps, device, inode, and link count; it does
not expose allocated blocks or a mount ID. This is why reported sizes are
apparent bytes and filesystem boundaries use the device ID. The APIs and the
project pin were checked locally with `blood guide std`, `blood guide
concurrency`, and `std.sig`.

Sources: [Blood](https://blood-lang.org/), [Blood repository](https://github.com/anomalyco/blood).

## Traversal references

| Project | Observed design | BloodKill decision |
|---|---|---|
| [fd](https://github.com/sharkdp/fd) | A general filesystem search tool. Hidden entries and ignore rules are excluded by default; its CLI exposes controls to include hidden and ignored paths. | Use `--hidden --no-ignore` and an exact directory-name regex for the discovery-only comparison. This matches BloodKill's target scope on the benchmark fixture. |
| [jwalk](https://github.com/Byron/jwalk) | Its source describes a Rayon-backed parallel walk with read-directory specifications/results in depth-first order, while a caller-thread iterator streams entries in strict depth-first order. The repository is archived. | Its separation of traversal work from streamed consumption is a useful reference. Blood's task pool and live channel provide the current implementation; no Rust dependency is introduced. |
| [npkill](https://github.com/voidcosmos/npkill) | Version 1.0.0's `ScanWalker` explores depth-first in 10 ms slices, yields to the event loop, and shares surplus local folders with idle workers. Results can be emitted as line-delimited JSON. Size work is separately queued and capped. | The comparison disables npkill stats and compares exact discovery path sets. Its size code reports `stats.blocks * 512` when available, while BloodKill reports apparent lengths, so size-inclusive timings are not presented as equivalent. |

The current npkill source inspected locally was `lib/core/services/files/scan-walker.js`
and `lib/core/services/files/files.worker.js` from npm package 1.0.0. The
project's overview article describes the original goal and user flow:
[“Let's get rid of unused node_modules”](https://dev.to/giuliano1993/npkill-lets-get-rid-of-unused-nodemodules-2o11).

## Disk usage references

| Project | Relevant behavior | Comparison limit |
|---|---|---|
| [dust](https://github.com/bootandy/dust) | A tree-oriented disk usage display with apparent-size mode (`-s`), filesystem limiting, and output-depth controls. Its source is split into walking, aggregation/filtering, and display code. | It summarizes directory usage rather than searching for a set of target names. A full tree size run performs different work from BloodKill's targeted size walks. |
| [gdu](https://github.com/dundee/gdu) | A Go disk analyzer with parallel scanning, sequential mode for rotating disks, apparent-size and no-cross controls, plus JSON export. Its non-interactive mode can keep only top-level totals unless depth/top output is requested. | Its full-tree accounting and output model differ from BloodKill's target-only apparent-size accounting. |
| [dua-cli](https://github.com/Byron/dua-cli) | Parallel by default, with aggregate and interactive modes, optional apparent-size reporting, and deletion. | Aggregate scans the supplied tree, not only dependency directories; its reported size metric must be aligned before comparing. |
| [ncdu](https://dev.yorhel.nl/ncdu) | A text-mode disk analyzer. Ncdu 2.x supports optional parallel scans; its newer binary export is designed for multithreaded scans and large trees. | Like the other disk analyzers, it traverses and accounts for a different object set. No size-inclusive speed ranking is claimed. |

## TUI references

[Ratatui's rendering model](https://www.ratatui.rs/concepts/rendering/) redraws
widgets from application state each frame; its [layout system](https://www.ratatui.rs/concepts/layout/)
uses constraints to adapt regions to terminal dimensions. BloodKill uses the
Blood `pkg/tui` event loop and the vendored Batatui widget/layout layer instead
of importing Ratatui. Blood's guide distinguishes `pkg/ui` (native windows)
from `pkg/tui` (cell-based terminal UI); it describes state-driven drawing and
typed input messages. The `TuiState`/`TuiMsg` loop follows that model. The
recent public Blood projects reviewed focused on desktop controls or language
tooling, so the official `pkg/tui` guide remains the clearest current TUI
architecture reference.

The current screen uses an animated status mark, live bar chart, selection
gauge, table, and redraws at a 160 ms tick. PTY tests check first-result
latency, scan completion, cancellation, terminal restore, and a resize during
scanning.

## Linux filesystem calls

[`getdents64`](https://man7.org/linux/man-pages/man2/getdents.2.html) returns
multiple directory entries in one buffer; `d_type` is not reliable on every
filesystem and can be unknown. [`statx`](https://man7.org/linux/man-pages/man2/statx.2.html)
can return size, allocated 512-byte blocks, inode, device, timestamps, and
mount ID. BloodKill currently uses the supported Blood `list`/`lstat` APIs,
which avoid a custom Linux ABI binding but do not expose all `statx` fields.
No low-level syscall optimization is adopted without measuring the cost and
preserving fallback behavior.

## Benchmark policy

Discovery-only comparisons use the same root and exact canonical result path
sets; the harness fails on a missing or extra path. Size comparisons are
separate, and size-inclusive comparisons are omitted when size semantics do
not match. Current host measurements, tool versions, raw samples, and known
limits are in [BENCHMARKS.md](BENCHMARKS.md). The [GitHub CLI manual](https://cli.github.com/manual/)
is the reference for the repository's command-line PR/Actions workflow.
