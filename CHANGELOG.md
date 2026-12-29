# Changelog

## Unreleased

- Add a cache-mode benchmark workflow for repeatable cold and warm scans on a
  disposable Linux runner, with JSON results saved as an Actions artifact.

## 0.1.3 — 2026-12-29

- Add selectable blood, dracula, nord, and classic TUI palettes with live
  switching, a centered BloodKill wordmark, and selected-folder markers.
- Keep scan progress, elapsed time, and total/selected apparent bytes visible
  in the project strip after simplifying the dashboard.
- Make the checkout installer default to the Blood version pinned by
  `workspace.blood`, so CI and source installs do not select an incompatible
  newer compiler first.
- Track each match's deletion status in JSON and show removed, previewed, and
  failed counts on the cleanup screen.
- Add a Linux integration check that mutates thousands of project directories
  during a JSON scan and verifies the scan returns valid output.
- Test `--one-file-system` against a separate `/dev/shm` mount in Linux CI.
- Record release 0.1.2 discovery and disk-usage reruns with exact fixture
  counts, apparent-byte validation, resource usage, and host cache/storage limits.

## 0.1.2 — 2026-12-28

- Rank every discovered dependency type in the TUI analytics, including custom
  names, and label the chart's top three while counting additional types.
- Add a PTY integration check for custom type analytics.

## 0.1.1 — 2026-12-28

- Queue live TUI size calculations separately from discovery so large
  dependency trees do not hold up later matches on the same traversal branch.
- Bound size workers to the Blood task-pool width and the requested
  `--threads` limit, with a bounded work queue and backpressure.
- Preserve discovery-only TUI results and add coverage for queue backpressure.
- Record a same-fixture comparison with the published 0.1.0 executable.

## 0.1.0 — 2026-12-28

- First stable Linux release of the BloodKill Blood package.
- Recursively discovers dependency directories, with bounded parallel traversal,
  live size updates, apparent-byte totals, and hard-link de-duplication.
- Provides a responsive interactive TUI, JSON and text CLI output, filtering,
  sorting, cache clearing, and explicit safe deletion with dry-run support.
- Includes automated scanner and CLI tests, PTY checks for live scanning and
  cleanup, and reproducible benchmark scripts and recorded measurements.
- Linux x86-64 release assets are attached to the GitHub release; other Linux
  architectures can build from source with the included installer.
