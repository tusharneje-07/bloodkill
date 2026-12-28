#!/usr/bin/env python3
"""Verify --one-file-system stops at the real /dev to /dev/shm mount boundary."""

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--bin", default="./bloodkill", help="BloodKill executable")
args = parser.parse_args()
binary = str(Path(args.bin).resolve())

dev = Path("/dev")
shm = Path("/dev/shm")
if not shm.is_dir() or dev.stat().st_dev == shm.stat().st_dev:
    print("skip: /dev/shm is not a separate filesystem")
    raise SystemExit(0)

with tempfile.TemporaryDirectory(prefix="bloodkill-boundary-", dir=shm) as tmp:
    dependency = Path(tmp) / "node_modules"
    package = dependency / "pkg"
    package.mkdir(parents=True)
    (package / "payload").write_bytes(b"boundary fixture")

    def scan(*options):
        result = subprocess.run(
            [binary, "--path", "/dev", "--exclude", "/dev/pts", "--json", *options],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, (result.returncode, result.stderr)
        return json.loads(result.stdout)

    baseline = scan()
    assert any(item["path"] == str(dependency) for item in baseline["matches"]), baseline

    bounded = scan("--one-file-system")
    assert all(item["path"] != str(dependency) for item in bounded["matches"]), bounded

print("ok: --one-file-system excludes a real mounted child filesystem")
