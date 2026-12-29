#!/usr/bin/env python3
"""Exercise confirmed deletion and its progress screen inside a temporary tree."""

import argparse
import fcntl
import os
import pty
import select
import struct
import subprocess
import tempfile
import termios
import time
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--bin", default="./bloodkill")
parser.add_argument("--timeout", type=float, default=15.0)
parser.add_argument("--dry-run", action="store_true")
args = parser.parse_args()

binary = str(Path(args.bin).resolve())
with tempfile.TemporaryDirectory(prefix="bloodkill-tui-delete-") as tmp:
    root = Path(tmp) / "project with spaces"
    dependency = root / "node_modules"
    payload = dependency / "pkg" / "payload.bin"
    payload.parent.mkdir(parents=True)
    payload.write_bytes(b"temporary deletion fixture" * 8192)

    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 100, 0, 0))
    env = os.environ.copy()
    env.update(TERM="xterm-256color", COLORTERM="truecolor")
    env.pop("NO_COLOR", None)
    command = [binary, "--path", str(root)]
    if args.dry_run:
        command.append("--dry-run")
    process = subprocess.Popen(
        command,
        stdin=slave,
        stdout=slave,
        stderr=slave,
        env=env,
        close_fds=True,
    )
    os.close(slave)
    data = bytearray()

    def wait_for(marker):
        deadline = time.monotonic() + args.timeout
        while marker not in data and time.monotonic() < deadline:
            ready, _, _ = select.select([master], [], [], 0.05)
            if ready:
                try:
                    data.extend(os.read(master, 65536))
                except OSError:
                    break
            if process.poll() is not None and marker not in data:
                raise RuntimeError(f"BloodKill exited before {marker!r}")
        if marker not in data:
            tail = bytes(data[-1000:]).decode("utf-8", "replace")
            raise TimeoutError(f"did not observe {marker!r}; terminal tail: {tail!r}")

    try:
        wait_for(b"COMPLETE")
        os.write(master, b"d")
        wait_for(b"CONFIRM CLEANUP")
        os.write(master, b"\x1b")
        time.sleep(0.2)
        if process.poll() is not None:
            raise RuntimeError("Esc on confirmation exited the application")
        data.clear()
        os.write(master, b"d")
        wait_for(b"CONFIRM CLEANUP")
        os.write(master, b"y")
        wait_for(b"CLEANUP COMPLETE")
        wait_for(b"CLEANUP REPORT")
        data.clear()
        os.write(master, b"\x1b")
        wait_for(b"SCAN COMPLETE")
        if process.poll() is not None:
            raise RuntimeError("Esc on report exited instead of returning to the main screen")
        wait_for(b"PROJECTS")
        os.write(master, b"q")
        process.wait(timeout=5)
        while select.select([master], [], [], 0)[0]:
            try:
                data.extend(os.read(master, 65536))
            except OSError:
                break
        if process.returncode != 0:
            raise RuntimeError(f"BloodKill exited with status {process.returncode}")
        if args.dry_run:
            if not dependency.exists():
                raise RuntimeError("dry-run removed the dependency directory")
            if b"dry-run: 1 directories" not in data:
                raise RuntimeError("final dry-run report was not printed")
        else:
            if dependency.exists():
                raise RuntimeError("confirmed dependency directory still exists")
            if b"cleanup: deleted 1 directories" not in data:
                raise RuntimeError("final cleanup report was not printed")
        if data.count(b"\x1b[?1049l") < 2:
            raise RuntimeError("one of the TUI screens did not restore the terminal")
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
        os.close(master)

print("ok: confirmed deletion workflow, progress screen, dry-run safety, and terminal restoration")
