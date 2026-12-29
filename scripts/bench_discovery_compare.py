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
parser.add_argument("--no-fd", action="store_true", help="omit fd when its nested-target scope differs")
parser.add_argument("--npkill", help="npkill executable; leave unset to omit it")
parser.add_argument("-n", "--runs", type=int, default=7)
args = parser.parse_args()
if args.runs < 1:
    parser.error("--runs must be positive")
fd = None if args.no_fd else shutil.which(args.fd)
if not args.no_fd and fd is None:
    parser.error(f"fd executable not found: {args.fd}")
binary = str(Path(args.bin).resolve())
root = str(Path(args.path).resolve())
if not Path(binary).is_file():
    parser.error(f"BloodKill executable not found: {binary}")

commands = {
    "bloodkill": [binary, "--path", root, "--discovery-only", "--json"],
}
if fd:
    commands["fd"] = [fd, "--hidden", "--no-ignore", "--type", "d",
                      r"^(node_modules|venv|\.venv)$", root]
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


def mismatch(name, reference, found, stage):
    missing = sorted(reference - found)
    extra = sorted(found - reference)
    return (
        f"{name} path mismatch during {stage}: missing={len(missing)}, extra={len(extra)}, "
        f"missing_sample={missing[:5]}, extra_sample={extra[:5]}"
    )


def run_tool(name):
    started = time.perf_counter()
    result = subprocess.run(commands[name], check=True, text=True, capture_output=True)
    elapsed = time.perf_counter() - started
    if name == "bloodkill":
        found = {canonical(item["path"]) for item in json.loads(result.stdout)["matches"]}
    elif name == "fd":
        found = {canonical(line) for line in result.stdout.splitlines() if line}
    else:
        found = {
            canonical(json.loads(line)["result"]["path"])
            for line in result.stdout.splitlines() if line
        }
    return found, elapsed


reference = None
for name in commands:
    found, _ = run_tool(name)
    if reference is None:
        reference = found
    elif found != reference:
        raise RuntimeError(mismatch(name, reference, found, "warm-up"))

for run_index in range(args.runs):
    names = list(commands)
    shift = run_index % len(names)
    names = names[shift:] + names[:shift]
    for name in names:
        found, elapsed = run_tool(name)
        if found != reference:
            raise RuntimeError(mismatch(name, reference, found, f"run {run_index + 1}"))
        samples[name].append(elapsed)
        path_sets[name].append(found)

print(json.dumps({
    "root": root,
    "runs": args.runs,
    "operation": "directory discovery only; no size calculation",
    "matches": {name: len(values[-1]) for name, values in path_sets.items()},
    "equivalent_path_sets": True,
    "cache_policy": "warm cache; one unmeasured correctness/warm-up run per tool",
    "seconds": samples,
    "median_seconds": {name: statistics.median(values)
                       for name, values in samples.items()},
    "reference_over_bloodkill_ratio": {
        name: statistics.median(values) / statistics.median(samples["bloodkill"])
        for name, values in samples.items() if name != "bloodkill"
    },
}, indent=2))
