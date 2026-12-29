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


def run(*argv, env=None):
    return subprocess.run([binary, *argv], capture_output=True, text=True, env=env)


def expect_error(argv, message):
    result = run(*argv)
    assert result.returncode == 2, (argv, result.returncode, result.stdout, result.stderr)
    assert message in result.stderr, (argv, result.stderr)


result = run("--help")
assert result.returncode == 0 and "Usage: bloodkill" in result.stdout
result = run("--version")
assert result.returncode == 0 and result.stdout.strip() == "bloodkill 0.1.3"

expect_error(("--unknown-option",), "unknown option")
expect_error(("--path",), "--path requires a directory")
expect_error(("--type",), "--type requires a comma-separated list")
expect_error(("--include",), "--include requires a comma-separated list")
expect_error(("--exclude",), "--exclude requires a path")
expect_error(("--sort", "random"), "--sort must be size, path, or type")
expect_error(("--theme",), "--theme requires blood, dracula, nord, or classic")
expect_error(("--theme", "ultraviolet"), "--theme must be blood, dracula, nord, or classic")
expect_error(("--threads",), "--threads requires a positive integer")
expect_error(("--threads", "0"), "--threads requires a positive integer")
expect_error(("--threads", "many"), "--threads requires a positive integer")

with tempfile.TemporaryDirectory(prefix="bloodkill-cache-") as tmp:
    home = Path(tmp)
    cache = home / ".cache" / "bloodkill"
    cache.mkdir(parents=True)
    (cache / "scan.json").write_text("temporary scan cache")
    adjacent_cache = home / ".cache" / "bloodkill-extra"
    adjacent_cache.mkdir()
    (adjacent_cache / "keep").write_text("not BloodKill cache")
    other_cache = home / ".cache" / "other-tool"
    other_cache.mkdir()
    (other_cache / "keep").write_text("not BloodKill cache")
    env = os.environ.copy()
    env["HOME"] = str(home)
    result = run("--clear-cache", env=env)
    assert result.returncode == 0, (result.stdout, result.stderr)
    assert "BloodKill cache cleared" in result.stdout, result.stdout
    assert not cache.exists(), cache
    assert (adjacent_cache / "keep").read_text() == "not BloodKill cache"
    assert (other_cache / "keep").read_text() == "not BloodKill cache"

with tempfile.TemporaryDirectory(prefix="bloodkill-cache-link-") as tmp:
    home = Path(tmp)
    external = home / "outside-cache"
    external.mkdir()
    marker = external / "keep"
    marker.write_text("outside the cache path")
    cache = home / ".cache" / "bloodkill"
    cache.parent.mkdir(parents=True)
    cache.symlink_to(external, target_is_directory=True)
    env = os.environ.copy()
    env["HOME"] = str(home)
    result = run("--clear-cache", env=env)
    assert result.returncode == 0, (result.stdout, result.stderr)
    assert not cache.is_symlink(), cache
    assert marker.read_text() == "outside the cache path"

with tempfile.TemporaryDirectory(prefix="bloodkill-cli-") as tmp:
    root = Path(tmp) / '项目 with spaces\n"quoted"\\folder'
    target = root / "node_modules" / "fixture"
    target.mkdir(parents=True)
    (target / "payload").write_bytes(b"cli integration")
    result = run("--path", str(root), "--type", "node_modules", "--theme", "classic", "--json")
    assert result.returncode == 0, (result.stdout, result.stderr)
    report = json.loads(result.stdout)
    assert report["errors"] == 0, report
    assert len(report["matches"]) == 1, report
    match = report["matches"][0]
    assert match["name"] == "node_modules", match
    assert match["path"] == str(root / "node_modules"), match
    assert match["size"] == len(b"cli integration"), match
    assert match["size_status"] == "complete", match
    assert match["deletion_status"] == "not-attempted", match

    result = run("--path", str(root), "--discovery-only", "--json")
    assert result.returncode == 0, (result.stdout, result.stderr)
    discovery = json.loads(result.stdout)
    assert discovery["matches"][0]["size_status"] == "skipped", discovery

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

print("ok: CLI validation, cache clearing, and JSON escaping for Unicode/control paths")
