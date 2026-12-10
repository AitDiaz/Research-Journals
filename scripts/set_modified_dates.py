#!/usr/bin/env python3
"""Set each Quarto source file's mtime to its last Git commit timestamp.

Quarto's date-modified: last-modified uses the input file timestamp. GitHub
Actions checkout otherwise gives files checkout-time mtimes, so restore the
actual per-file commit time before rendering.
"""
from pathlib import Path
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]

for path in ROOT.rglob("*.qmd"):
    if any(part in {".git", "_site", "_freeze"} for part in path.parts):
        continue

    relative = path.relative_to(ROOT).as_posix()
    result = subprocess.run(
        ["git", "log", "-1", "--format=%ct", "--", relative],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    value = result.stdout.strip()
    if not value:
        continue

    timestamp = int(value)
    os.utime(path, (timestamp, timestamp))
    print(f"{relative}: {timestamp}")
