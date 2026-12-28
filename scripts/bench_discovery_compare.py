#!/usr/bin/env python3
"""Compare exact BloodKill, fd, and optional npkill discovery path sets."""
import argparse
import json
import shutil
import statistics
import subprocess
import time
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("path", help="directory tree to scan")
parser.add_argument("--bin", default="./bloodkill", help="BloodKill executable")
parser.add_argument("--fd", default="fd", help="fd executable")
parser.add_argument("--npkill", help="npkill executable; leave unset to omit it")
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
    "bloodkill": [binary, "--path", root, "--discovery-only", "--json"],
    "fd": [fd, "--hidden", "--no-ignore", "--type", "d",
           r"^(node_modules|venv|\.venv)$", root],
}
if args.npkill:
    npkill = shutil.which(args.npkill)
    if npkill is None and Path(args.npkill).is_file():
        npkill = str(Path(args.npkill).resolve())
    if npkill is None:
        parser.error(f"npkill executable not found: {args.npkill}")
    commands["npkill"] = [
        npkill, "--directory", root, "--targets", "node_modules,venv,.venv",
        "--no-stats", "--json-stream", "--no-ignore-default",
    ]
samples = {name: [] for name in commands}
path_sets = {name: [] for name in commands}


def canonical(path):
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = Path(root) / candidate
    return str(candidate.resolve())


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
            found = {canonical(item["path"]) for item in json.loads(result.stdout)["matches"]}
        elif name == "fd":
            found = {canonical(line) for line in result.stdout.splitlines() if line}
        else:
            found = {
                canonical(json.loads(line)["result"]["path"])
                for line in result.stdout.splitlines() if line
            }
        if path_sets[name] and path_sets[name][-1] != found:
            raise RuntimeError(f"{name} returned inconsistent path sets across runs")
        path_sets[name].append(found)

reference = path_sets["bloodkill"][-1]
for name, runs in path_sets.items():
    found = runs[-1]
    if found != reference:
        missing = sorted(reference - found)
        extra = sorted(found - reference)
        raise RuntimeError(f"{name} path mismatch: missing={missing}, extra={extra}")
print(json.dumps({
    "root": root,
    "runs": args.runs,
    "operation": "directory discovery only; no size calculation",
    "matches": {name: len(values[-1]) for name, values in path_sets.items()},
    "equivalent_path_sets": True,
    "seconds": samples,
    "median_seconds": {name: statistics.median(values)
                       for name, values in samples.items()},
    "reference_over_bloodkill_ratio": {
        name: statistics.median(values) / statistics.median(samples["bloodkill"])
        for name, values in samples.items() if name != "bloodkill"
    },
}, indent=2))
