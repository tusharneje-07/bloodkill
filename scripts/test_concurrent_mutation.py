#!/usr/bin/env python3
"""Verify that a changing tree does not abort discovery or size calculation."""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--bin", default="./bloodkill", help="BloodKill executable")
parser.add_argument("--projects", type=int, default=8000)
args = parser.parse_args()
if args.projects < 8:
    parser.error("--projects must be at least 8")

binary = str(Path(args.bin).resolve())
with tempfile.TemporaryDirectory(prefix="bloodkill-mutation-") as tmp:
    root = Path(tmp)
    for index in range(args.projects):
        package = root / f"project-{index:05d}" / "node_modules" / "pkg"
        package.mkdir(parents=True)
        (package / "payload").write_bytes(b"x" * 128)

    overlap = []
    changed = []

    def mutate_tree():
        # Let BloodKill start and capture the root entries before removing and
        # renaming several roots that its workers may still be traversing.
        time.sleep(0.001)
        overlap.append(process.poll() is None)
        for index in range(0, args.projects, 2):
            source = root / f"project-{index:05d}"
            target = root / f"moved-{index:05d}"
            try:
                os.rename(source, target)
                changed.append(index)
                shutil.rmtree(target, ignore_errors=True)
            except FileNotFoundError:
                pass

    process = subprocess.Popen(
        [binary, "--path", str(root), "--json"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    mutator = threading.Thread(target=mutate_tree)
    mutator.start()
    stdout, stderr = process.communicate(timeout=30)
    mutator.join(timeout=5)

    assert not mutator.is_alive(), "filesystem mutator did not finish"
    assert overlap == [True], "scan finished before concurrent mutation began"
    assert len(changed) == (args.projects + 1) // 2, changed
    assert process.returncode == 0, (process.returncode, stdout[-2000:], stderr[-2000:])
    report = json.loads(stdout)
    assert isinstance(report["matches"], list), report
    assert report["directories_scanned"] > 0, report
    assert all(item["name"] == "node_modules" for item in report["matches"]), report
    assert all(item["size_status"] in {"complete", "partial"} for item in report["matches"]), report
    assert all(item["deletion_status"] == "not-attempted" for item in report["matches"]), report

print("ok: concurrent filesystem mutations preserve valid scan output")
