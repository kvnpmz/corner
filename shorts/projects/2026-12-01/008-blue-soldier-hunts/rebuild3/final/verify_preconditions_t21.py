#!/usr/bin/env python3
"""t21 pre-first-still verification: contract check, g3 budget freeze, gate.

Read-only with respect to frozen inputs; records exact stdout/stderr, exit codes,
elapsed times and digests.  The gate is re-evaluated from its own frozen inputs.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
ROOT = PROJECT.parents[3]
REL = PROJECT.relative_to(ROOT)
CONTRACT = REL / "rebuild2/visual_contract.json"
BUDGET = REL / "rebuild3/visual_budget.json"
BUDGET_SHA = REL / "rebuild3/visual_budget.json.sha256"
GATE = REL / "rebuild3/gates/pre_render_gate.py"
GATE_JSON = REL / "rebuild3/gates/pre_render_gate.json"
OUT = HERE / "evidence/pre_still_verification_t21.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(path: Path) -> str:
    data = json.loads(path.read_text())
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def run(cmd: list[str], name: str) -> dict:
    t0 = time.monotonic()
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=300)
    elapsed = time.monotonic() - t0
    return {
        "name": name,
        "command": cmd,
        "cwd": str(ROOT),
        "exit_code": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "elapsed_seconds": round(elapsed, 3),
    }


def main() -> int:
    gate_before = sha(ROOT / GATE_JSON)
    checks = [
        run(["python3", str(ROOT / "shorts/scripts/visual_contract.py"), "check",
             "--contract", str(ROOT / CONTRACT)], "contract_check"),
        run(["sha256sum", "-c", str(ROOT / BUDGET_SHA)], "budget_sha256_check"),
        run(["python3", str(ROOT / GATE)], "pre_render_gate"),
    ]
    gate_after = sha(ROOT / GATE_JSON)
    contract_stdout = json.loads(checks[0]["stdout"])
    gate_lines = [line for line in checks[2]["stdout"].splitlines()
                  if line.startswith("PRE_RENDER_GATE ")]
    if not gate_lines:
        raise RuntimeError("gate stdout missing: " + json.dumps(checks[2]))
    gate_stdout = json.loads(gate_lines[-1].split(" ", 1)[1])
    doc = {
        "schema": "g3_t21_pre_still_verification_v1",
        "task": "t21 ONE final 14-still pass: gates verified before first still",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "root": str(ROOT),
        "checks": checks,
        "contract": {
            "path": str(CONTRACT),
            "raw_sha256": sha(ROOT / CONTRACT),
            "canonical_sha256": canonical_sha(ROOT / CONTRACT),
            "expected_canonical_sha256": "7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd",
            "status": contract_stdout.get("status"),
            "ok": contract_stdout.get("ok"),
            "changed_paths": contract_stdout.get("changed_paths"),
            "missing_paths": contract_stdout.get("missing_paths"),
        },
        "budget": {
            "path": str(BUDGET),
            "raw_sha256": sha(ROOT / BUDGET),
            "canonical_sha256": canonical_sha(ROOT / BUDGET),
            "expected_raw_sha256": "f509f4753e4fa3a5a12519c037984a6786efc128e8839296dde496a8a7ef6a79",
            "sidecar_sha256": sha(ROOT / BUDGET_SHA),
            "sidecar_text": (ROOT / BUDGET_SHA).read_text().strip(),
        },
        "gate": {
            "script": str(GATE),
            "json": str(GATE_JSON),
            "json_sha256_before": gate_before,
            "json_sha256_after": gate_after,
            "unchanged_by_verification": gate_before == gate_after,
            "exit_code": gate_stdout.get("exit_code"),
            "passed": gate_stdout.get("passed"),
            "failed": gate_stdout.get("failed"),
            "min_predicted_median_luminance": gate_stdout.get("min_predicted_median_luminance"),
        },
        "existing_generated_stills_before_t21": sorted(
            str(p.relative_to(ROOT)) for p in (ROOT / REL / "rebuild3").rglob("*.png")
        ),
    }
    ok = (
        all(c["exit_code"] == 0 for c in checks)
        and all(c["elapsed_seconds"] <= 330 for c in checks)
        and doc["contract"]["canonical_sha256"] == doc["contract"]["expected_canonical_sha256"]
        and doc["contract"]["status"] == "OK" and doc["contract"]["ok"] is True
        and doc["contract"]["changed_paths"] == [] and doc["contract"]["missing_paths"] == []
        and doc["budget"]["raw_sha256"] == doc["budget"]["expected_raw_sha256"]
        and doc["gate"]["exit_code"] == 0 and doc["gate"]["passed"] == 14
        and doc["gate"]["failed"] == [] and doc["gate"]["unchanged_by_verification"]
    )
    doc["all_gates_ok"] = ok
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "exit_codes": [c["exit_code"] for c in checks],
        "contract_canonical_sha256": doc["contract"]["canonical_sha256"],
        "budget_raw_sha256": doc["budget"]["raw_sha256"],
        "gate_passed": doc["gate"]["passed"],
        "all_gates_ok": ok,
        "evidence": str(OUT.relative_to(ROOT)),
    }, indent=2))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
