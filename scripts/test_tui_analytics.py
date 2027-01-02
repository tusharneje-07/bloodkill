#!/usr/bin/env python3
"""Verify the TUI layout, selection marker, and custom type analytics."""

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
args = parser.parse_args()
binary = str(Path(args.bin).resolve())

with tempfile.TemporaryDirectory(prefix="bloodkill-tui-analytics-") as temp:
    root = Path(temp)
    for name, payload in (
        ("node_modules", b"n" * 20),
        ("target", b"t" * 80),
        ("dist", b"d" * 40),
        ("venv", b"v" * 30),
    ):
        directory = root / "project-0000" / name / "pkg"
        directory.mkdir(parents=True)
        (directory / "payload").write_bytes(payload)

    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 140, 0, 0))
    env = os.environ.copy()
    env.update(TERM="xterm-256color", COLORTERM="truecolor")
    env.pop("NO_COLOR", None)
    process = subprocess.Popen(
        [binary, "--path", str(root), "--include", "target,dist"],
        stdin=slave,
        stdout=slave,
        stderr=slave,
        env=env,
        close_fds=True,
    )
    os.close(slave)
    data = bytearray()
    deadline = time.monotonic() + 10
    try:
        while b"COMPLETE" not in data and time.monotonic() < deadline:
            ready, _, _ = select.select([master], [], [], 0.05)
            if ready:
                try:
                    data.extend(os.read(master, 65536))
                except OSError:
                    break
        assert b"COMPLETE" in data, "TUI scan did not complete"
        assert b"BLOODKILL" in data, "BloodKill wordmark was not rendered"
        assert b"|____/|_|\\___/ \\___/ \\__,_|_|\\_\\_|_|_|" in data, "ASCII logo was not rendered"
        assert b"DEPENDENCY CLEANUP" in data, "centered logo subtitle was not rendered"
        assert b"total" in data and b"selected" in data, "scan and selection totals were not rendered"
        assert b"RECLAIMABLE" not in data, "removed reclaimable card is still rendered"
        assert b"SELECTED SPACE" not in data, "removed selected-space card is still rendered"
        assert b"LARGEST TYPES" in data, "analytics card was not rendered"
        assert b"target" in data and b"dist" in data, "custom type labels were not rendered"
        assert b"+1 other types" in data, "chart did not report types beyond its top three"
        os.write(master, b" ")
        dot_marker = "●".encode()
        selection_deadline = time.monotonic() + 2
        while dot_marker not in data and time.monotonic() < selection_deadline:
            ready, _, _ = select.select([master], [], [], 0.05)
            if ready:
                try:
                    data.extend(os.read(master, 65536))
                except OSError:
                    break
        assert dot_marker in data, "selected dependency row did not show its dot marker"
        os.write(master, b"q")
        process.wait(timeout=5)
        while select.select([master], [], [], 0)[0]:
            try:
                data.extend(os.read(master, 65536))
            except OSError:
                break
        assert process.returncode == 0, process.returncode
        assert b"\x1b[?1049l" in data, "alternate screen was not restored"
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
        os.close(master)

print("ok: layout, selected-folder marker, and custom dependency types render in the TUI")
