#!/usr/bin/env python3
"""Create a deterministic dependency-only tree for disk-usage benchmarks."""

import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("root", type=Path)
parser.add_argument("--projects", type=int, default=64)
parser.add_argument("--packages", type=int, default=8)
parser.add_argument("--files-per-package", type=int, default=16)
parser.add_argument("--file-size", type=int, default=4096)
parser.add_argument("--progress-every", type=int, default=100,
                    help="print progress every N projects; 0 disables progress")
args = parser.parse_args()
if min(args.projects, args.packages, args.files_per_package) < 1 or args.file_size < 0:
    parser.error("project/package/file counts must be positive; file size cannot be negative")
if args.progress_every < 0:
    parser.error("--progress-every cannot be negative")
root = args.root.resolve()
if root.exists():
    parser.error(f"fixture root already exists; choose a new path: {root}")
root.mkdir(parents=True)
payload = bytes((index * 37 + 11) % 251 for index in range(args.file_size))
for project in range(args.projects):
    dependency = root / f"project-{project:04d}" / "node_modules"
    for package in range(args.packages):
        directory = dependency / f"package-{package:03d}" / "dist" / "assets"
        directory.mkdir(parents=True)
        for file_number in range(args.files_per_package):
            (directory / f"asset-{file_number:03d}.bin").write_bytes(payload)
    if args.progress_every and (project + 1) % args.progress_every == 0:
        print(f"created {project + 1}/{args.projects} projects", flush=True)
files = args.projects * args.packages * args.files_per_package
print(f"created {args.projects} node_modules directories, {files} files, {files * args.file_size} apparent bytes at {root}")
