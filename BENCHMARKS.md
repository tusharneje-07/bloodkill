# Benchmarks

## Local scanner measurements

Measured on 2026-12-27 from a release executable built with Blood 0.0.24.
All runs used warm local filesystem caches on Linux x86_64, kernel
7.3.6-300.fc45, an NTFS3 filesystem on `/dev/nvme0n1p4`. These are local
workload measurements, not comparisons with other tools.

The small fixture contains 100 projects, 100 dependency directories, and
1,000 4 KiB files (301 traversed directories). Seven runs were measured for
each row:

| Mode | Worker setting | Median wall time |
|---|---:|---:|
| Discovery only | Blood pool width | 1.88 ms |
| Discovery only | 1 | 2.35 ms |
| Discovery only | 4 | 1.94 ms |
| Discovery + size | Blood pool width | 2.21 ms |
| Discovery + size | 1 | 3.54 ms |
| Discovery + size | 4 | 2.61 ms |

The larger fixture contains 40 projects, 40 `node_modules` directories, and
4,000 4 KiB files (41 traversed directories). Five runs were measured for
each row:

| Mode | Worker setting | Median wall time |
|---|---:|---:|
| Discovery only | Blood pool width | 1.53 ms |
| Discovery only | 1 | 1.10 ms |
| Discovery only | 4 | 1.53 ms |
| Discovery + size | Blood pool width | 3.54 ms |
| Discovery + size | 1 | 7.03 ms |
| Discovery + size | 4 | 3.23 ms |

The benchmark controls both root-subtree discovery and size work. These shallow
fixtures have most matches directly under the root, so parallel discovery has
little subtree work to distribute. A deep fixture below measured a substantial
discovery improvement. One representative deep-fixture run used 3,036 KiB
maximum RSS, 0.20 s system CPU time, 0.02 s user CPU time, and 1,614% CPU as
reported by `/usr/bin/time -v`; short-run timing resolution is coarse. The
parallel-discovery release binary was 1,321,496 bytes.

### Discovery-only comparison with `fd` and npkill

Seven warm-cache runs on 2026-12-28 used the deep fixture above on Linux
x86_64 (kernel 7.3.11-300.fc45). BloodKill was 0.1.0, `fd` was 10.5.2, and
npkill was 1.0.0 under Node v26.15.1. All three
searched the same root for `node_modules`, `venv`, and `.venv`; BloodKill used
`--discovery-only`, `fd` used hidden no-ignore directory matching, and npkill
used `--no-stats --json-stream --no-ignore-default`.
The benchmark harness compared the exact canonical path sets from all three
tools; each returned the same 64 paths. Timings include executable startup as
well as the discovery scan. Median process-to-exit times were 14.45 ms for
BloodKill, 18.18 ms for `fd`, and 200.27 ms for npkill on this fixture. This
result is limited to this machine, workload, and tool versions; it does not
establish a general performance ranking.

The npkill 1.0.0 walker explores depth-first in 10 ms slices and shares queued
directories with idle workers. Its worker reports allocated blocks when the
platform provides them (`blocks * 512`), while BloodKill reports apparent
file lengths and de-duplicates hard links. Size-inclusive timings are
therefore omitted because the reported quantities are not equivalent.

- BloodKill: 0.014849, 0.014907, 0.013838, 0.014062, 0.014468, 0.014314, 0.014448
- fd: 0.017324, 0.021186, 0.016961, 0.018181, 0.017482, 0.019115, 0.020081
- npkill 1.0.0: 0.201826, 0.193687, 0.197479, 0.198704, 0.205467, 0.200270, 0.207016

### BloodKill resource telemetry

On 2026-12-28, the deep fixture (21,889 traversed directories, 64 matches)
was measured with three warm-cache runs of `scripts/bench.py` and GNU
`/usr/bin/time`. This records process wall time, user/system CPU time, and peak
RSS for BloodKill. Derived throughput is the directory count divided by the
median process wall time.

| Mode | Median wall | Median user CPU | Median system CPU | Median peak RSS | Median aggregate CPU | Directories/second |
|---|---:|---:|---:|---:|---:|---:|
| Discovery only | 15.66 ms | 0.04 s | 0.18 s | 3,044 KiB | 1,318% | 1.40 million |
| Discovery + size | 17.81 ms | 0.03 s | 0.18 s | 3,044 KiB | 1,178% | 1.23 million |

Aggregate CPU can exceed 100% because the scan uses multiple workers. GNU
`time` reports CPU time in hundredths of a second, so these short-run CPU and
utilization values are coarse. The wall-time values include process startup
and the `time` wrapper; they are a separate three-run sample from the
seven-run discovery comparison above.

### Apparent-size traversal against disk-usage tools

Five warm-cache runs on 2026-12-28 used the same dependency-only tree on
Linux x86_64 (kernel 7.3.11-300.fc45) over NTFS3 on `/dev/nvme0n1p4`. The tree
contained 64 `node_modules` directories, 8,192 regular files, and exactly
33,554,432 apparent file bytes. There were no symlinks or hard links. The
fixture's project wrappers contained no other entries, so every tool traversed
the same descendants. BloodKill used its default work-stealing pool. Times
include process startup and output formatting. Peak RSS is from GNU `time`.

| Tool | Version | Median wall | Median user CPU | Median system CPU | Median peak RSS | Reported bytes | File-byte total matches? |
|---|---|---:|---:|---:|---:|---:|:---:|
| BloodKill | 0.1.0 | 5.99 ms | 0.00 s | 0.04 s | 3,048 KiB | 33,554,432 | yes |
| dust | 1.2.8 | 31.84 ms | 0.03 s | 0.06 s | 10,248 KiB | 35,926,016 | no |
| gdu | built from v6.0.0 tag (reports `development`) | 12.60 ms | 0.02 s | 0.07 s | 22,412 KiB | 33,554,432 | yes |
| dua-cli | 3.2.0 | 14.84 ms | 0.00 s | 0.05 s | 4,644 KiB | 35,913,728 | no |
| ncdu | 2.11.1 | 18.55 ms | 0.00 s | 0.01 s | 3,664 KiB | 33,554,432 | yes |

The reference is the sum of regular-file apparent lengths, matching BloodKill's
documented size field. gdu and ncdu matched that value. dust and dua-cli
reported additional apparent directory metadata on this filesystem, so their
timings are recorded as measurements but are excluded from direct speed
comparisons. This is not a claim that one tool is generally faster: it is one
small, warm-cache run set on one host. GNU `time` reports CPU in hundredths of
a second, so the short-run CPU values are coarse. The reported byte totals are
checked on every run before the harness prints a result.

Raw wall-time samples, milliseconds:

- BloodKill: 7.36, 6.27, 5.79, 5.99, 5.89
- dust: 30.95, 31.84, 32.75, 31.30, 32.73
- gdu: 13.13, 12.60, 13.85, 12.13, 12.48
- dua-cli: 12.46, 16.88, 15.48, 10.93, 14.84
- ncdu: 20.41, 17.63, 18.67, 16.21, 18.55

Recreate a fresh fixture and run the comparison with:

```sh
blood build --release -o .tmp/bloodkill-bench
python3 scripts/create_size_fixture.py .tmp/bench-size-run \
  --projects 64 --packages 8 --files-per-package 16 --file-size 4096
python3 scripts/bench_size_tools.py .tmp/bench-size-run \
  --bin .tmp/bloodkill-bench -n 5
```

The harness uses installed `dust`, `gdu`, `dua`, `ncdu`, and GNU `du` commands when
available, and always includes BloodKill. It reports each tool version, wall
samples, CPU time, peak RSS, and byte-total validation. Add external tool
install directories to `PATH` before running it.

### Real projects tree

Three discovery-only and three full-size scans were run on the real local
Projects tree on 2026-12-28. The exact root path is intentionally omitted from
this public report. It was on the same NVMe SSD and NTFS3 volume listed above.
BloodKill visited 37,047 directories and found 1,869 dependency directories.
No kernel cache drop was performed: the first sample is the initial run and
the next two are warm-cache repeats. These timings include process startup.

| Mode | First run | Warm-run median | Median user CPU | Median system CPU | Median peak RSS |
|---|---:|---:|---:|---:|---:|
| Discovery only | 835.32 ms | 72.96 ms | 0.03 s | 0.10 s | 4,452 KiB |
| Discovery + size | 3,100.07 ms | 251.08 ms | 0.13 s | 0.79 s | 12,896 KiB |

Raw samples, milliseconds:

- Discovery only: 835.32, 72.72, 73.19
- Discovery + size: 3,100.07, 250.25, 251.91

Reproduce on a safe, read-only target directory with:

```sh
python3 scripts/bench.py /path/to/Projects -n 3 --bin .tmp/bloodkill --mode discovery
python3 scripts/bench.py /path/to/Projects -n 3 --bin .tmp/bloodkill
```

Reproduce the resource measurements after rebuilding the release executable:

```sh
blood build --release -o .tmp/bloodkill
python3 scripts/bench.py .tmp/bench-deep -n 3 --bin .tmp/bloodkill --mode discovery
python3 scripts/bench.py .tmp/bench-deep -n 3 --bin .tmp/bloodkill
```

### Raw samples

Small fixture, seconds:

- discovery, pool: 0.003169, 0.001884, 0.002226, 0.001983, 0.001740, 0.001716, 0.001875
- discovery, 1 worker: 0.001497, 0.002423, 0.002212, 0.002562, 0.001380, 0.002348, 0.002917
- discovery, 4 workers: 0.001918, 0.002022, 0.002068, 0.001942, 0.001833, 0.002114, 0.001879
- combined, pool: 0.002738, 0.002679, 0.002210, 0.002016, 0.002077, 0.002002, 0.002260
- combined, 1 worker: 0.004422, 0.003494, 0.004711, 0.005030, 0.003301, 0.003540, 0.002602
- combined, 4 workers: 0.003417, 0.003132, 0.002569, 0.002090, 0.002637, 0.002606, 0.002476

Larger fixture, seconds:

- discovery, pool: 0.001494, 0.001551, 0.001674, 0.001458, 0.001531
- discovery, 1 worker: 0.001202, 0.001104, 0.000941, 0.001047, 0.001105
- discovery, 4 workers: 0.001828, 0.001533, 0.001402, 0.001834, 0.001435
- combined, pool: 0.004427, 0.003602, 0.002905, 0.003545, 0.002810
- combined, 1 worker: 0.007905, 0.007432, 0.007032, 0.006681, 0.005778
- combined, 4 workers: 0.004206, 0.004003, 0.003230, 0.003075, 0.003078

### Deep discovery comparison

This fixture contains 64 projects, 21,889 traversed directories, 64 dependency
directories, and 512 4 KiB files. Seven warm-cache runs compared the preceding
serial-discovery commit (`dc09387`) with this root-subtree parallel discovery
build. The previous commit is used as the serial baseline; the workloads and
result counts match.

| Mode | Build/worker setting | Median wall time |
|---|---|---:|
| Discovery only | serial baseline | 59.86 ms |
| Discovery only | work-stealing pool | 14.93 ms |
| Discovery only | 1 | 56.19 ms |
| Discovery only | 4 | 20.31 ms |
| Discovery + size | serial baseline | 59.95 ms |
| Discovery + size | work-stealing pool | 14.50 ms |
| Discovery + size | 1 | 58.52 ms |
| Discovery + size | 4 | 19.91 ms |

For this deep tree, the default pool reduced median discovery time by about
75% against the serial baseline. This result applies to this warm-cache fixture
on this host and is not a comparison with other products.

Raw deep-fixture samples, seconds:

- serial discovery: 0.056087, 0.059861, 0.059229, 0.063119, 0.063876, 0.059800, 0.059896
- pool discovery: 0.014925, 0.014852, 0.014647, 0.014545, 0.015403, 0.014929, 0.015867
- one worker discovery: 0.055720, 0.062793, 0.070082, 0.053914, 0.057034, 0.056113, 0.056190
- four workers discovery: 0.019856, 0.020311, 0.020107, 0.021838, 0.019088, 0.021637, 0.021127
- serial combined: 0.064738, 0.056825, 0.064720, 0.059949, 0.058630, 0.059901, 0.061826
- pool combined: 0.016954, 0.015474, 0.016377, 0.013603, 0.013551, 0.014496, 0.014089
- one worker combined: 0.058667, 0.057140, 0.058530, 0.055344, 0.058518, 0.059775, 0.056956
- four workers combined: 0.021051, 0.019482, 0.019909, 0.021289, 0.020610, 0.018954, 0.019319

### TUI responsiveness

Seven PTY runs used a fixture with 1,500 projects, 1,500 dependency directories,
and 1,500 4 KiB files. On a 140 by 40 terminal, the median time from process
start to the first visible row was 3.1 ms; the median time to the `SCAN
COMPLETE` screen was 35.3 ms. This fixture is small enough to complete quickly
with warm cache; the numbers do not represent responsiveness on a much larger
or cold-cache tree. `bench_tui.py` verifies the result row, completion state,
clean exit, and alternate-screen restoration. A separate native test verifies
that size updates can interleave with later discoveries. The harness's
`--quit-after-first` mode sends `q` before the completion screen and verifies
clean cancellation and terminal restoration; CI runs that mode against its
generated 1,500-project fixture. A resize run started at 140 by 40 and changed
to 100 by 24 after the first result; it completed and restored the terminal.
CI runs this resize path too.

- first visible result: 0.004391, 0.003146, 0.002734, 0.003076, 0.002605, 0.002778, 0.003280
- scan complete: 0.033293, 0.036811, 0.031216, 0.035347, 0.036353, 0.035037, 0.037568

### Live size-worker queue comparison

On 2026-12-28, the published `v0.1.0` executable was compared with a local
release build using the bounded size-worker queue. Both scanned the same warm
64-project fixture (64 `node_modules` directories, 8,192 files, and 33,554,432
apparent bytes) on the same host. Each TUI sample used a 140 by 40 PTY; each
CLI sample included process startup and JSON output. Both versions returned the
same 64 matches, file count, byte total, and zero errors.

| Measurement | Published `v0.1.0` | Queued size workers |
|---|---:|---:|
| TUI first visible result, median of 5 | 162.11 ms | 163.94 ms |
| TUI scan complete, median of 5 | 323.75 ms | 333.17 ms |
| CLI discovery + size, median of 7 | 6.100 ms | 5.715 ms |
| CLI peak RSS, median of 7 | 3,188 KiB | 3,168 KiB |

Raw TUI first-result samples, seconds:

- Published `v0.1.0`: 0.004028, 0.003415, 0.162106, 0.164227, 0.322306
- Queued size workers: 0.162624, 0.164233, 0.163593, 0.323060, 0.163941

Raw TUI completion samples, seconds:

- Published `v0.1.0`: 0.014584, 0.009638, 0.323746, 0.328202, 0.645546
- Queued size workers: 0.484143, 0.483997, 0.322707, 0.333168, 0.324948

These short PTY runs vary by roughly one 160 ms render tick, so the TUI
completion medians are not precise scanner-only timings. The queued version
keeps traversal independent from a candidate's size walk; the CLI samples show
no material total-scan speed change on this shallow fixture. This comparison
does not establish a general performance ranking. Reproduce with
`scripts/bench_tui.py` and `scripts/bench.py` against the same fixture and
release binary.

### Reproduction

Build the binary and create the small fixture:

```sh
blood build --release -o .tmp/bloodkill
python3 - <<'PY'
from pathlib import Path
root = Path('.tmp/bench-fixture')
for i in range(100):
    project = root / f'project-{i:03d}'
    (project / 'src' / 'nested').mkdir(parents=True, exist_ok=True)
    package = project / ('node_modules' if i % 2 == 0 else '.venv') / 'pkg'
    package.mkdir(parents=True, exist_ok=True)
    for j in range(10):
        (package / f'file-{j:02d}.dat').write_bytes(bytes([i % 256]) * 4096)
PY
python3 scripts/bench.py .tmp/bench-fixture -n 7 --bin .tmp/bloodkill --mode discovery
python3 scripts/bench.py .tmp/bench-fixture -n 7 --bin .tmp/bloodkill
python3 scripts/bench.py .tmp/bench-fixture -n 7 --bin .tmp/bloodkill --threads 1
python3 scripts/bench.py .tmp/bench-fixture -n 7 --bin .tmp/bloodkill --threads 4
```

The larger fixture used 40 projects, each with a `node_modules/pkg` directory
containing 100 4 KiB files. Recreate it with:

```sh
python3 - <<'PY'
from pathlib import Path
root = Path('.tmp/bench-heavy')
for i in range(40):
    package = root / f'project-{i:03d}' / 'node_modules' / 'pkg'
    package.mkdir(parents=True, exist_ok=True)
    for j in range(100):
        (package / f'file-{j:03d}.dat').write_bytes(bytes([i % 256]) * 4096)
PY
```

Run the same four benchmark commands against `.tmp/bench-heavy`.
For the deep-tree run, recreate this fixture:

```sh
python3 - <<'PY'
from pathlib import Path
root = Path('.tmp/bench-deep')
for i in range(64):
    project = root / f'project-{i:03d}'
    package = project / 'node_modules' / 'pkg'
    package.mkdir(parents=True, exist_ok=True)
    for j in range(8):
        (package / f'file-{j:02d}.dat').write_bytes(bytes([i % 256]) * 4096)
    frontier = [project / 'source']
    for depth in range(4):
        next_frontier = []
        for parent in frontier:
            for branch in range(4):
                child = parent / f'd{depth}-b{branch}'
                child.mkdir(parents=True, exist_ok=True)
                next_frontier.append(child)
        frontier = next_frontier
PY
```

Use the same benchmark commands with `.tmp/bench-deep`. The serial baseline
was built from commit `dc09387`; create a temporary worktree at that commit
and build a second binary to reproduce the comparison.
Measure interactive latency with a large fixture containing project-N paths:

```sh
python3 - <<'PY'
from pathlib import Path
root = Path('.tmp/bench-live')
for i in range(1500):
    target = root / f'project-{i:04d}' / 'node_modules' / 'pkg'
    target.mkdir(parents=True, exist_ok=True)
    (target / 'payload.bin').write_bytes(bytes([i % 251]) * 4096)
PY
python3 scripts/bench_tui.py .tmp/bench-live -n 5 --bin .tmp/bloodkill
python3 scripts/bench_tui.py .tmp/bench-live -n 1 --bin .tmp/bloodkill --quit-after-first
python3 scripts/bench_tui.py .tmp/bench-live -n 1 --bin .tmp/bloodkill --resize-after-first
python3 scripts/bench_discovery_compare.py .tmp/bench-deep -n 7 --bin .tmp/bloodkill
NP_KILL="$(npm exec --yes --package=npkill@1.0.0 -- sh -c 'command -v npkill')"
python3 scripts/bench_discovery_compare.py .tmp/bench-deep -n 7 --bin .tmp/bloodkill --npkill "$NP_KILL"
```

`scripts/bench.py` reports wall time, CPU time, peak RSS, and result counts.
The `fd` and npkill comparison above covers discovery only; the disk-usage
tools have a separate apparent-size comparison. No deliberate page-cache drop
was performed, so cold-cache results are not available. The real-project and
million-entry runs are on the NVMe volume; there is no HDD comparison from
this host.

### Cold and warm cache benchmark

The opt-in `Cache benchmark` workflow runs on a disposable GitHub-hosted Linux
runner. It creates 100 `node_modules` directories with 100,000 one-byte files,
clears kernel page, dentry, and inode caches before each cold trial, then does
one unmeasured warm-up and three warm trials on the same tree. Every sample
includes wall time, user/system CPU, peak RSS, scan counts, and apparent bytes;
the script fails if scan totals change between cache modes. GitHub Actions
keeps the JSON report as a downloadable `bloodkill-cache-benchmark` artifact.

To reproduce locally, provide a Linux host where a cache flush is authorized
and use:

```sh
python3 scripts/create_size_fixture.py .tmp/bench-cache \
  --projects 100 --packages 1 --files-per-package 1000 --file-size 1
python3 scripts/bench_cache_modes.py .tmp/bench-cache \
  --bin .tmp/bloodkill-audit --runs 3 --mode combined \
  --output .tmp/bench-cache-results.json
```

`--warm-only` exercises the harness without requesting elevated cache access.
It emits only warm-cache results and must not be presented as a cold-cache
measurement.

The first workflow run on 2026-12-29 used a GitHub-hosted Linux runner
(kernel 7.0.0-1024-azure, x86_64, 4 CPUs, `/dev/sda1` ext4). It scanned the
100,000-file fixture in combined discovery and size mode. Each run found all
100 dependency directories, counted 100,000 files and 100,000 apparent bytes,
and reported zero errors. Wall time includes process startup and JSON output.

| Cache mode | Raw wall samples | Median wall | Median user CPU | Median system CPU | Median peak RSS |
|---|---|---:|---:|---:|---:|
| Cold | 370.3, 395.4, 492.5 ms | 395.4 ms | 0.06 s | 1.21 s | 3,516 KiB |
| Warm | 106.1, 102.7, 103.2 ms | 103.2 ms | 0.07 s | 0.32 s | 3,548 KiB |

On this fixture, the cold median was 3.83x the warm median. GNU `time` CPU
counters are coarse for short runs, and this single runner result does not
establish a general cold-versus-warm ratio. It also does not provide an HDD
comparison; the runner reports ext4 on `/dev/sda1`, without a reliable device
class in the benchmark output.

### Million-entry scan

Three discovery-only and combined scans used a controlled tree on 2026-12-28
on the same Linux x86_64, kernel 7.3.11-300.fc45, NTFS3 NVMe volume. It had
1,000 `node_modules` directories, each containing 1,000 one-byte regular
files: 1,000,000 file entries and 1,000,000 apparent file bytes total. There
were no symlinks or hard links. The scan found all 1,000 matches with zero
reported errors. Discovery-only stops at each dependency directory, so it
does not enumerate the million files; the combined mode does. The release
binary used for this scan was 1,324,792 bytes.

| Mode | Raw wall samples | Median wall | Median user CPU | Median system CPU | Median peak RSS | Files counted | Files/second |
|---|---|---:|---:|---:|---:|---:|---:|
| Discovery only | 11.0, 7.4, 6.8 ms | 7.4 ms | 0.00 s | 0.01 s | 3,736 KiB | 0 | — |
| Discovery + size | 659.7, 518.7, 521.8 ms | 521.8 ms | 0.31 s | 10.73 s | 6,388 KiB | 1,000,000 | 1.92 million |

The combined throughput is counted file entries divided by process wall time,
including startup. GNU `time` CPU counters are coarse; system CPU totals
aggregate work across workers and can exceed elapsed wall time. A one-run PTY
scan of the same fixture showed its first row at 163.7 ms and completion at
1.127 s. This is a single responsiveness sample, not a median.

### Release 0.1.2 rerun

The merged release was rebuilt with Blood 0.0.24 and rechecked on 2026-12-29.
The host was Linux x86_64, kernel 7.3.11-300.fc45, using an NTFS3 filesystem
on an NVMe SSD. Seven warm-cache discovery runs on `.tmp/bench-deep` returned
the same 64 canonical paths from BloodKill, `fd`, and npkill. Median
process-to-exit times, including startup and output, were:

| Tool | Version | Median wall | Relative to BloodKill |
|---|---|---:|---:|
| BloodKill | 0.1.2 | 14.59 ms | 1.00x |
| fd | 10.5.2 | 18.69 ms | 1.28x |
| npkill | 1.0.0 | 194.45 ms | 13.33x |

Five warm-cache size runs on `.tmp/bench-size-repro` used the same 64
dependency directories, 8,192 regular files, and 33,554,432 apparent file
bytes described above. Medians and file-byte validation were:

| Tool | Version | Median wall | Median peak RSS | Reported bytes | Matches regular-file bytes? |
|---|---|---:|---:|---:|:---:|
| BloodKill | 0.1.2 | 6.75 ms | 3,260 KiB | 33,554,432 | yes |
| dust | 1.2.8 | 37.27 ms | 10,228 KiB | 35,926,016 | no |
| gdu | development | 12.15 ms | 22,044 KiB | 33,554,432 | yes |
| dua-cli | 3.2.0 | 12.87 ms | 4,456 KiB | 35,913,728 | no |
| ncdu | 2.11.1 | 16.71 ms | 3,712 KiB | 33,554,432 | yes |

The fixture has no symlinks or hard links. The differing dust and dua-cli
totals are reported as measured and are not treated as equivalent apparent
regular-file totals. These results describe only this fixture and this host;
they are not a general performance ranking. The host has no HDD. A deliberate
page-cache drop was unavailable to this unprivileged run, so these are
warm-cache results only.

Reproduce the release 0.1.2 rerun from its tag. This keeps the measured
application version fixed when running these commands from a newer checkout:

```sh
git worktree add --detach .tmp/bloodkill-v0.1.2 v0.1.2
(cd .tmp/bloodkill-v0.1.2 && mkdir -p .tmp && \
  BLOOD_TOOLCHAIN=0.0.24 blood build --release -o .tmp/bloodkill-bench-current)
NP_KILL="$(npm exec --yes --package=npkill@1.0.0 -- sh -c 'command -v npkill')"
python3 scripts/bench_discovery_compare.py .tmp/bench-deep -n 7 \
  --bin .tmp/bloodkill-v0.1.2/.tmp/bloodkill-bench-current --npkill "$NP_KILL"
python3 scripts/bench_size_tools.py .tmp/bench-size-repro \
  --bin .tmp/bloodkill-v0.1.2/.tmp/bloodkill-bench-current -n 5
rm .tmp/bloodkill-v0.1.2/.tmp/bloodkill-bench-current
git worktree remove .tmp/bloodkill-v0.1.2
```

Recreate the fixture and reproduce the two CLI measurements with:

```sh
python3 scripts/create_size_fixture.py .tmp/bench-million \
  --projects 1000 --packages 1 --files-per-package 1000 --file-size 1
python3 scripts/bench.py .tmp/bench-million -n 3 \
  --bin .tmp/bloodkill --mode discovery
python3 scripts/bench.py .tmp/bench-million -n 3 --bin .tmp/bloodkill
python3 scripts/bench_tui.py .tmp/bench-million -n 1 --bin .tmp/bloodkill
```

### Release 0.1.3 cross-tool comparison (2026-12-29)

This is the current release comparison. It supersedes the older release
0.1.0 and 0.1.2 comparison rows above. The host was Linux x86_64, kernel
7.3.11-300.fc45, on an NVMe SSD using NTFS3 at `/dev/nvme0n1p4`. The BloodKill
release binary was built with Blood 0.0.24. These are warm-cache measurements
from one host, not a general performance ranking.

The tool set covers direct cleanup tools—[npkill](https://github.com/voidcosmos/npkill),
[BunKill](https://github.com/codingstark-dev/bunkill),
[depsclean](https://github.com/panz3r/depsclean), and
[cleandev](https://github.com/Sanchitv3/cleandev)—along with [fd](https://github.com/sharkdp/fd)
for discovery and [GNU du](https://www.gnu.org/software/coreutils/manual/html_node/du-invocation.html),
[dust](https://github.com/bootandy/dust), [gdu](https://github.com/dundee/gdu),
[dua-cli](https://github.com/Byron/dua-cli), and [ncdu](https://dev.yorhel.nl/ncdu)
for disk usage. Tested versions were BloodKill 0.1.3, fd 10.5.2, npkill
1.0.0, BunKill 1.0.4, cleandev npm package 1.0.4, depsclean release tag
v1.0.2, dust 1.2.8, gdu's development build, dua-cli 3.2.0, ncdu 2.11.1, and
GNU coreutils du 9.11. Bun was 1.3.9. The cleandev CLI reports 1.0.0 from
`--version` even though npm metadata for the installed package is 1.0.4;
depsclean's version command reports `dev` for the v1.0.2 release build.

All timed results below include process startup with output captured. Each
tool got one unmeasured warm-up run before seven measured runs. Tool order
rotated between runs. No benchmark command deleted or changed fixture
contents. Discovery and cleanup harnesses checked paths on every run; the
disk-usage harness checked reported byte totals on every run. Disk-usage wall
times also include the GNU `time` wrapper.

#### Directory discovery only

The fixture had 22,017 directories, 512 regular files, and 64 `node_modules`
targets. BloodKill used `--discovery-only`; npkill used `--no-stats`; fd used
hidden/no-ignore directory matching. Each returned the same canonical set of
64 paths.

| Tool | Version | Median wall | Relative to BloodKill |
|---|---:|---:|---:|
| BloodKill | 0.1.3 | 14.34 ms | 1.00x |
| fd | 10.5.2 | 16.74 ms | 1.17x |
| npkill | 1.0.0 | 200.86 ms | 14.01x |

Raw wall samples, milliseconds:

- BloodKill: 14.01, 14.59, 14.82, 14.54, 14.21, 13.49, 14.34
- fd: 18.48, 15.07, 15.89, 16.74, 19.08, 16.01, 18.05
- npkill: 200.06, 200.86, 206.61, 200.49, 197.05, 202.69, 201.12

The same exact-path check on the real local Projects tree returned 1,927
paths from BloodKill and npkill. Seven warm-cache runs measured medians of
123.63 ms and 347.38 ms, respectively (2.81x relative to BloodKill). Raw
samples, milliseconds:

- BloodKill: 120.44, 121.42, 120.36, 124.49, 123.63, 132.81, 123.94
- npkill: 319.15, 332.48, 347.38, 336.76, 367.59, 377.04, 352.68

The root path is omitted. `fd` was not included in this real-tree timing:
its one-run check found 2,635 paths, including 708 nested `node_modules`
directories inside other dependency directories, while BloodKill and npkill
both returned 1,927. BloodKill stops candidate discovery at a matched target;
the `fd` result therefore did not represent the same path set.

#### Cleanup scan with size or metadata

The fixture had 64 `node_modules` directories, 8,192 regular files, and
33,554,432 apparent file bytes. The tools used their non-destructive output
mode and each returned the same 64 canonical target paths. BloodKill and
npkill calculated sizes; BunKill used `--dry-run`; cleandev used `scan --json`;
depsclean used `scan --format json`. Npkill also omitted age calculation.

| Tool | Version | Median wall | Relative to BloodKill | Reported bytes |
|---|---:|---:|---:|---:|
| BloodKill | 0.1.3 | 5.79 ms | 1.00x | 33,554,432 |
| depsclean | v1.0.2 release tag | 17.19 ms | 2.97x | 33,554,432 |
| BunKill | 1.0.4 | 56.75 ms | 9.79x | rounded human-readable output |
| npkill | 1.0.0 | 174.06 ms | 30.04x | 39,845,888 |
| cleandev | npm 1.0.4 | 214.23 ms | 36.97x | 33,554,432 |

BunKill's dry-run output is human-readable rather than JSON, so the harness
validates its listed paths and count but does not compare its rounded size
text. Npkill's total differs from the regular-file apparent-byte reference,
so its time is an end-to-end cleanup scan measurement, not a size-equivalent
speed comparison. The same warning applies to any direct size ranking when
tools report different totals.

Raw wall samples, milliseconds:

- BloodKill: 5.71, 5.56, 5.79, 6.03, 5.59, 6.40, 6.99
- npkill: 171.37, 176.92, 176.24, 174.45, 168.94, 171.41, 174.06
- BunKill: 57.53, 58.17, 55.44, 56.34, 58.93, 56.75, 54.00
- cleandev: 214.37, 220.57, 210.00, 211.49, 210.39, 214.23, 222.61
- depsclean: 17.09, 16.46, 17.85, 17.35, 14.90, 17.19, 19.85

#### Apparent-size traversal

The dependency-only fixture contained 1,665 directories, 64 target
`node_modules` directories, 8,192 regular files, and exactly 33,554,432
apparent file bytes. The benchmark used `--apparent-size`/equivalent options
where available. Each tool scanned the same fixture. GNU `time` wrapped each
process for CPU and peak-RSS data. Wall samples include that wrapper.

| Tool | Version | Median wall | Median peak RSS | Reported bytes | Byte total matches? |
|---|---:|---:|---:|---:|:---:|
| BloodKill | 0.1.3 | 6.64 ms | 3,436 KiB | 33,554,432 | yes |
| gdu | development build | 13.44 ms | 22,268 KiB | 33,554,432 | yes |
| GNU du | coreutils 9.11 | 16.78 ms | 2,148 KiB | 33,554,432 | yes |
| ncdu | 2.11.1 | 15.89 ms | 3,668 KiB | 33,554,432 | yes |
| dua-cli | 3.2.0 | 12.86 ms | 4,492 KiB | 35,913,728 | no |
| dust | 1.2.8 | 31.69 ms | 10,452 KiB | 35,926,016 | no |

BloodKill, gdu, GNU du, and ncdu reported the fixture's regular-file
apparent-byte total. Dust and dua-cli included additional apparent directory
metadata on this filesystem, so their timings are included for reference but
their byte totals are not treated as equivalent. GNU `time` reports CPU in
hundredths of a second; those short-run CPU medians are coarse.

Raw wall samples, milliseconds:

- BloodKill: 8.65, 5.93, 6.83, 6.64, 6.28, 5.76, 6.90
- dust: 31.54, 30.92, 31.96, 31.60, 31.98, 31.69, 32.72
- gdu: 14.01, 14.27, 15.44, 13.44, 12.65, 13.35, 11.87
- dua-cli: 14.48, 12.86, 14.01, 8.42, 12.10, 12.06, 16.79
- ncdu: 16.09, 16.94, 15.34, 15.48, 15.89, 17.81, 14.25
- GNU du: 13.21, 13.16, 21.23, 16.78, 21.30, 15.95, 19.95

Reproduce the release comparison with a visible fixture directory. BunKill
and depsclean skip hidden directories by default, so do not put this fixture
under `.tmp`:

```sh
mkdir -p bench-market/discovery
python3 - <<'PY'
from pathlib import Path
root = Path('bench-market/discovery')
for i in range(64):
    project = root / f'project-{i:03d}'
    package = project / 'node_modules' / 'pkg'
    package.mkdir(parents=True, exist_ok=True)
    for j in range(8):
        (package / f'file-{j:02d}.dat').write_bytes(bytes([i % 256]) * 4096)
    frontier = [project / 'source']
    for depth in range(4):
        next_frontier = []
        for parent in frontier:
            for branch in range(4):
                child = parent / f'd{depth}-b{branch}'
                child.mkdir(parents=True, exist_ok=True)
                next_frontier.append(child)
        frontier = next_frontier
PY
python3 scripts/create_size_fixture.py bench-market/size \
  --projects 64 --packages 8 --files-per-package 16 --file-size 4096
blood build --release -o .tmp/bloodkill-bench
NP_KILL="$(npm exec --yes --package=npkill@1.0.0 -- sh -c 'command -v npkill')"
BUN_KILL="$(npm exec --yes --package=bunkill@1.0.4 -- sh -c 'command -v bunkill')"
CLEAN_DEV="$(npm exec --yes --package=cleandev@1.0.4 -- sh -c 'command -v cleandev')"
mkdir -p .tmp/bench-tools/bin
GOBIN="$PWD/.tmp/bench-tools/bin" go install github.com/panz3r/depsclean/cmd/depsclean@v1.0.2
python3 scripts/bench_discovery_compare.py bench-market/discovery -n 7 \
  --bin .tmp/bloodkill-bench --npkill "$NP_KILL"
python3 scripts/bench_discovery_compare.py /path/to/Projects -n 7 --no-fd \
  --bin .tmp/bloodkill-bench --npkill "$NP_KILL"
python3 scripts/bench_cleanup_compare.py bench-market/size -n 7 \
  --bin .tmp/bloodkill-bench --npkill "$NP_KILL" --bunkill "$BUN_KILL" \
  --cleandev "$CLEAN_DEV" --depsclean .tmp/bench-tools/bin/depsclean
python3 scripts/bench_size_tools.py bench-market/size --bin .tmp/bloodkill-bench -n 7
```
