# Research notes

Reviewed on 2026-12-29. This note records the implementation details relevant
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
| [npkill](https://github.com/voidcosmos/npkill) | Version 1.0.0's `ScanWalker` explores depth-first in 10 ms slices, yields to the event loop, and shares surplus local folders with idle workers. Results can be emitted as JSON or line-delimited JSON. Size work is separately queued. | The discovery comparison disables stats and checks exact path sets. A separate cleanup-style scan measures its size mode, but its reported byte total differs from BloodKill's apparent regular-file bytes and is recorded without a size-equivalence claim. |
| [BunKill](https://github.com/codingstark-dev/bunkill) | A Bun-based `node_modules` cleanup TUI with size calculation and a non-destructive `--dry-run` mode. | Its CLI does not expose JSON output; the benchmark checks its dry-run path list and result count. Its human-readable size output is rounded. |
| [depsclean](https://github.com/panz3r/depsclean) | A Go cleanup TUI/CLI with profiles for dependency directories across several ecosystems and JSON/NDJSON scan output. | Its JSON scan can be compared against the same target path set. This checkout built release tag v1.0.2; its version command reports `dev`. |
| [cleandev](https://github.com/Sanchitv3/cleandev) | A Node CLI that scans development artifacts, emits JSON, and adds age-based recommendations and monorepo protections. | The benchmark selects only `node_modules` and uses scan-only JSON output. The npm package is 1.0.4 although its CLI version command reports 1.0.0. |

The current npkill source inspected locally was `lib/core/services/files/scan-walker.js`
and `lib/core/services/files/files.worker.js` from npm package 1.0.0. The
project's overview article describes the original goal and user flow:
[“Let's get rid of unused node_modules”](https://dev.to/giuliano1993/npkill-lets-get-rid-of-unused-nodemodules-2o11).

## Disk usage references

| Project | Relevant behavior | Comparison limit |
|---|---|---|
| [dust](https://github.com/bootandy/dust) | A tree-oriented disk usage display with apparent-size mode (`-s`), filesystem limiting, and output-depth controls. Its source is split into walking, aggregation/filtering, and display code. | It summarizes the supplied tree rather than locating a target-name set. On this fixture its output included apparent directory metadata, so its byte total differed from regular-file apparent bytes. |
| [gdu](https://github.com/dundee/gdu) | A Go disk analyzer with parallel scanning, sequential mode for rotating disks, apparent-size and no-cross controls, plus JSON export. Its non-interactive mode can keep only top-level totals unless depth/top output is requested. | On the dependency-only fixture its apparent-byte total matched the reference. A full-tree disk analyzer still has a different user-facing scope from a cleanup scanner. |
| [dua-cli](https://github.com/Byron/dua-cli) | Parallel by default, with aggregate and interactive modes, optional apparent-size reporting, and deletion. | Its aggregate total included additional apparent directory metadata on the tested filesystem, so its bytes do not match the reference. |
| [ncdu](https://dev.yorhel.nl/ncdu) | A text-mode disk analyzer. Ncdu 2.x supports optional parallel scans; its newer binary export is designed for multithreaded scans and large trees. | Its apparent-byte total matched on the dependency-only fixture; this is one host/workload sample, not a general speed ranking. |
| [GNU du](https://www.gnu.org/software/coreutils/manual/html_node/du-invocation.html) | Standard recursive disk-usage command with apparent-size and byte-unit options. | It accounts for the whole supplied tree. The benchmark fixture contains only dependency targets, and byte totals are checked against regular-file apparent lengths. |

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

### Recent Blood terminal UI projects

The most relevant public application found is [batuin](https://github.com/minpeter/batuin),
a Blood shell-history CLI whose interactive search uses the first-party
`pkg/tui` and `pkg/fuzzy` packages. Its README reports theme configuration,
preview sizing, mouse interaction, keyboard customization, and a sub-millisecond
p50 search/render measurement over a 126K-row history database. Those figures
are project-reported measurements, not independently reproduced here. Its
TUI implementation and TUI test coverage are substantial; the main TUI state
file is about 3.8K lines and the CLI/TUI test file about 2.1K lines, so the
feature depth is a useful reference while its large single-module organization
is not a structure to copy into BloodKill.

The current Blood `pkg/tui` documentation describes a state-driven retained
frame loop, headless `TestApp` checks, responsive terminal sizing, a Fenwick
tree virtual list, and reusable table, dialog, spinner, status-bar, and key-hint
widgets. This maps well to BloodKill's live result rows and cleanup confirmation.
The repository remains pinned to Blood 0.0.24; the current upstream `dev`
documentation is newer, so newer APIs should not be used until the pin is
deliberately upgraded and verified.

Other recent results are adjacent but not TUI app references: [BloodHeroUI](https://github.com/Porabuild/BloodHeroUI)
is a `pkg/ui` desktop/web component system with an optional terminal adapter;
[blood-rave](https://github.com/itsjkb/blood-rave) is a macOS Metal VJ app;
and [bloodterm](https://github.com/luiscleto/bloodterm) is a touch-first web
terminal emulator. They do not provide a comparable native terminal workflow.

Quality takeaways for BloodKill are to keep the screen legible at compact
terminal sizes, preserve a clear selection and preview context, make sorting
and filter state visible, use consistent theme tokens, and test rendering in
memory as well as through PTYs. BloodKill already covers the PTY path and live
status; headless layout assertions and clearer sort/filter indicators remain
useful follow-up work.

Sources: [Blood TUI README](https://github.com/anomalyco/blood/blob/dev/pkg/tui/README.md),
[Blood TUI interface contract](https://github.com/anomalyco/blood/blob/dev/pkg/tui/INTERFACE.md),
[batuin README](https://github.com/minpeter/batuin/blob/main/README.md),
[batuin TUI implementation](https://github.com/minpeter/batuin/blob/main/src/tui_app.blood),
[batuin TUI tests](https://github.com/minpeter/batuin/blob/main/src/test_cli_tui.blood).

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
