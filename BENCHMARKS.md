# Benchmarks

## Local discovery and size scan

Measured on 2026-12-27 with the release executable built from this checkout.
This is a repeatable smoke benchmark, not a comparison against other tools.

| Item | Value |
|---|---:|
| Host | Linux x86_64, kernel 7.3.6-300.fc45 |
| Filesystem | ntfs3 on `/dev/nvme0n1p4` |
| Workload | 100 projects; 100 dependency dirs; 1,000 files of 4 KiB each |
| Traversal | 301 directories visited; 100 matches |
| Runs | 7, warm local runs |
| Discovery-only median wall time | 2.13 ms |
| Combined discovery + size median wall time | 4.30 ms |
| Binary size | 1,242,808 bytes |

Discovery-only raw times (seconds): 0.002414, 0.002244, 0.002134, 0.001956,
0.002071, 0.002196, 0.002058.

Combined raw times (seconds): 0.005264, 0.004929, 0.004330, 0.004305,
0.004066, 0.002765, 0.002403.

Reproduce with:

```sh
python3 - <<'PY'
from pathlib import Path
root=Path('.tmp/bench-fixture'); root.mkdir(parents=True,exist_ok=True)
for i in range(100):
    p=root/f'project-{i:03d}'; (p/'src'/'nested').mkdir(parents=True,exist_ok=True)
    d=p/('node_modules' if i%2==0 else '.venv')/'pkg'; d.mkdir(parents=True,exist_ok=True)
    for j in range(10): (d/f'file-{j:02d}.dat').write_bytes(bytes([i%256])*4096)
PY
blood build --release -o bloodkill
python3 scripts/bench.py .tmp/bench-fixture -n 7 --bin ./bloodkill
python3 scripts/bench.py .tmp/bench-fixture -n 7 --mode discovery --bin ./bloodkill
```

The runner reports wall time and result counts in combined and discovery-only
modes. It does not yet measure RSS, CPU time, or time to first result. No
npkill/fd/dust/gdu/dua-cli/ncdu comparison
has been run, so no comparative speed claim is made. This small warm-cache
workload is not representative of a large filesystem.
