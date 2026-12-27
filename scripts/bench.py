#!/usr/bin/env python3
"""Repeatable wall-time benchmark for BloodKill's JSON scan mode."""
import argparse
import json
import os
import statistics
import subprocess
import time

parser = argparse.ArgumentParser()
parser.add_argument("path")
parser.add_argument("-n", "--runs", type=int, default=5)
parser.add_argument("--bin", default="./bloodkill")
parser.add_argument("--mode", choices=("combined", "discovery"), default="combined")
parser.add_argument("--threads", type=int, help="discovery and size workers; omitted means pool width")
args = parser.parse_args()
if args.runs < 1:
    parser.error("--runs must be positive")
if args.threads is not None and args.threads < 1:
    parser.error("--threads must be positive")

exe = os.path.abspath(args.bin)
samples = []
last = None
for _ in range(args.runs):
    command = [exe, "--path", args.path, "--no-tui", "--json"]
    if args.mode == "discovery":
        command.append("--discovery-only")
    if args.threads is not None:
        command.extend(("--threads", str(args.threads)))
    started = time.perf_counter()
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    samples.append(time.perf_counter() - started)
    last = json.loads(result.stdout)

print(json.dumps({
    "mode": args.mode,
    "threads": args.threads,
    "binary": exe,
    "root": os.path.abspath(args.path),
    "runs": args.runs,
    "seconds": samples,
    "median_seconds": statistics.median(samples),
    "directories_scanned": last["directories_scanned"],
    "matches": len(last["matches"]),
}, indent=2))
