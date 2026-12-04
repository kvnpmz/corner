#!/usr/bin/env python3
"""Run one bounded (<330 s) command and record exact command/stdout/exit evidence.

Evidence helper only: it does not render or score anything itself.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]


def main() -> int:
    if len(sys.argv) < 4:
        raise SystemExit("usage: run_bounded.py NAME STDOUT_REL CMD [ARGS...]")
    name, stdout_rel, *cmd = sys.argv[1:]
    stdout_path = ROOT / stdout_rel
    stdout_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    timed_out = False
    try:
        proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, timeout=320)
        output = proc.stdout
        code = proc.returncode
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        output = exc.stdout or b""
        code = 124
    elapsed = time.monotonic() - t0
    stdout_path.write_bytes(output)
    doc = {
        "name": name,
        "command": cmd,
        "cwd": str(ROOT),
        "started_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "exit_code": code,
        "timed_out": timed_out,
        "elapsed_seconds": round(elapsed, 3),
        "within_330s": elapsed <= 330,
        "stdout_path": stdout_rel,
    }
    evidence = stdout_path.parent / f"{name}.json"
    evidence.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    print(json.dumps({**doc, "evidence": str(evidence.relative_to(ROOT))}, sort_keys=True))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
