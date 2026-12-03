#!/usr/bin/env python3
"""Fail if the frozen rebuild visual contract or scorer bytes diverge.

Checks both SHA sidecars:
  * rebuild/visual_contract.sha256  -> file-byte SHA-256 of contract, scorer, spec
  * rebuild/visual_contract.json.sha256 -> helper's canonical contract digest

Read-only; writes nothing; exits 0 on PASS and 1 on FAIL.
"""

import sys

sys.dont_write_bytecode = True

import hashlib
import json
from pathlib import Path

REBUILD = Path(__file__).resolve().parents[1]
REPO = REBUILD.parents[4]
SIDECAR = REBUILD / "visual_contract.sha256"
CONTRACT = REBUILD / "visual_contract.json"
HELPER_SIDECAR = REBUILD / "visual_contract.json.sha256"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def main() -> int:
    problems: list[str] = []
    if not SIDECAR.is_file():
        print("FAIL: missing " + str(SIDECAR))
        return 1
    entries: dict[str, str] = {}
    for line in SIDECAR.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) != 2:
            problems.append("malformed sidecar line: " + line)
            continue
        entries[parts[1]] = parts[0].lower()

    required = [
        "shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.json",
        "shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/metrics/measure.py",
        "shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/contract/visual_contract_spec.json",
    ]
    for rel in required:
        expected = entries.get(rel)
        path = REPO / rel
        if not expected:
            problems.append("sidecar has no SHA for " + rel)
        elif not path.is_file():
            problems.append("frozen file missing: " + rel)
        else:
            actual = sha_file(path)
            if actual != expected:
                problems.append("%s diverged: sidecar=%s actual=%s" % (rel, expected, actual))

    if CONTRACT.is_file():
        try:
            contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
        except ValueError as exc:
            problems.append("contract is not valid JSON: " + str(exc))
            contract = None
        if isinstance(contract, dict):
            note = contract.get("note")
            try:
                spec = json.loads(note) if isinstance(note, str) else None
            except ValueError:
                spec = None
            if not isinstance(spec, dict):
                problems.append("contract note has no parseable embedded spec")
            else:
                if spec.get("is_old_gate") is not False:
                    problems.append("contract does not explicitly reject the old gate")
                per_shot = spec.get("targets", {}).get("per_shot")
                if not isinstance(per_shot, list) or len(per_shot) != 14:
                    problems.append("contract spec does not contain 14 per-shot target rows")
                samples = spec.get("sampling", {}).get("sample_frames")
                if not isinstance(samples, list) or len(samples) != 42:
                    problems.append("contract spec does not contain 42 sample frames")
                pinned = spec.get("metrics", {}).get("sha256")
                measured = entries.get(required[1])
                if pinned != measured:
                    problems.append("contract-pinned measure SHA differs from sidecar")
            if HELPER_SIDECAR.is_file():
                token = HELPER_SIDECAR.read_text(encoding="utf-8").split()[0].strip().lower()
                canonical = json.dumps(
                    contract, sort_keys=True, separators=(",", ":"), ensure_ascii=True
                ).encode("utf-8")
                if sha_bytes(canonical) != token:
                    problems.append("helper canonical contract digest diverged")
            else:
                problems.append("missing helper sidecar " + str(HELPER_SIDECAR))

    if problems:
        for problem in problems:
            print("FAIL: " + problem)
        return 1
    print("PASS: frozen contract, scorer, spec and both SHA sidecars match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
