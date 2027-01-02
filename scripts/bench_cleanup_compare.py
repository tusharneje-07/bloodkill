#!/usr/bin/env python3
"""Compare node_modules discovery plus size/enrichment across cleanup CLIs."""

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import time
from pathlib import Path


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("root", type=Path, help="visible directory tree containing node_modules")
parser.add_argument("--bin", default="./bloodkill", help="BloodKill executable")
parser.add_argument("--npkill", help="npkill executable; omit to use PATH")
parser.add_argument("--bunkill", help="BunKill executable; omit to use PATH")
parser.add_argument("--cleandev", help="cleandev executable; omit to use PATH")
parser.add_argument("--depsclean", help="depsclean executable; omit to use PATH")
parser.add_argument("-n", "--runs", type=int, default=7)
args = parser.parse_args()
if args.runs < 1:
    parser.error("--runs must be positive")

root = args.root.resolve()
if not root.is_dir():
    parser.error(f"not a directory: {root}")
binary = str(Path(args.bin).resolve())
if not Path(binary).is_file():
    parser.error(f"BloodKill executable not found: {binary}")


def resolve_tool(option: str | None, name: str) -> str | None:
    candidate = option or name
    resolved = shutil.which(candidate)
    if resolved is None and Path(candidate).is_file():
        resolved = str(Path(candidate).resolve())
    if option and resolved is None:
        parser.error(f"{name} executable not found: {option}")
    return resolved


npkill = resolve_tool(args.npkill, "npkill")
bunkill = resolve_tool(args.bunkill, "bunkill")
cleandev = resolve_tool(args.cleandev, "cleandev")
depsclean = resolve_tool(args.depsclean, "depsclean")


def canonical(path: str) -> str:
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = root / candidate
    return str(candidate.resolve())


def apparent_file_bytes() -> int:
    total = 0
    for parent, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = [name for name in dirs if not (Path(parent) / name).is_symlink()]
        for name in files:
            path = Path(parent) / name
            if path.is_symlink():
                continue
            total += path.stat(follow_symlinks=False).st_size
    return total


def parse_bloodkill(stdout: str) -> tuple[set[str], int]:
    result = json.loads(stdout)
    matches = result["matches"]
    return ({canonical(item["path"]) for item in matches},
            sum(int(item["size"]) for item in matches))


def parse_npkill(stdout: str) -> tuple[set[str], int]:
    result = json.loads(stdout)
    matches = result.get("results", [])
    return ({canonical(item["path"]) for item in matches},
            sum(int(item.get("size") or 0) for item in matches))


def parse_bunkill(stdout: str) -> tuple[set[str], None]:
    clean = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", stdout)
    count = re.search(r"Found\s+(\d+)\s+node_modules\s+directories", clean)
    if not count:
        raise ValueError(f"BunKill output did not contain a result count: {clean[:240]!r}")
    paths = {
        canonical(match.group(1).strip())
        for line in clean.splitlines()
        if (match := re.match(r"\s*\d+\.\s+(.+?)\s+\([^()]*\)\s*$", line))
    }
    if len(paths) != int(count.group(1)):
        raise ValueError(f"BunKill listed {len(paths)} paths but reported {count.group(1)}")
    return paths, None


def parse_cleandev(stdout: str) -> tuple[set[str], int]:
    matches = json.loads(stdout)
    return ({canonical(item["path"]) for item in matches},
            sum(int(item.get("size") or 0) for item in matches))


def parse_depsclean(stdout: str) -> tuple[set[str], int]:
    matches = json.loads(stdout)
    return ({canonical(item["path"]) for item in matches},
            sum(int(item.get("size_bytes") or 0) for item in matches))


tools = {
    "BloodKill": {
        "executable": binary,
        "command": lambda: [binary, "--path", str(root), "--type", "node_modules", "--json"],
        "parse": parse_bloodkill,
        "version_command": [binary, "--version"],
    },
}
if npkill:
    tools["npkill"] = {
        "executable": npkill,
        "command": lambda: [npkill, "--directory", str(root), "--targets", "node_modules",
                            "--json", "--no-age", "--no-ignore-default"],
        "parse": parse_npkill,
        "version_command": [npkill, "--version"],
        "package": "npkill",
    }
if bunkill:
    tools["BunKill"] = {
        "executable": bunkill,
        "command": lambda: [bunkill, "--dir", str(root), "--target", "node_modules", "--dry-run"],
        "parse": parse_bunkill,
        "version_command": [bunkill, "--version"],
        "package": "bunkill",
    }
if cleandev:
    tools["cleandev"] = {
        "executable": cleandev,
        "command": lambda: [cleandev, "scan", "--path", str(root), "--types", "node_modules",
                            "--force", "--json"],
        "parse": parse_cleandev,
        "version_command": [cleandev, "--version"],
        "package": "cleandev",
    }
if depsclean:
    tools["depsclean"] = {
        "executable": depsclean,
        "command": lambda: [depsclean, "scan", "--root", str(root), "--format", "json"],
        "parse": parse_depsclean,
        "version_command": [depsclean, "version"],
    }


def run_tool(name: str) -> tuple[set[str], int | None, float]:
    tool = tools[name]
    started = time.perf_counter()
    result = subprocess.run(tool["command"](), text=True, capture_output=True)
    elapsed = time.perf_counter() - started
    if result.returncode:
        raise RuntimeError(
            f"{name} exited with {result.returncode}: {result.stderr.strip() or result.stdout.strip()}"
        )
    paths, byte_total = tool["parse"](result.stdout)
    return paths, byte_total, elapsed


versions = {}
reported_versions = {}
for name, tool in tools.items():
    version = subprocess.run(tool["version_command"], check=True, text=True, capture_output=True)
    version_text = (version.stdout or version.stderr).strip().splitlines()
    reported_versions[name] = version_text[-1] if name == "BunKill" and version_text else version_text[0]
    version_label = tool.get("version_label")
    package_name = tool.get("package")
    if package_name:
        executable_path = Path(tool["executable"]).resolve()
        for parent in executable_path.parents:
            package_json = parent / "package.json"
            if package_json.is_file():
                metadata = json.loads(package_json.read_text())
                if metadata.get("name") == package_name:
                    version_label = metadata.get("version")
                    break
    versions[name] = version_label or reported_versions[name]

reference_paths = None
warm_bytes = {}
for name in tools:
    paths, byte_total, _ = run_tool(name)
    if reference_paths is None:
        reference_paths = paths
    elif paths != reference_paths:
        raise RuntimeError(
            f"{name} returned a different path set: "
            f"missing={sorted(reference_paths - paths)}, extra={sorted(paths - reference_paths)}"
        )
    warm_bytes[name] = byte_total

samples = {name: [] for name in tools}
reported_bytes = {name: [] for name in tools}
for run_index in range(args.runs):
    names = list(tools)
    shift = run_index % len(names)
    names = names[shift:] + names[:shift]
    for name in names:
        paths, byte_total, elapsed = run_tool(name)
        if paths != reference_paths:
            raise RuntimeError(f"{name} returned an inconsistent path set on run {run_index + 1}")
        if byte_total != warm_bytes[name]:
            raise RuntimeError(f"{name} reported inconsistent bytes on run {run_index + 1}")
        samples[name].append(elapsed)
        if byte_total is not None:
            reported_bytes[name].append(byte_total)

report = {
    "root": str(root),
    "operation": "node_modules discovery plus each tool's reported size or metadata; no deletion",
    "runs": args.runs,
    "cache_policy": "warm cache; one unmeasured correctness/warm-up run per tool",
    "expected_apparent_file_bytes": apparent_file_bytes(),
    "matches": len(reference_paths),
    "equivalent_path_sets": True,
    "tools": [],
}
for name, tool in tools.items():
    result = {
        "name": name,
        "version": versions[name],
        "reported_version": reported_versions[name],
        "executable": tool["executable"],
        "seconds": samples[name],
        "median_seconds": statistics.median(samples[name]),
    }
    if reported_bytes[name]:
        result["reported_bytes"] = reported_bytes[name]
        result["matches_reference_bytes"] = all(
            total == report["expected_apparent_file_bytes"] for total in reported_bytes[name]
        )
    report["tools"].append(result)
print(json.dumps(report, indent=2))
