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
| Discovery only | n/a | 3.09 ms |
| Discovery + size | Blood pool width | 5.11 ms |
| Discovery + size | 1 | 5.49 ms |
| Discovery + size | 4 | 3.25 ms |

The larger fixture contains 40 projects, 40 `node_modules` directories, and
4,000 4 KiB files (41 traversed directories). Five runs were measured for
each row:

| Mode | Size workers | Median wall time |
|---|---:|---:|
| Discovery only | n/a | 1.00 ms |
| Discovery + size | Blood pool width | 5.04 ms |
| Discovery + size | 1 | 11.61 ms |
| Discovery + size | 4 | 5.60 ms |

On the larger warm-cache fixture, pool-width size scans took 5.04 ms median
versus 11.61 ms with one worker; four workers measured 5.60 ms. On the smaller
fixture, worker scheduling overhead is visible and four workers were fastest.
One representative larger-fixture run used 3,084 KiB maximum RSS, 0.01 s
system CPU time, and 0.00 s user CPU time as reported by `/usr/bin/time -v`;
short-run CPU and wall-time resolution is coarse. The release binary was
1,277,144 bytes.

### Raw samples

Small fixture, seconds:

- discovery: 0.002982, 0.003210, 0.003629, 0.002124, 0.003490, 0.003093, 0.002108
- combined, pool: 0.004588, 0.004172, 0.002935, 0.005112, 0.007082, 0.006190, 0.005623
- combined, 1 worker: 0.005217, 0.005488, 0.003385, 0.003707, 0.006356, 0.007485, 0.007489
- combined, 4 workers: 0.004605, 0.004066, 0.002809, 0.003109, 0.002837, 0.003247, 0.004577

Larger fixture, seconds:

- discovery: 0.000995, 0.000711, 0.000691, 0.001107, 0.001033
- combined, pool: 0.004979, 0.005123, 0.004522, 0.005356, 0.005036
- combined, 1 worker: 0.008546, 0.011359, 0.014984, 0.014139, 0.011614
- combined, 4 workers: 0.006250, 0.006308, 0.005596, 0.004625, 0.005581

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
