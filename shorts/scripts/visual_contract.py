#!/usr/bin/env python3
"""Freeze and verify the NEW visual acceptance contract for the port 7882 bunker rebuild.

Exact usage (Python 3 stdlib only; one compact JSON object on stdout):

  python3 /workspace/shorts/scripts/visual_contract.py init \\
    --out /workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.json \\
    --targets /tmp/targets.json \\
    [--preflight /tmp/rebuild_preflight.json] \\
    [--handoff /workspace/HANDOFF_BUNKER_REBUILD.md] \\
    [--note "frozen before lookdev"] [--force]

  python3 /workspace/shorts/scripts/visual_contract.py check \\
    --contract /path/to/visual_contract.json

  python3 /workspace/shorts/scripts/visual_contract.py evaluate \\
    --contract /path/to/visual_contract.json --metrics /tmp/metrics.json

  python3 /workspace/shorts/scripts/visual_contract.py --help

targets.json must be a flat JSON object with explicit numeric values for all five
required keys: overall_ssim, overall_edge, per_shot_min_ssim, per_shot_min_edge,
two_time. The sidecar SHA is over the canonical compact contract JSON (sorted
keys, no trailing newline). Extra numeric metrics are allowed. Required keys and
any extra key whose name contains "ssim", "edge", or "two_time" must be finite
numbers in [0, 1].
An extra metric outside [0, 1] is accepted only when its explicit bounds are
supplied in the reserved "bounds" object, e.g. {"bounds": {"new_metric": [0, 8]}}.
There are NO default thresholds anywhere in this tool.

metrics.json should be a flat object of measured numbers using the same metric
names. Per-shot values may be supplied as "per_shot_ssim" / "per_shot_edge" maps
of shot id -> number (or shot id -> {"ssim"/"edge": number}); the per-shot minima
are derived from those maps. A top-level "metrics" object is also accepted.

Exit codes: 0 init/check success or evaluate PASS; 2 HOLD / target not met /
blocked; 3 bad args or invalid targets/inputs; 4 checksum mismatch or frozen
file changed/missing; 1 internal error.

Guardrails: freeze the contract before lookdev; never edit old
video-pass/profiles, gates/profiles, thresholds.json, picture_gate.py,
gate_stills.py, stylegate.py, or preset sha sidecars to force a pass; never use
copied or extracted reference frames as render inputs; no threshold edits; this
tool never modifies gates, profiles, thresholds, or measured frames. Writes are
restricted to the explicitly supplied --out path and its <out>.sha256 sidecar;
existing outputs require --force, which is recorded in the contract. check and
evaluate are read-only.
"""

import sys

sys.dont_write_bytecode = True

import argparse
import datetime
import fnmatch
import hashlib
import json
import math
import os
import stat
from pathlib import Path
from typing import Any

VERSION = "1.0"
PORT = 7882
DEFAULT_HANDOFF = Path("/workspace/HANDOFF_BUNKER_REBUILD.md")
REQUIRED_TARGETS = (
    "overall_ssim",
    "overall_edge",
    "per_shot_min_ssim",
    "per_shot_min_edge",
    "two_time",
)
RESERVED_TARGET_KEYS = ("bounds", "metric_bounds")
BOUNDED_HINTS = ("ssim", "edge", "two_time")
PER_SHOT_FIELDS = ("ssim", "edge")
FORBIDDEN_ROOTS = (Path("/proc"), Path("/sys"), Path("/dev"))
MAX_HASH_BYTES = 256 * 1024 * 1024
DIR_MAX_FILES = 256
DIR_MAX_DEPTH = 3
CHUNK = 1024 * 1024
HEX64 = set("0123456789abcdef")

EXIT_OK = 0
EXIT_INTERNAL = 1
EXIT_HOLD = 2
EXIT_BAD_ARGS = 3
EXIT_CHECKSUM = 4


class BadInput(Exception):
    """Bad arguments, unreadable explicit inputs, or invalid targets."""


class ChecksumFailure(Exception):
    """Sidecar mismatch or frozen path changed/missing."""


class InternalFailure(Exception):
    """Unexpected internal failure."""


def compact(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def emit(payload: dict[str, Any]) -> None:
    sys.stdout.write(compact(payload) + "\n")
    sys.stdout.flush()


def is_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(float(value))
    )


def bounded_name(key: str) -> bool:
    lowered = key.lower()
    return any(hint in lowered for hint in BOUNDED_HINTS)


def short_error(exc: BaseException) -> str:
    text = str(exc) or exc.__class__.__name__
    return text[:400] + "..." if len(text) > 400 else text


def cli_path(value: str, flag: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise BadInput(flag + " must be a non-empty path")
    if "\x00" in value:
        raise BadInput(flag + " contains a NUL byte")
    raw = value.strip()
    if raw == "/" or any(part == ".." for part in raw.split("/") if part):
        raise BadInput(flag + " must be a bounded path (not / and no .. segments)")
    try:
        path = Path(raw).resolve(strict=False)
    except (OSError, RuntimeError, ValueError) as exc:
        raise BadInput(flag + " cannot be resolved: " + short_error(exc)) from exc
    if path == Path("/"):
        raise BadInput(flag + " must not be /")
    for root in FORBIDDEN_ROOTS:
        if path == root or root in path.parents:
            raise BadInput(flag + " must not point into " + str(root))
    return path


def require_file(path: Path, flag: str) -> Path:
    if not path.exists():
        raise BadInput(flag + " does not exist: " + str(path))
    if not path.is_file():
        raise BadInput(flag + " is not a regular file: " + str(path))
    return path


def sha256_file(path: Path, cap: int = MAX_HASH_BYTES) -> str | None:
    """Return sha256 for a regular file, or None if unreadable/oversized."""
    try:
        info = path.stat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > cap:
            return None
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            while True:
                block = handle.read(CHUNK)
                if not block:
                    break
                digest.update(block)
        return digest.hexdigest()
    except OSError:
        return None


def load_json(path: Path, flag: str) -> dict[str, Any]:
    require_file(path, flag)
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise BadInput(flag + " unreadable: " + short_error(exc)) from exc
    try:
        value = json.loads(text)
    except (ValueError, TypeError) as exc:
        raise BadInput(flag + " is not valid JSON: " + short_error(exc)) from exc
    if not isinstance(value, dict):
        raise BadInput(flag + " must contain a JSON object")
    return value


def validate_targets(raw: dict[str, Any]) -> tuple[dict[str, float], dict[str, list[float]]]:
    """Require all explicit numeric targets; no defaults are invented."""
    missing = [key for key in REQUIRED_TARGETS if key not in raw]
    if missing:
        raise BadInput("targets missing required keys: " + ", ".join(sorted(missing)))

    bounds_raw: dict[str, Any] = {}
    for key in RESERVED_TARGET_KEYS:
        if key in raw:
            candidate = raw[key]
            if not isinstance(candidate, dict):
                raise BadInput("targets." + key + " must be an object")
            bounds_raw.update(candidate)

    bounds: dict[str, list[float]] = {}
    for key, value in sorted(bounds_raw.items()):
        if key not in raw or key in RESERVED_TARGET_KEYS:
            raise BadInput("bounds entry has no numeric target: " + str(key))
        if not isinstance(value, (list, tuple)) or len(value) != 2:
            raise BadInput("bounds[" + str(key) + "] must be [min, max]")
        low, high = value
        if not is_number(low) or not is_number(high) or float(low) >= float(high):
            raise BadInput("bounds[" + str(key) + "] must be numeric min < max")
        bounds[key] = [float(low), float(high)]

    targets: dict[str, float] = {}
    for key, value in sorted(raw.items()):
        if key in RESERVED_TARGET_KEYS:
            continue
        if not is_number(value):
            raise BadInput("targets." + str(key) + " must be a finite number")
        number = float(value)
        if key in REQUIRED_TARGETS or bounded_name(key):
            if not 0.0 <= number <= 1.0:
                raise BadInput(
                    "targets." + str(key) + " must be in [0, 1] (ssim/edge/two_time)"
                )
        elif number < 0.0 or number > 1.0:
            if key not in bounds:
                raise BadInput(
                    "targets." + str(key)
                    + " is outside [0, 1]; supply explicit bounds for this metric"
                )
        if key in bounds:
            low, high = bounds[key]
            if not low <= number <= high:
                raise BadInput("targets." + str(key) + " is outside its explicit bounds")
        targets[key] = number
    return targets, bounds


def path_record(path: Path, cap: int = MAX_HASH_BYTES) -> dict[str, Any]:
    rec: dict[str, Any] = {
        "path": str(path),
        "exists": False,
        "is_file": False,
        "sha256": None,
        "bytes": 0,
    }
    try:
        info = path.stat()
    except OSError:
        return rec
    rec["exists"] = True
    if not stat.S_ISREG(info.st_mode) or info.st_size > cap:
        return rec
    rec["is_file"] = True
    rec["bytes"] = int(info.st_size)
    rec["sha256"] = sha256_file(path, cap=cap)
    return rec


def capture_frozen_shas(preflight: dict[str, Any] | None) -> tuple[dict[str, Any], dict[str, Any]]:
    """Extract only SHA-bearing tool/file records from a rebuild_preflight JSON."""
    tools: dict[str, Any] = {}
    frozen: dict[str, Any] = {"entries": [], "missing": []}
    if preflight is None:
        return tools, frozen

    raw_tools = (preflight.get("tools") or {}).get("files") or {}
    if isinstance(raw_tools, dict):
        for path, record in sorted(raw_tools.items()):
            if not isinstance(record, dict):
                continue
            tools[str(path)] = {
                "path": str(path),
                "sha256": record.get("sha256") if isinstance(record.get("sha256"), str) else None,
                "bytes": int(record.get("bytes") or 0)
                if is_number(record.get("bytes"))
                else 0,
                "exists": bool(record.get("exists")),
            }

    raw_frozen = preflight.get("frozen_do_not_edit") or {}
    entries = raw_frozen.get("entries") if isinstance(raw_frozen, dict) else None
    if not isinstance(entries, list):
        return tools, frozen
    for item in entries:
        if not isinstance(item, dict) or not isinstance(item.get("path"), str):
            continue
        kind = item.get("kind")
        kind = kind if kind in ("file", "directory") else "file"
        files: list[dict[str, Any]] = []
        raw_files = item.get("files")
        if isinstance(raw_files, list):
            for file_rec in raw_files:
                if not isinstance(file_rec, dict) or not isinstance(file_rec.get("path"), str):
                    continue
                sha = file_rec.get("sha256")
                files.append(
                    {
                        "path": str(file_rec["path"]),
                        "relative_path": str(file_rec.get("relative_path") or ""),
                        "sha256": sha if isinstance(sha, str) else None,
                    }
                )
        sha = item.get("sha256")
        frozen["entries"].append(
            {
                "label": str(item.get("label") or ""),
                "path": str(item["path"]),
                "kind": kind,
                "pattern": str(item.get("pattern") or "*"),
                "sha256": sha if isinstance(sha, str) else None,
                "file_count": int(item.get("file_count") or len(files))
                if is_number(item.get("file_count"))
                else len(files),
                "exists": bool(item.get("exists")),
                "existed_at_freeze": bool(item.get("exists")),
                "files": files,
            }
        )
    raw_missing = raw_frozen.get("missing") if isinstance(raw_frozen, dict) else None
    if isinstance(raw_missing, list):
        frozen["missing"] = [str(value) for value in raw_missing]
    return tools, frozen


def bounded_files(root: Path, pattern: str) -> list[Path]:
    """Mirror rebuild_preflight's bounded directory walk (depth 3, 256 files)."""
    found: list[Path] = []
    base_depth = len(root.parts)
    try:
        walker = os.walk(str(root), topdown=True, followlinks=False)
        for dirpath, dirnames, filenames in walker:
            current = Path(dirpath)
            if len(current.parts) - base_depth >= DIR_MAX_DEPTH:
                dirnames[:] = []
            dirnames[:] = sorted(
                name
                for name in dirnames
                if name != "__pycache__" and not (current / name).is_symlink()
            )
            for name in sorted(filenames):
                if not fnmatch.fnmatchcase(name, pattern):
                    continue
                candidate = current / name
                if candidate.is_symlink() or not candidate.is_file():
                    continue
                found.append(candidate)
                if len(found) >= DIR_MAX_FILES:
                    return found
    except OSError:
        return found
    return found


def aggregate_sha256(entries: list[tuple[str, str]]) -> str:
    digest = hashlib.sha256()
    for rel, sha in sorted(entries, key=lambda item: item[0]):
        digest.update((rel + "\t" + sha + "\n").encode("utf-8"))
    return digest.hexdigest()


def check_frozen_paths(contract: dict[str, Any]) -> dict[str, Any]:
    changed: list[str] = []
    missing: list[str] = []
    not_present_at_freeze: list[str] = []
    checked = 0

    def add_unique(bucket: list[str], value: str) -> None:
        if value not in bucket:
            bucket.append(value)

    def check_file(path_text: str, expected: str | None, cap: int = MAX_HASH_BYTES) -> None:
        nonlocal checked
        try:
            path = cli_path(path_text, "frozen path")
        except BadInput as exc:
            add_unique(missing, path_text + " (" + short_error(exc) + ")")
            return
        if not path.is_file():
            add_unique(missing, path_text)
            return
        checked += 1
        actual = sha256_file(path, cap=cap)
        if not expected:
            add_unique(missing, path_text + " (no frozen sha256 captured)")
        elif actual != expected:
            add_unique(changed, path_text)

    tools = contract.get("frozen_tool_shas") or {}
    if isinstance(tools, dict):
        for path_text, record in sorted(tools.items()):
            expected = record.get("sha256") if isinstance(record, dict) else None
            check_file(path_text, expected if isinstance(expected, str) else None)

    frozen = contract.get("frozen_do_not_edit") or {}
    if isinstance(frozen, dict):
        for raw_missing in frozen.get("missing") or []:
            if isinstance(raw_missing, str):
                add_unique(not_present_at_freeze, raw_missing)
        entries = frozen.get("entries") or []
        if isinstance(entries, list):
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                path_text = str(entry.get("path") or "")
                if not path_text:
                    continue
                kind = entry.get("kind")
                expected = entry.get("sha256")
                expected = expected if isinstance(expected, str) else None
                try:
                    path = cli_path(path_text, "frozen path")
                except BadInput as exc:
                    add_unique(missing, path_text + " (" + short_error(exc) + ")")
                    continue
                if kind == "directory":
                    if not path.is_dir():
                        add_unique(missing, path_text)
                        continue
                    checked += 1
                    files = bounded_files(path, str(entry.get("pattern") or "*"))
                    pairs: list[tuple[str, str]] = []
                    for file_path in files:
                        sha = sha256_file(file_path, cap=64 * 1024 * 1024)
                        if sha:
                            pairs.append((file_path.relative_to(path).as_posix(), sha))
                    actual = aggregate_sha256(pairs)
                    if not expected:
                        if pairs:
                            add_unique(changed, path_text + " (appeared after freeze)")
                        else:
                            add_unique(not_present_at_freeze, path_text)
                    elif actual != expected:
                        add_unique(changed, path_text)
                    frozen_files = entry.get("files") or []
                    if isinstance(frozen_files, list):
                        for file_rec in frozen_files:
                            if not isinstance(file_rec, dict):
                                continue
                            file_path_text = str(file_rec.get("path") or "")
                            if not file_path_text:
                                continue
                            file_sha = file_rec.get("sha256")
                            check_file(
                                file_path_text,
                                file_sha if isinstance(file_sha, str) else None,
                                cap=64 * 1024 * 1024,
                            )
                else:
                    if not expected:
                        if path.exists():
                            add_unique(changed, path_text + " (appeared after freeze)")
                        else:
                            add_unique(not_present_at_freeze, path_text)
                    else:
                        check_file(path_text, expected)

    return {
        "ok": not changed and not missing,
        "changed_paths": sorted(changed),
        "missing_paths": sorted(missing),
        "not_present_at_freeze": sorted(not_present_at_freeze),
        "checked_paths": checked,
    }


def sidecar_path_for(out: Path) -> Path:
    return Path(str(out) + ".sha256")


def contract_digest(contract: dict[str, Any]) -> str:
    return hashlib.sha256(compact(contract).encode("utf-8")).hexdigest()


def read_contract(contract_path: Path) -> tuple[dict[str, Any], str]:
    contract = load_json(contract_path, "--contract")
    sidecar = sidecar_path_for(contract_path)
    if not sidecar.is_file():
        raise ChecksumFailure("sidecar missing: " + str(sidecar))
    try:
        token = sidecar.read_text(encoding="utf-8").split()[0].strip().lower()
    except (OSError, UnicodeError, IndexError) as exc:
        raise ChecksumFailure("sidecar unreadable: " + short_error(exc)) from exc
    if len(token) != 64 or any(char not in HEX64 for char in token):
        raise ChecksumFailure("sidecar does not contain a sha256 hex digest")
    actual = contract_digest(contract)
    if token != actual:
        raise ChecksumFailure(
            "contract SHA mismatch: sidecar=" + token + " computed=" + actual
        )
    if contract.get("version") != VERSION or not isinstance(contract.get("targets"), dict):
        raise BadInput("contract has an unexpected version or missing targets object")
    return contract, actual


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        emit(
            {
                "ok": False,
                "status": "BAD_ARGS",
                "error": message + "; use --help for the expected form",
            }
        )
        raise SystemExit(EXIT_BAD_ARGS)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = JsonArgumentParser(
        prog="visual_contract.py",
        description=(
            "Freeze and verify the visual acceptance contract for the port 7882 "
            "bunker rebuild; prints one JSON object."
        ),
        epilog=(
            "Exit codes: 0 init/check success or evaluate PASS; 2 HOLD/target not "
            "met/blocked; 3 bad args or invalid targets; 4 checksum mismatch or "
            "frozen file changed; 1 internal error."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser(
        "init", help="freeze a new contract (writes only --out and its .sha256 sidecar)"
    )
    init.add_argument("--out", required=True, help="contract JSON path (must not exist without --force)")
    init.add_argument("--targets", required=True, help="flat JSON object of explicit numeric targets")
    init.add_argument("--preflight", help="optional rebuild_preflight.py JSON output")
    init.add_argument(
        "--handoff",
        default=str(DEFAULT_HANDOFF),
        help="handoff markdown source (default: " + str(DEFAULT_HANDOFF) + ")",
    )
    init.add_argument("--note", help="optional provenance note stored in the contract")
    init.add_argument("--force", action="store_true", help="allow overwriting an existing contract and sidecar")
    check = sub.add_parser("check", help="verify contract SHA and frozen paths (read-only)")
    check.add_argument("--contract", required=True, help="frozen contract JSON path")
    evaluate = sub.add_parser("evaluate", help="verify then compare metrics to frozen targets (read-only)")
    evaluate.add_argument("--contract", required=True, help="frozen contract JSON path")
    evaluate.add_argument("--metrics", required=True, help="measured metrics JSON object")
    return parser.parse_args(argv)


def command_init(args: argparse.Namespace) -> int:
    out = cli_path(args.out, "--out")
    targets_path = cli_path(args.targets, "--targets")
    handoff_path = cli_path(args.handoff, "--handoff")
    preflight_path = cli_path(args.preflight, "--preflight") if args.preflight else None
    sidecar = sidecar_path_for(out)

    if not out.parent.is_dir():
        raise BadInput("--out parent directory does not exist: " + str(out.parent))
    for path, flag in ((out, "--out"), (sidecar, "sidecar")):
        if path.exists() and not args.force:
            raise BadInput(
                flag + " already exists; refusing to overwrite without --force: " + str(path)
            )

    targets_raw = load_json(targets_path, "--targets")
    targets, bounds = validate_targets(targets_raw)
    require_file(handoff_path, "--handoff")
    handoff_rec = path_record(handoff_path)
    if not handoff_rec["sha256"]:
        raise BadInput("--handoff cannot be hashed: " + str(handoff_path))

    preflight_rec: dict[str, Any] | None = None
    preflight: dict[str, Any] | None = None
    if preflight_path is not None:
        preflight = load_json(preflight_path, "--preflight")
        preflight_rec = path_record(preflight_path)
        if not preflight_rec["sha256"]:
            raise BadInput("--preflight cannot be hashed: " + str(preflight_path))

    frozen_tools, frozen_do_not_edit = capture_frozen_shas(preflight)
    created = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    contract: dict[str, Any] = {
        "version": VERSION,
        "kind": "bunker_visual_acceptance_contract",
        "port": PORT,
        "created_at": created,
        "targets": targets,
        "bounds": bounds,
        "source_handoff": handoff_rec,
        "preflight": preflight_rec,
        "frozen_tool_shas": frozen_tools,
        "frozen_do_not_edit": frozen_do_not_edit,
        "guardrails": {
            "frozen_before_lookdev": True,
            "no_default_thresholds": True,
            "no_copied_or_extracted_reference_frames": True,
            "no_gate_profile_threshold_edits": True,
            "tool_writes_limited_to_out_and_sidecar": True,
        },
        "note": args.note,
        "forced_overwrite": bool(args.force),
    }
    digest = contract_digest(contract)
    try:
        with out.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(compact(contract) + "\n")
        with sidecar.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(digest + "  " + out.name + "\n")
    except OSError as exc:
        raise InternalFailure("write failed: " + short_error(exc)) from exc

    emit(
        {
            "ok": True,
            "status": "FROZEN",
            "contract": str(out),
            "sidecar": str(sidecar),
            "contract_sha256": digest,
            "forced_overwrite": bool(args.force),
            "targets": targets,
            "frozen_tool_count": len(frozen_tools),
            "frozen_do_not_edit_count": len(frozen_do_not_edit["entries"]),
            "writes": [str(out), str(sidecar)],
        }
    )
    return EXIT_OK


def command_check(args: argparse.Namespace) -> int:
    contract_path = cli_path(args.contract, "--contract")
    contract, digest = read_contract(contract_path)
    result = check_frozen_paths(contract)
    emit(
        {
            "ok": result["ok"],
            "status": "OK" if result["ok"] else "BLOCKED",
            "contract": str(contract_path),
            "contract_sha256": digest,
            "changed_paths": result["changed_paths"],
            "missing_paths": result["missing_paths"],
            "not_present_at_freeze": result["not_present_at_freeze"],
            "checked_paths": result["checked_paths"],
            "writes": [],
        }
    )
    return EXIT_OK if result["ok"] else EXIT_CHECKSUM


def numeric_from(value: Any, keys: tuple[str, ...] = ("value", "score", "mean")) -> float | None:
    if is_number(value):
        return float(value)
    if isinstance(value, dict):
        for key in keys:
            if is_number(value.get(key)):
                return float(value[key])
    return None


def per_shot_values(metrics: dict[str, Any], field: str) -> dict[str, float]:
    sources: list[Any] = []
    for key in ("per_shot_" + field, "shots_" + field, "shots"):
        if key in metrics and isinstance(metrics[key], (dict, list)) and metrics[key]:
            sources.append(metrics[key])
    result: dict[str, float] = {}
    for source in sources:
        iterable = source.items() if isinstance(source, dict) else enumerate(source)
        for shot, value in iterable:
            number = numeric_from(value, (field, "value", "score", "mean"))
            if number is not None:
                result[str(shot)] = number
    return result


def command_evaluate(args: argparse.Namespace) -> int:
    contract_path = cli_path(args.contract, "--contract")
    metrics_path = cli_path(args.metrics, "--metrics")
    contract, digest = read_contract(contract_path)
    verification = check_frozen_paths(contract)
    if not verification["ok"]:
        emit(
            {
                "ok": False,
                "status": "BLOCKED",
                "result": "HOLD",
                "contract": str(contract_path),
                "contract_sha256": digest,
                "changed_paths": verification["changed_paths"],
                "missing_paths": verification["missing_paths"],
                "failures": ["contract verification failed; metrics were not evaluated"],
                "writes": [],
            }
        )
        return EXIT_CHECKSUM

    raw_metrics = load_json(metrics_path, "--metrics")
    metrics: dict[str, Any] = dict(raw_metrics)
    if isinstance(raw_metrics.get("metrics"), dict):
        for key, value in raw_metrics["metrics"].items():
            metrics.setdefault(key, value)

    per_shot: dict[str, dict[str, float]] = {}
    for field in PER_SHOT_FIELDS:
        values = per_shot_values(metrics, field)
        if values:
            per_shot[field] = values
            derived = "per_shot_min_" + field
            metrics.setdefault(derived, min(values.values()))

    targets = contract["targets"]
    missing_metrics: list[str] = []
    deltas: dict[str, float] = {}
    measured: dict[str, float] = {}
    failures: list[str] = []
    for key, target in sorted(targets.items()):
        observed = numeric_from(metrics.get(key))
        if observed is None:
            missing_metrics.append(key)
            continue
        measured[key] = observed
        delta = observed - float(target)
        deltas[key] = delta
        if delta < 0.0:
            failures.append(key + ": measured " + repr(observed) + " < target " + repr(float(target)))

    per_shot_checks: dict[str, list[dict[str, Any]]] = {}
    for field in PER_SHOT_FIELDS:
        target_key = "per_shot_min_" + field
        if target_key not in targets or field not in per_shot:
            continue
        target = float(targets[target_key])
        checks: list[dict[str, Any]] = []
        for shot, value in sorted(per_shot[field].items(), key=lambda item: str(item[0])):
            delta = value - target
            checks.append({"shot": shot, "measured": value, "delta": delta, "pass": delta >= 0.0})
            if delta < 0.0:
                failures.append(
                    target_key + ": shot " + shot + " measured " + repr(value)
                    + " < target " + repr(target)
                )
        per_shot_checks[field] = checks

    passed = not missing_metrics and not failures
    emit(
        {
            "ok": passed,
            "status": "PASS" if passed else "HOLD",
            "result": "PASS" if passed else "HOLD",
            "contract": str(contract_path),
            "contract_sha256": digest,
            "targets": targets,
            "measured": measured,
            "deltas": deltas,
            "missing_metrics": missing_metrics,
            "per_shot_checks": per_shot_checks,
            "failures": failures,
            "writes": [],
        }
    )
    return EXIT_OK if passed else EXIT_HOLD


def main(argv: list[str]) -> int:
    try:
        args = parse_args(argv)
        if args.command == "init":
            return command_init(args)
        if args.command == "check":
            return command_check(args)
        if args.command == "evaluate":
            return command_evaluate(args)
        raise BadInput("unknown command: " + str(args.command))
    except BadInput as exc:
        emit({"ok": False, "status": "BAD_ARGS", "error": short_error(exc)})
        return EXIT_BAD_ARGS
    except ChecksumFailure as exc:
        emit({"ok": False, "status": "BLOCKED", "error": short_error(exc)})
        return EXIT_CHECKSUM
    except InternalFailure as exc:
        emit({"ok": False, "status": "INTERNAL", "error": short_error(exc)})
        return EXIT_INTERNAL
    except Exception as exc:  # noqa: BLE001 - deterministic JSON on unexpected errors
        emit({"ok": False, "status": "INTERNAL", "error": short_error(exc)})
        return EXIT_INTERNAL


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
