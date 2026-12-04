#!/usr/bin/env python3
"""Capture the exact frozen evaluator invocation, stdout and exit code as evidence."""
from __future__ import annotations

import hashlib
import json
import subprocess
import time
from pathlib import Path

LOOK = Path(__file__).resolve().parent
REPO = Path.cwd()
EVIDENCE = LOOK / "evidence/contract_evaluate_corrected.json"
CMD = [
    "python3", "shorts/scripts/visual_contract.py", "evaluate",
    "--contract", "shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/visual_contract.json",
    "--metrics", str(LOOK / "evidence/evaluate_metrics_corrected.json"),
]
start = time.monotonic()
try:
    proc = subprocess.run(CMD, cwd=REPO, stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, timeout=120)
    code, out, err, timed_out = proc.returncode, proc.stdout, proc.stderr, False
except subprocess.TimeoutExpired as exc:
    code, out, err, timed_out = 124, (exc.stdout or ""), (exc.stderr or ""), True
elapsed = round(time.monotonic() - start, 3)
payload = {"name": "contract_evaluate_corrected", "command": CMD, "cwd": str(REPO),
           "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "elapsed_seconds": elapsed, "timeout_seconds": 120,
           "timed_out": timed_out, "exit_code": code, "stdout": out, "stderr": err[-4000:]}
EVIDENCE.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
if out.strip():
    (LOOK / "evidence/contract_evaluate_result_corrected.json").write_text(
        json.dumps(json.loads(out), indent=1, sort_keys=True) + "\n")
print("EVAL_EVIDENCE", EVIDENCE, "exit", code, "elapsed", elapsed,
      "sha256", hashlib.sha256(EVIDENCE.read_bytes()).hexdigest())
if out.strip():
    result = json.loads(out)
    print("RESULT", result["result"], "ok", result["ok"], "failures", len(result.get("failures", [])))
