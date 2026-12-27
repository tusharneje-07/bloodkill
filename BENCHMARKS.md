# Benchmarks

## Local scanner measurements

Measured on 2026-12-27 from a release executable built with Blood 0.0.24.
All runs used warm local filesystem caches on Linux x86_64, kernel
7.3.6-300.fc45, an NTFS3 filesystem on `/dev/nvme0n1p4`. These are local
workload measurements, not comparisons with other tools.

The small fixture contains 100 projects, 100 dependency directories, and
1,000 4 KiB files (301 traversed directories). Seven runs were measured for
each row:

| Mode | Size workers | Median wall time |
|---|---:|---:|
| Discovery only | n/a | 2.64 ms |
| Discovery + size | Blood pool width | 4.56 ms |
| Discovery + size | 1 | 5.72 ms |
| Discovery + size | 4 | 4.49 ms |

The larger fixture contains 40 projects, 40 `node_modules` directories, and
4,000 4 KiB files (41 traversed directories). Five runs were measured for
each row:

| Mode | Size workers | Median wall time |
|---|---:|---:|
| Discovery only | n/a | 1.32 ms |
| Discovery + size | Blood pool width | 4.56 ms |
| Discovery + size | 1 | 12.60 ms |
| Discovery + size | 4 | 6.28 ms |

On the larger warm-cache fixture, pool-width size scans took 4.56 ms median
versus 12.60 ms with one worker; four workers measured 6.28 ms. On the smaller
fixture, worker scheduling overhead is visible and the pool and four workers
were close. One representative larger-fixture run used 3,044 KiB maximum RSS,
0.01 s system CPU time, and 0.00 s user CPU time as reported by
`/usr/bin/time -v`; short-run CPU and wall-time resolution is coarse. The
release binary was 1,300,008 bytes.

### Raw samples

Small fixture, seconds:

- discovery: 0.003132, 0.002635, 0.002532, 0.002407, 0.003161, 0.003750, 0.002328
- combined, pool: 0.006419, 0.003788, 0.004111, 0.005059, 0.004699, 0.003441, 0.004562
- combined, 1 worker: 0.006825, 0.006978, 0.008159, 0.005724, 0.005323, 0.005560, 0.004177
- combined, 4 workers: 0.005478, 0.003549, 0.004486, 0.005127, 0.005306, 0.003846, 0.004142

Larger fixture, seconds:

- discovery: 0.001192, 0.001317, 0.000988, 0.001335, 0.001501
- combined, pool: 0.005478, 0.003623, 0.004323, 0.004558, 0.005323
- combined, 1 worker: 0.013594, 0.013678, 0.012603, 0.010125, 0.007684
- combined, 4 workers: 0.007102, 0.006244, 0.006559, 0.006276, 0.005208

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
`scripts/bench.py` reports wall time and result counts. It does
not yet measure time to first TUI result, terminal frame latency, cold-cache
behavior, disk variation, or comparative tools. No npkill/fd/dust/gdu/dua-cli/
ncdu comparison has been run, so no comparative speed claim is made.
