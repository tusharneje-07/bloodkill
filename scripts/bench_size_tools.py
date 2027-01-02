#!/usr/bin/env python3
"""Compare apparent-size traversal on one dependency-only fixture tree.

The supplied root must contain only dependency-directory candidates and their
contents. All tools traverse that same tree; results are checked against the
sum of regular-file lengths before timing is reported.
"""

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import tempfile
import time
from pathlib import Path


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("root", type=Path)
parser.add_argument("-n", "--runs", type=int, default=5)
parser.add_argument("--bin", default="./bloodkill")
parser.add_argument("--time-bin", default="/usr/bin/time")
args = parser.parse_args()
if args.runs < 1:
    parser.error("--runs must be positive")
root = args.root.resolve()
if not root.is_dir():
    parser.error(f"not a directory: {root}")
time_bin = shutil.which(args.time_bin)
if time_bin is None:
    parser.error(f"GNU time executable not found: {args.time_bin}")


def apparent_bytes() -> int:
    total = 0
    for parent, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = [name for name in dirs if not (Path(parent) / name).is_symlink()]
        for name in files:
            path = Path(parent) / name
            if path.is_symlink():
                continue
            try:
                total += path.stat(follow_symlinks=False).st_size
            except FileNotFoundError:
                raise RuntimeError(f"fixture changed while validating: {path}")
    return total


def size_text(value: str) -> int:
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)(B|KB|MB|GB|TB|KiB|MiB|GiB|TiB)?", value.strip())
    if not match:
        raise ValueError(f"unrecognized dust size: {value!r}")
    number = float(match.group(1))
    unit = match.group(2) or "B"
    scale = {"B": 1, "KB": 1000, "MB": 1000**2, "GB": 1000**3, "TB": 1000**4,
             "KiB": 1024, "MiB": 1024**2, "GiB": 1024**3, "TiB": 1024**4}[unit]
    return round(number * scale)


def ncdu_total(stdout: str) -> int:
    clean = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", stdout)
    start = clean.find("[1,2,")
    if start < 0:
        raise ValueError(f"ncdu export did not contain JSON: {clean[:160]!r}")
    data = json.loads(clean[start:])
    tree = data[3]

    def file_total(node):
        if isinstance(node, dict):
            return int(node.get("asize", node.get("size", 0)))
        entry, *children = node
        if children:
            return sum(file_total(child) for child in children)
        return int(entry.get("asize", entry.get("size", 0)))

    return file_total(tree)


def resolve(name: str) -> str | None:
    local_tools = Path(__file__).resolve().parents[1] / ".tmp" / "bench-tools" / "bin"
    return shutil.which(name, path=f"{local_tools}{os.pathsep}{os.environ.get('PATH', '')}")


tools = []
blood = str(Path(args.bin).resolve())
tools.append(("BloodKill", blood, lambda: [blood, "--path", str(root), "--json"],
              lambda out: sum(row["size"] for row in json.loads(out)["matches"])))
dust = resolve("dust")
if dust:
    tools.append(("dust", dust, lambda: [dust, "-j", "-s", "-P", "-o", "b", str(root)],
                  lambda out: size_text(json.loads(out)["size"])))
gdu = resolve("gdu")
if gdu:
    tools.append(("gdu", gdu, lambda: [gdu, "-n", "-p", "-s", "-a", "--no-prefix", str(root)],
                  lambda out: int(re.search(r"(?m)^\s*([0-9]+)(?:\s|$)", out).group(1))))
dua = resolve("dua")
if dua:
    def dua_total(out: str) -> int:
        rows = re.findall(r"(?m)^\s*([0-9]+)\s+[bB]\s+", out)
        if not rows:
            raise ValueError(f"dua aggregate output had no byte rows: {out[:160]!r}")
        return sum(map(int, rows))
    tools.append(("dua-cli", dua, lambda: [dua, "aggregate", "--apparent-size", "--format", "bytes", "--no-sort", "--no-total", str(root)], dua_total))
ncdu = resolve("ncdu")
if ncdu:
    tools.append(("ncdu", ncdu, lambda: [ncdu, "--apparent-size", "-rr", "-0", "-o", "-", str(root)], ncdu_total))
du = resolve("du")
if du:
    def du_total(out: str) -> int:
        match = re.search(r"(?m)^\s*([0-9]+)(?:\s|$)", out)
        if not match:
            raise ValueError(f"du output had no byte total: {out[:160]!r}")
        return int(match.group(1))

    tools.append(("GNU du", du, lambda: [du, "--apparent-size", "--summarize", "--block-size=1", str(root)], du_total))

expected = apparent_bytes()
measurements = {name: {"timings": [], "resources": [], "totals": []}
                for name, _, _, _ in tools}
versions = {}
warm_totals = {}
for name, executable, command, parse_total in tools:
    version_run = subprocess.run([executable, "--version"], capture_output=True, text=True)
    versions[name] = (version_run.stdout or version_run.stderr).strip().splitlines()[0]
    warmup = subprocess.run(command(), capture_output=True, text=True, check=True)
    warm_totals[name] = parse_total(warmup.stdout)

for run_index in range(args.runs):
    ordered_tools = list(tools)
    shift = run_index % len(ordered_tools)
    ordered_tools = ordered_tools[shift:] + ordered_tools[:shift]
    for name, executable, command, parse_total in ordered_tools:
        with tempfile.NamedTemporaryFile(prefix="bloodkill-size-time-") as metrics:
            started = time.perf_counter()
            measured = subprocess.run([time_bin, "-f", "%U\\t%S\\t%M", "-o", metrics.name, *command()],
                                      capture_output=True, text=True, check=True)
            elapsed = time.perf_counter() - started
            metrics.seek(0)
            user, system, peak = metrics.read().decode().split()
        total = parse_total(measured.stdout)
        if total != warm_totals[name]:
            raise RuntimeError(f"{name} reported inconsistent byte totals between runs")
        measurement = measurements[name]
        measurement["totals"].append(total)
        measurement["timings"].append(elapsed)
        measurement["resources"].append({"user_seconds": float(user), "system_seconds": float(system), "peak_rss_kib": int(peak)})

report = {
    "root": str(root),
    "expected_apparent_file_bytes": expected,
    "runs": args.runs,
    "cache_policy": "warm cache; one unmeasured run per tool before timed samples",
    "tools": [],
}
for name, executable, _, _ in tools:
    measurement = measurements[name]
    timings = measurement["timings"]
    resources = measurement["resources"]
    totals = measurement["totals"]
    report["tools"].append({
        "name": name,
        "version": versions[name],
        "executable": executable,
        "seconds": timings,
        "median_seconds": statistics.median(timings),
        "reported_bytes": totals,
        "matches_reference_bytes": all(total == expected for total in totals),
        "resource_samples": resources,
        "median_peak_rss_kib": statistics.median(item["peak_rss_kib"] for item in resources),
        "median_user_seconds": statistics.median(item["user_seconds"] for item in resources),
        "median_system_seconds": statistics.median(item["system_seconds"] for item in resources),
    })
print(json.dumps(report, indent=2))
