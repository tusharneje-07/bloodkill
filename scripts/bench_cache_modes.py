#!/usr/bin/env python3
"""Measure BloodKill with cold and warm Linux filesystem caches.

Cold runs clear the kernel page cache, dentries, and inodes. This is system-wide
and should only run on a disposable benchmark host. Use --warm-only on a normal
workstation where that operation is not authorized or available.
"""

import argparse
import json
import os
import platform
import statistics
import subprocess
import sys
from pathlib import Path


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("root", type=Path, help="existing fixture root")
parser.add_argument("--bin", default="./bloodkill", help="BloodKill executable")
parser.add_argument("-n", "--runs", type=int, default=3)
parser.add_argument("--mode", choices=("combined", "discovery"), default="combined")
parser.add_argument("--warm-only", action="store_true", help="skip privileged cache flushes")
parser.add_argument("--output", type=Path, help="also write the report to this file")
args = parser.parse_args()
if args.runs < 1:
    parser.error("--runs must be positive")
if sys.platform != "linux":
    parser.error("cache-mode measurements require Linux")

root = args.root.resolve()
binary = Path(args.bin).resolve()
if not root.is_dir():
    parser.error(f"not a directory: {root}")
if not binary.is_file():
    parser.error(f"not an executable file: {binary}")

bench = Path(__file__).with_name("bench.py")


def drop_caches() -> None:
    """Flush file data and filesystem metadata caches on this host."""
    command = ["sh", "-c", "sync && echo 3 > /proc/sys/vm/drop_caches"]
    if os.geteuid() != 0:
        command = ["sudo", "-n", *command]
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
    except FileNotFoundError as error:
        raise SystemExit(f"cold-cache benchmark needs a privileged cache flush: {error}")
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or error.stdout or str(error)).strip()
        raise SystemExit(f"cold-cache flush failed; use --warm-only if root is unavailable: {detail}")


def run_once() -> dict:
    command = [sys.executable, str(bench), str(root), "-n", "1", "--bin", str(binary), "--mode", args.mode]
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    report = json.loads(result.stdout)
    sample = report["resource_samples"][0]
    row = {
        "wall_seconds": report["seconds"][0],
        "user_seconds": sample["user_seconds"],
        "system_seconds": sample["system_seconds"],
        "peak_rss_kib": sample["peak_rss_kib"],
        "directories_scanned": report["directories_scanned"],
        "errors": report["errors"],
        "matches": report["matches"],
        "files_counted": report["files_counted"],
        "apparent_bytes": report["apparent_bytes"],
    }
    if row["errors"]:
        raise RuntimeError(f"fixture scan reported {row['errors']} filesystem errors")
    return row


def summary(samples: list[dict]) -> dict:
    return {
        "median_wall_seconds": statistics.median(row["wall_seconds"] for row in samples),
        "median_user_seconds": statistics.median(row["user_seconds"] for row in samples),
        "median_system_seconds": statistics.median(row["system_seconds"] for row in samples),
        "median_peak_rss_kib": statistics.median(row["peak_rss_kib"] for row in samples),
    }


def mount_info() -> str | None:
    try:
        result = subprocess.run(
            ["findmnt", "-n", "-o", "SOURCE,FSTYPE", "--target", str(root)],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None


version = subprocess.run([str(binary), "--version"], capture_output=True, text=True, check=True)
if args.warm_only:
    warmup = run_once()
    cold_samples = None
    warm_samples = [run_once() for _ in range(args.runs)]
else:
    cold_samples = []
    for _ in range(args.runs):
        drop_caches()
        cold_samples.append(run_once())
    drop_caches()
    warmup = run_once()
    warm_samples = [run_once() for _ in range(args.runs)]

signatures = {
    tuple(row[key] for key in ("directories_scanned", "errors", "matches", "files_counted", "apparent_bytes"))
    for row in ([warmup] + warm_samples + (cold_samples or []))
}
if len(signatures) != 1:
    raise SystemExit(f"scan totals changed across cache modes: {sorted(signatures)}")

report = {
    "binary": str(binary),
    "version": version.stdout.strip(),
    "root": str(root),
    "mode": args.mode,
    "runs_per_mode": args.runs,
    "host": platform.platform(),
    "cpu_count": os.cpu_count(),
    "filesystem": mount_info(),
    "cache_flush": None if args.warm_only else "sync; write 3 to /proc/sys/vm/drop_caches",
    "cold_cache": None if cold_samples is None else {
        "samples": cold_samples,
        **summary(cold_samples),
    },
    "warm_cache": {
        "warmup": warmup,
        "samples": warm_samples,
        **summary(warm_samples),
    },
}
encoded = json.dumps(report, indent=2)
if args.output is not None:
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(encoded + "\n", encoding="utf-8")
print(encoded)
