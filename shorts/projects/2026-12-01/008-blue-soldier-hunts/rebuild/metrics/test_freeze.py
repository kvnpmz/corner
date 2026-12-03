#!/usr/bin/env python3
"""Verify the ACTIVE frozen contract and all retained SHA sidecars.

CONTRACT_CURRENT.txt names the active contract/sidecar (v3 at a new path).
Checks:
  * active contract, scorer and embedded spec against visual_contract.v3.sha256
  * helper canonical digest against visual_contract.v3.json.sha256
  * retained v2 sidecar visual_contract.sha256 still matches its files
  * v1/v2 SHAs remain recorded in contract/FREEZE.md (history, immutable)
Read-only; writes nothing; exit 0 PASS, 1 FAIL.
"""

import sys

sys.dont_write_bytecode = True

import hashlib
import json
from pathlib import Path

REBUILD = Path(__file__).resolve().parents[1]
REPO = REBUILD.parents[4]
CURRENT = REBUILD / "CONTRACT_CURRENT.txt"
MEASURE_REL = "shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/metrics/measure.py"
FREEZE_MD = REBUILD / "contract/FREEZE.md"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def read_config() -> dict[str, str]:
    config: dict[str, str] = {}
    for line in CURRENT.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            config[key.strip()] = value.strip()
    return config


def read_sidecar(path: Path, problems: list[str], label: str) -> dict[str, str]:
    entries: dict[str, str] = {}
    if not path.is_file():
        problems.append(f"{label}: missing sidecar {path}")
        return entries
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 2:
            entries[parts[1]] = parts[0].lower()
        elif line.strip():
            problems.append(f"{label}: malformed sidecar line {line!r}")
    for rel, expected in entries.items():
        path_i = Path(rel)
        file_path = path_i if path_i.is_absolute() else REPO / path_i
        if not file_path.is_file():
            problems.append(f"{label}: frozen file missing {rel}")
        elif sha_file(file_path) != expected:
            problems.append(f"{label}: {rel} SHA diverged (sidecar {expected})")
    return entries


def main() -> int:
    problems: list[str] = []
    try:
        config = read_config()
    except OSError as exc:
        print("FAIL: cannot read CONTRACT_CURRENT.txt: " + str(exc))
        return 1

    if config.get("status") != "ACTIVE_V3":
        problems.append("CONTRACT_CURRENT.txt status is not ACTIVE_V3")
    if config.get("check_exit_code") != "0":
        problems.append("CONTRACT_CURRENT.txt does not record helper check exit 0")
    for key in ("contract", "sidecar", "helper_sidecar"):
        if not config.get(key):
            problems.append("CONTRACT_CURRENT.txt missing " + key)
    if problems:
        for problem in problems:
            print("FAIL: " + problem)
        return 1

    contract_rel = config["contract"]
    sidecar_rel = config["sidecar"]
    helper_sidecar_rel = config["helper_sidecar"]
    contract = REPO / contract_rel
    active_entries = read_sidecar(REPO / sidecar_rel, problems, "active v3")
    read_sidecar(REPO / "shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.v2.sha256",
                 problems, "retained v2 snapshots")

    if not contract.is_file():
        problems.append("active contract missing: " + contract_rel)
    else:
        try:
            contract_json = json.loads(contract.read_text(encoding="utf-8"))
        except ValueError as exc:
            problems.append("active contract is invalid JSON: " + str(exc))
            contract_json = None
        if isinstance(contract_json, dict):
            try:
                spec = json.loads(contract_json["note"])
            except (ValueError, KeyError, TypeError):
                problems.append("contract note has no parseable spec")
                spec = None
            if isinstance(spec, dict):
                if spec.get("is_old_gate") is not False:
                    problems.append("contract does not explicitly reject the old gate")
                if spec.get("revision") != 3:
                    problems.append("active contract spec is not revision 3")
                per_shot = spec.get("targets", {}).get("per_shot")
                samples = spec.get("sampling", {}).get("sample_frames")
                if not isinstance(per_shot, list) or len(per_shot) != 14:
                    problems.append("active spec lacks 14 per-shot targets")
                if not isinstance(samples, list) or len(samples) != 42:
                    problems.append("active spec lacks 42 sample frames")
                frozen = spec.get("provenance", {}).get("frozen_files") or {}
                required = {
                    contract_rel: frozen.get("contract"),
                    MEASURE_REL: frozen.get("measure"),
                    frozen.get("spec", ""): frozen.get("spec"),
                }
                for rel in required:
                    if not rel or rel not in active_entries:
                        problems.append(f"active sidecar lacks SHA for {rel or 'spec'}")
                pinned = spec.get("metrics", {}).get("sha256")
                if pinned != active_entries.get(MEASURE_REL):
                    problems.append("contract-pinned measure SHA differs from active sidecar")
                if frozen.get("contract") != contract_rel:
                    problems.append("active spec does not point to the active contract path")
            helper_sidecar = REPO / helper_sidecar_rel
            if not helper_sidecar.is_file():
                problems.append("missing helper sidecar " + helper_sidecar_rel)
            else:
                token = helper_sidecar.read_text(encoding="utf-8").split()[0].strip().lower()
                canonical = json.dumps(
                    contract_json, sort_keys=True, separators=(",", ":"), ensure_ascii=True
                ).encode("utf-8")
                if sha_bytes(canonical) != token:
                    problems.append("helper canonical contract digest diverged")

    if not FREEZE_MD.is_file():
        problems.append("FREEZE.md missing")
    else:
        text = FREEZE_MD.read_text(encoding="utf-8")
        for historical in (
            "88f11ec121fea59139bfa2b21af32cfb55aeab60e737ec4597a34f5bb1b59674",
            "6d9e8b3cb41939197c7e1ebc7f16df4e5e0a0350b86a4a281a0c55a7a0e1d2ea",
        ):
            if historical not in text:
                problems.append("FREEZE.md lost historical SHA " + historical)

    if problems:
        for problem in problems:
            print("FAIL: " + problem)
        return 1
    print("PASS: active v3 contract, scorer, spec, both v3 sidecars, retained v2 sidecar and v1/v2 history match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
