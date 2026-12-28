#!/usr/bin/env python3
"""Measure BloodKill TUI time to first visible match and scan completion."""
import argparse
import fcntl
import json
import os
import pty
import re
import select
import signal
import statistics
import struct
import subprocess
import termios
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("path", help="scan root containing node_modules matches")
parser.add_argument("--bin", default="./bloodkill")
parser.add_argument("-n", "--runs", type=int, default=5)
parser.add_argument("--timeout", type=float, default=60.0)
parser.add_argument("--cols", type=int, default=140)
parser.add_argument("--rows", type=int, default=40)
parser.add_argument("--resize-after-first", action="store_true",
                    help="resize the PTY after its first visible match")
parser.add_argument("--resize-cols", type=int, default=100)
parser.add_argument("--resize-rows", type=int, default=24)
parser.add_argument("--quit-after-first", action="store_true",
                    help="send q after the first visible match to verify cancellation")
args = parser.parse_args()
if args.runs < 1:
    parser.error("--runs must be positive")
if args.timeout <= 0:
    parser.error("--timeout must be positive")
if args.cols < 40 or args.rows < 12:
    parser.error("terminal must be at least 40 columns by 12 rows")
if args.resize_cols < 40 or args.resize_rows < 12:
    parser.error("resized terminal must be at least 40 columns by 12 rows")

exe = os.path.abspath(args.bin)
root = os.path.abspath(args.path)
first_samples = []
complete_samples = []
for _ in range(args.runs):
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", args.rows, args.cols, 0, 0))
    env = os.environ.copy()
    env.update(TERM="xterm-256color", COLORTERM="truecolor")
    env.pop("NO_COLOR", None)
    started = time.perf_counter()
    process = subprocess.Popen(
        [exe, "--path", root], stdin=slave, stdout=slave, stderr=slave,
        env=env, close_fds=True,
    )
    os.close(slave)
    data = bytearray()
    first_result = None
    completed = None
    resized = False
    deadline = started + args.timeout
    try:
        while (first_result is None or (not args.quit_after_first and completed is None)) and time.perf_counter() < deadline:
            ready, _, _ = select.select([master], [], [], 0.05)
            if ready:
                try:
                    data.extend(os.read(master, 65536))
                except OSError:
                    break
            now = time.perf_counter()
            if first_result is None and re.search(rb"/project-[0-9]+/node_modules", data):
                first_result = now - started
                if args.resize_after_first:
                    fcntl.ioctl(master, termios.TIOCSWINSZ,
                                struct.pack("HHHH", args.resize_rows, args.resize_cols, 0, 0))
                    os.kill(process.pid, signal.SIGWINCH)
                    resized = True
                if args.quit_after_first:
                    if b"COMPLETE" in data:
                        raise RuntimeError("fixture completed before cancellation could be tested")
                    break
            if b"COMPLETE" in data:
                completed = now - started
        if first_result is None:
            raise TimeoutError(f"no visible result within {args.timeout:g}s")
        if not args.quit_after_first and completed is None:
            raise TimeoutError(f"TUI scan did not complete within {args.timeout:g}s")
        os.write(master, b"q")
        process.wait(timeout=5)
        while select.select([master], [], [], 0)[0]:
            try:
                data.extend(os.read(master, 65536))
            except OSError:
                break
        if process.returncode != 0:
            raise RuntimeError(f"TUI exited with status {process.returncode}")
        if b"\x1b[?1049l" not in data:
            raise RuntimeError("TUI did not restore the alternate screen")
        if first_result is None:
            raise RuntimeError("no visible project node_modules row was observed")
        if not re.search(rb"\d+\.\ds", data):
            raise RuntimeError("TUI did not render elapsed scan time")
        first_samples.append(first_result)
        if completed is not None:
            complete_samples.append(completed)
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
        os.close(master)

print(json.dumps({
    "binary": exe,
    "root": root,
    "runs": args.runs,
    "quit_after_first": args.quit_after_first,
    "terminal": {"columns": args.cols, "rows": args.rows},
    "resized": resized,
    "resized_terminal": (
        {"columns": args.resize_cols, "rows": args.resize_rows} if resized else None
    ),
    "first_visible_result_seconds": first_samples,
    "first_visible_result_median_seconds": statistics.median(first_samples),
    "scan_complete_seconds": complete_samples,
    "scan_complete_median_seconds": (
        statistics.median(complete_samples) if complete_samples else None
    ),
}, indent=2))
