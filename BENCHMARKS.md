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
| Discovery + size | Blood pool width | 4.24 ms |
| Discovery + size | 1 | 6.87 ms |
| Discovery + size | 4 | 4.67 ms |

The larger fixture contains 40 projects, 40 `node_modules` directories, and
4,000 4 KiB files (41 traversed directories). Five runs were measured for
each row:

| Mode | Size workers | Median wall time |
|---|---:|---:|
| Discovery only | n/a | 1.03 ms |
| Discovery + size | Blood pool width | 4.60 ms |
| Discovery + size | 1 | 9.29 ms |
| Discovery + size | 4 | 5.02 ms |

On the larger warm-cache fixture, pool-width size scans took 4.60 ms median
versus 9.29 ms with one worker; four workers measured 5.02 ms. On the smaller
fixture, worker scheduling overhead is visible and the pool was faster than
one or four explicit workers. One representative larger-fixture run used
3,064 KiB maximum RSS, 0.01 s
system CPU time, and 0.00 s user CPU time as reported by `/usr/bin/time -v`;
short-run CPU and wall-time resolution is coarse. The release binary was
1,275,272 bytes.

### Raw samples

Small fixture, seconds:

- discovery: 0.002894, 0.001605, 0.002928, 0.001889, 0.002289, 0.002643, 0.002998
- combined, pool: 0.007636, 0.004244, 0.004361, 0.004239, 0.003919, 0.004052, 0.003401
- combined, 1 worker: 0.007440, 0.006874, 0.007380, 0.006902, 0.006196, 0.004319, 0.004280
- combined, 4 workers: 0.005364, 0.004840, 0.004666, 0.004836, 0.004568, 0.003209, 0.003944

Larger fixture, seconds:

- discovery: 0.001030, 0.001124, 0.001221, 0.001000, 0.000880
- combined, pool: 0.005126, 0.004777, 0.004561, 0.004219, 0.004598
- combined, 1 worker: 0.011849, 0.008268, 0.009293, 0.009658, 0.008889
- combined, 4 workers: 0.004949, 0.004999, 0.005364, 0.005541, 0.005016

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
