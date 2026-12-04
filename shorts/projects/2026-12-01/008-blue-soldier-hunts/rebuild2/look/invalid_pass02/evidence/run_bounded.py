#!/usr/bin/env python3
"""Run one bounded command, save exact stdout/stderr/exit evidence.

Usage: python3 run_bounded.py NAME -- COMMAND [ARGS...]
Every invocation uses a hard 300 s subprocess timeout (< the frozen 330 s cap).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    if len(sys.argv) < 3 or sys.argv[2] != "--":
        raise SystemExit("usage: run_bounded.py NAME -- COMMAND [ARGS...]")
    name, cmd = sys.argv[1], sys.argv[3:]
    if any(ch in name for ch in "/\\.."):
        raise SystemExit("NAME must be a simple filename stem")
    started = time.monotonic()
    try:
        proc = subprocess.run(cmd, cwd=Path.cwd(), capture_output=True, text=True,
                              timeout=300)
        exit_code, timed_out = proc.returncode, False
        stdout, stderr = proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as exc:
        exit_code, timed_out = 124, True
        stdout = (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = (exc.stderr or b"").decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "") + "\nTIMEOUT 300s"
    elapsed = round(time.monotonic() - started, 3)
    out = HERE / f"{name}.json"
    payload = {"name": name, "command": cmd, "cwd": str(Path.cwd()),
               "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "elapsed_seconds": elapsed, "timeout_seconds": 300,
               "timed_out": timed_out, "exit_code": exit_code,
               "stdout": stdout, "stderr": stderr[-12000:]}
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(f"COMMAND_EVIDENCE {out} exit={exit_code} elapsed={elapsed}s "
          f"sha256={hashlib.sha256(out.read_bytes()).hexdigest()}")
    sys.stdout.write(stdout)
    sys.stderr.write(stderr)
    return 0 if not timed_out else 124


if __name__ == "__main__":
    raise SystemExit(main())
