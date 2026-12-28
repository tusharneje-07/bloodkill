#!/usr/bin/env python3
"""Compare BloodKill and fd directory discovery on the same tree."""
import argparse
import json
import re
import shutil
import statistics
import subprocess
import time
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("path", help="directory tree to scan")
parser.add_argument("--bin", default="./bloodkill", help="BloodKill executable")
parser.add_argument("--fd", default="fd", help="fd executable")
parser.add_argument("-n", "--runs", type=int, default=7)
args = parser.parse_args()
if args.runs < 1:
    parser.error("--runs must be positive")
fd = shutil.which(args.fd)
if fd is None:
    parser.error(f"fd executable not found: {args.fd}")
binary = str(Path(args.bin).resolve())
root = str(Path(args.path).resolve())
if not Path(binary).is_file():
    parser.error(f"BloodKill executable not found: {binary}")

commands = {
    "bloodkill": [binary, "--path", root, "--no-tui", "--discovery-only"],
    "fd": [fd, "--hidden", "--no-ignore", "--type", "d",
           r"^(node_modules|venv|\.venv)$", root],
}
samples = {name: [] for name in commands}
counts = {}
for run_index in range(args.runs):
    names = list(commands)
    if run_index % 2:
        names.reverse()
    for name in names:
        command = commands[name]
        started = time.perf_counter()
        result = subprocess.run(command, check=True, text=True, capture_output=True)
        samples[name].append(time.perf_counter() - started)
        if name == "bloodkill":
            match = re.search(r"Matches: (\d+)", result.stdout)
            if match is None:
                raise RuntimeError("BloodKill output omitted its match count")
            count = int(match.group(1))
        else:
            count = sum(bool(line) for line in result.stdout.splitlines())
        if name in counts and counts[name] != count:
            raise RuntimeError(f"{name} returned inconsistent result counts")
        counts[name] = count

if counts["bloodkill"] != counts["fd"]:
    raise RuntimeError(f"result count mismatch: {counts}")
print(json.dumps({
    "root": root,
    "runs": args.runs,
    "operation": "directory discovery only; no size calculation",
    "matches": counts,
    "seconds": samples,
    "median_seconds": {name: statistics.median(values)
                       for name, values in samples.items()},
    "speed_ratio_fd_over_bloodkill": (
        statistics.median(samples["fd"])
        / statistics.median(samples["bloodkill"])
    ),
}, indent=2))
