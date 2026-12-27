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
| Discovery only | n/a | 2.27 ms |
| Discovery + size | Blood pool width | 3.49 ms |
| Discovery + size | 1 | 3.39 ms |
| Discovery + size | 4 | 3.20 ms |

The larger fixture contains 40 projects, 40 `node_modules` directories, and
4,000 4 KiB files (41 traversed directories). Five runs were measured for
each row:

| Mode | Size workers | Median wall time |
|---|---:|---:|
| Discovery only | n/a | 1.11 ms |
| Discovery + size | Blood pool width | 3.11 ms |
| Discovery + size | 1 | 6.47 ms |
| Discovery + size | 4 | 3.69 ms |

On the larger warm-cache fixture, pool-width size scans took 3.11 ms median
versus 6.47 ms with one worker; four workers measured 3.69 ms. On the smaller
fixture, all three size modes were close. One representative larger-fixture
run used 3,092 KiB maximum RSS, 0.02 s system CPU time, and 0.00 s user CPU time as reported by
`/usr/bin/time -v`; short-run CPU and wall-time resolution is coarse. The
release binary was 1,303,560 bytes.

### Raw samples

Small fixture, seconds:

- discovery: 0.002803, 0.001588, 0.002271, 0.002189, 0.002129, 0.002737, 0.002478
- combined, pool: 0.003773, 0.003727, 0.003488, 0.003596, 0.002473, 0.003374, 0.003290
- combined, 1 worker: 0.005893, 0.005529, 0.004994, 0.002732, 0.003322, 0.003389, 0.003219
- combined, 4 workers: 0.004556, 0.003088, 0.003773, 0.003831, 0.003198, 0.002101, 0.003101

Larger fixture, seconds:

- discovery: 0.001110, 0.001107, 0.001223, 0.001076, 0.001044
- combined, pool: 0.003705, 0.004538, 0.002931, 0.003114, 0.002380
- combined, 1 worker: 0.007065, 0.008806, 0.006473, 0.004467, 0.004452
- combined, 4 workers: 0.005488, 0.003689, 0.003822, 0.003493, 0.003456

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
