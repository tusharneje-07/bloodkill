#!/usr/bin/env python3
"""Repeatable wall-time and resource benchmark for BloodKill's JSON scan mode."""
import argparse
import json
import os
import shutil
import statistics
import subprocess
import tempfile
import time

parser = argparse.ArgumentParser()
parser.add_argument("path")
parser.add_argument("-n", "--runs", type=int, default=5)
parser.add_argument("--bin", default="./bloodkill")
parser.add_argument("--mode", choices=("combined", "discovery"), default="combined")
parser.add_argument("--threads", type=int, help="discovery and size workers; omitted means pool width")
parser.add_argument("--time-bin", default="/usr/bin/time", help="GNU time executable (Linux)")
args = parser.parse_args()
if args.runs < 1:
    parser.error("--runs must be positive")
if args.threads is not None and args.threads < 1:
    parser.error("--threads must be positive")

exe = os.path.abspath(args.bin)
time_bin = shutil.which(args.time_bin)
if time_bin is None:
    parser.error(f"GNU time executable not found: {args.time_bin}")
samples = []
resource_samples = []
last = None
for _ in range(args.runs):
    command = [exe, "--path", args.path, "--no-tui", "--json"]
    if args.mode == "discovery":
        command.append("--discovery-only")
    if args.threads is not None:
        command.extend(("--threads", str(args.threads)))
    with tempfile.NamedTemporaryFile(prefix="bloodkill-time-") as metrics:
        wrapped = [time_bin, "-f", "%U\\t%S\\t%M", "-o", metrics.name, *command]
        started = time.perf_counter()
        result = subprocess.run(wrapped, capture_output=True, text=True, check=True)
        elapsed = time.perf_counter() - started
        metrics.seek(0)
        user_seconds, system_seconds, peak_rss_kib = metrics.read().decode().split()
    samples.append(elapsed)
    resource_samples.append({
        "user_seconds": float(user_seconds),
        "system_seconds": float(system_seconds),
        "peak_rss_kib": int(peak_rss_kib),
        "cpu_percent": (float(user_seconds) + float(system_seconds)) / elapsed * 100,
    })
    last = json.loads(result.stdout)

median_wall = statistics.median(samples)
median_user = statistics.median(item["user_seconds"] for item in resource_samples)
median_system = statistics.median(item["system_seconds"] for item in resource_samples)
median_rss = statistics.median(item["peak_rss_kib"] for item in resource_samples)
files_counted = sum(item["files"] for item in last["matches"])
apparent_bytes = sum(item["size"] for item in last["matches"])
print(json.dumps({
    "mode": args.mode,
    "threads": args.threads,
    "binary": exe,
    "root": os.path.abspath(args.path),
    "runs": args.runs,
    "seconds": samples,
    "median_seconds": median_wall,
    "directories_scanned": last["directories_scanned"],
    "errors": last["errors"],
    "matches": len(last["matches"]),
    "files_counted": files_counted,
    "apparent_bytes": apparent_bytes,
    "median_directories_per_second": last["directories_scanned"] / median_wall,
    "median_files_per_second": files_counted / median_wall,
    "resource_samples": resource_samples,
    "median_user_seconds": median_user,
    "median_system_seconds": median_system,
    "median_peak_rss_kib": median_rss,
    "median_cpu_percent": statistics.median(item["cpu_percent"] for item in resource_samples),
}, indent=2))
