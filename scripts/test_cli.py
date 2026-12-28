#!/usr/bin/env python3
"""Integration checks for BloodKill's command-line validation and JSON mode."""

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


def run(*argv):
    return subprocess.run([binary, *argv], capture_output=True, text=True)


def expect_error(argv, message):
    result = run(*argv)
    assert result.returncode == 2, (argv, result.returncode, result.stdout, result.stderr)
    assert message in result.stderr, (argv, result.stderr)


result = run("--help")
assert result.returncode == 0 and "Usage: bloodkill" in result.stdout
result = run("--version")
assert result.returncode == 0 and result.stdout.strip() == "bloodkill 0.1.0"

expect_error(("--unknown-option",), "unknown option")
expect_error(("--path",), "--path requires a directory")
expect_error(("--type",), "--type requires a comma-separated list")
expect_error(("--include",), "--include requires a comma-separated list")
expect_error(("--exclude",), "--exclude requires a path")
expect_error(("--sort", "random"), "--sort must be size, path, or type")
expect_error(("--threads",), "--threads requires a positive integer")
expect_error(("--threads", "0"), "--threads requires a positive integer")
expect_error(("--threads", "many"), "--threads requires a positive integer")

with tempfile.TemporaryDirectory(prefix="bloodkill-cli-") as tmp:
    root = Path(tmp) / '项目 with spaces\n"quoted"\\folder'
    target = root / "node_modules" / "fixture"
    target.mkdir(parents=True)
    (target / "payload").write_bytes(b"cli integration")
    result = run("--path", str(root), "--type", "node_modules", "--json")
    assert result.returncode == 0, (result.stdout, result.stderr)
    report = json.loads(result.stdout)
    assert report["errors"] == 0, report
    assert len(report["matches"]) == 1, report
    match = report["matches"][0]
    assert match["name"] == "node_modules", match
    assert match["path"] == str(root / "node_modules"), match
    assert match["size"] == len(b"cli integration"), match

if hasattr(os, "geteuid") and os.geteuid() != 0:
    with tempfile.TemporaryDirectory(prefix="bloodkill-permission-") as tmp:
        root = Path(tmp)
        blocked = root / "blocked"
        (blocked / "node_modules" / "hidden").mkdir(parents=True)
        os.chmod(blocked, 0)
        try:
            result = run("--path", str(root), "--json")
        finally:
            os.chmod(blocked, 0o700)
        assert result.returncode == 0, (result.stdout, result.stderr)
        report = json.loads(result.stdout)
        assert report["errors"] > 0, report
        assert report["matches"] == [], report

print("ok: CLI validation, help/version, and JSON escaping for Unicode/control paths")
