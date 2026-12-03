#!/usr/bin/env python3
"""Read-only, deterministic preflight for the port 7878 publish task.

This helper complements ``shorts/scripts/check.py --strict``. ``check.py`` is
the write gate: it publishes the MP4, rewrites catalog.csv and exits on gate
failure. This helper does none of that. It only reads the t94 manifest, frame
dirs, mix, optional VO/subs/story inputs and catalog.csv, then prints one JSON
object so a human or foreman can resolve input paths once, without repeatedly
hunting worktrees and re-checking the same SHAs.

Guardrails: no threshold/gate/renderer/catalog edits, no copied or extracted
reference frames accepted as frame inputs, no writes, no subprocesses, and
bounded reads. Frame dirs are resolved only under explicitly supplied roots
(``--worktrees-root`` / ``--extra-root``, or the explicit ``--frame-dir``
itself); never from ``/`` or ``/proc``.

Frame discovery is deterministic. An explicit ``--frame-dir`` is always
checked first (and is the recommended way to remove ambiguity). Otherwise
candidates from all allowed roots are collected, then ranked by evidence before
the bounded shortlist cap: expected frame count, matching spot SHAs, correct
naming, worktree-root paths over extra-root paths, then lexical path. Root and
filesystem iteration order never decide which candidate survives the cap.

Exit codes: 0 READY, 2 BLOCKED, 3 bad args/unreadable input, 1 internal error.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import struct
import sys
import wave
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_WORKTREES_ROOT = Path("/root/.agentcraft/goose/worktrees/workspace")

MAX_MANIFEST_BYTES = 8 * 1024 * 1024
MAX_TEXT_BYTES = 4 * 1024 * 1024
MAX_MIX_BYTES = 256 * 1024 * 1024
MAX_SPOT_HASH_BYTES = 128 * 1024 * 1024
MAX_FRAME_ENTRIES = 20000
MAX_LIST_ITEMS = 40
MAX_FRAME_CANDIDATES = 48
MAX_ROOT_CHILDREN = 64
MAX_SHA_CANDIDATES = 4
MAX_SPOT_ENTRIES = 64
LABEL_PRIORITY = {
    "frame-dir": 0,
    "manifest.path": 1,
    "manifest.path-relative": 1,
    "root-suffix": 2,
    "t94-suffix": 3,
    "project-frames": 4,
    "repo-t94-suffix": 5,
    "repo-project-frames": 5,
}
CHUNK = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class BadInput(Exception):
    """Bad CLI argument or an explicitly named input that cannot be read."""


def emit(payload: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def blank_result() -> dict[str, Any]:
    return {
        "status": "BLOCKED",
        "frames": {
            "resolved": None,
            "source_worktree": None,
            "count": 0,
            "missing": [],
            "extra": [],
            "total_bytes": 0,
            "naming": {"expected": "f_%05d.png", "ok": False, "bad": []},
            "size": {"expected": "720x1280", "observed": [], "ok": False, "checked": 0},
            "fps": {"expected": 30, "manifest": None, "ok": False},
            "spot_sha_verified": False,
            "spot_sha_detail": {"checked": 0, "passed": 0, "failed": []},
            "candidates_checked": [],
        },
        "mix": {"path": None, "sha256": None, "bytes": 0, "duration": None},
        "inputs": {
            "project": None,
            "story_id": None,
            "vo_files": {"expected": 0, "present": 0, "missing": [], "ok": False},
            "subs_cues": {"srt": None, "ass": None, "ok": False},
            "clauses": None,
        },
        "catalog": {"id": None, "path": None, "repo_relative": False, "row": None},
        "manifest": {"path": None, "fields": {}, "ok": False},
        "blockers": [],
    }


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # noqa: D102 - argparse hook
        result = blank_result()
        result["blockers"] = ["args: " + message + "; use --help for the expected form"]
        emit(result)
        raise SystemExit(3)


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = JsonArgumentParser(
        prog="verify_publish_inputs.py",
        description=("Read-only preflight for publish inputs (one JSON object on stdout); "
                     "frame candidates are evidence-ranked before any cap."),
        epilog=("Complements check.py --strict; never publishes or edits files. "
                "Pass --frame-dir to avoid frame-discovery ambiguity."),
    )
    p.add_argument("--project", required=True,
                   help="repo-relative project dir, e.g. 2026-12-01/008-blue-soldier-hunts")
    p.add_argument("--manifest", required=True,
                   help="t94 manifest JSON (absolute or repo-relative path)")
    p.add_argument("--mix-sha", required=True,
                   help="expected sha256 prefix of edit/mix.wav (8-64 hex chars)")
    p.add_argument("--frame-dir", default=None,
                   help=("explicit t94 frame dir; checked first and treated as an allowed "
                         "root (recommended: avoids discovery ambiguity)"))
    p.add_argument("--expected-frames", type=int, default=1212,
                   help="expected PNG count; also ranks discovery (default: 1212)")
    p.add_argument("--fps", type=int, default=30, help="expected fps (default: 30)")
    p.add_argument("--worktrees-root", default=str(DEFAULT_WORKTREES_ROOT),
                   help=("worktrees root to search; its paths outrank --extra-root paths "
                         "(default: %(default)s)"))
    p.add_argument("--extra-root", action="append", default=[],
                   help="additional search root; repeatable, ranked below --worktrees-root")
    p.add_argument("--json", action="store_true",
                   help="accepted for compatibility; JSON is the default output")
    return p.parse_args(argv)


def validate_common(args: argparse.Namespace) -> tuple[str, str, Path, list[Path]]:
    if not re.fullmatch(r"[0-9a-fA-F]{8,64}", args.mix_sha or ""):
        raise BadInput("--mix-sha must be 8-64 hex characters")
    if args.expected_frames <= 0:
        raise BadInput("--expected-frames must be positive")
    if args.fps <= 0:
        raise BadInput("--fps must be positive")

    given = (args.project or "").strip()
    if given.startswith("/") or re.match(r"^[A-Za-z]:", given):
        raise BadInput("--project must be repo-relative, not absolute")
    raw = given.strip("/")
    parts = [x for x in raw.split("/") if x]
    if not parts or any(x in (".", "..", "~") for x in parts):
        raise BadInput("--project must be a safe repo-relative path")
    if parts[0] == "shorts" and len(parts) > 2 and parts[1] == "projects":
        project_rel = "/".join(parts)
    elif parts[0] == "projects" and len(parts) > 1:
        project_rel = "shorts/" + "/".join(parts)
    else:
        project_rel = "shorts/projects/" + "/".join(parts)
    slug = parts[-1]

    roots: list[Path] = []
    for value in args.extra_root:
        roots.append(normalize_root(value, "--extra-root"))
    roots.append(normalize_root(args.worktrees_root, "--worktrees-root"))
    if args.frame_dir:
        frame_dir = resolve_path(Path(args.frame_dir), "--frame-dir")
        roots.insert(0, frame_dir)
    dedup: list[Path] = []
    for r in roots:
        if r not in dedup:
            dedup.append(r)
    return project_rel, slug, Path(args.manifest), dedup


def normalize_root(value: str, label: str) -> Path:
    p = Path(value or "").expanduser()
    if not p.is_absolute():
        p = ROOT / p
    p = resolve_path(p, label)
    if p == Path("/") or p == Path("/proc") or Path("/proc") in p.parents:
        raise BadInput(label + " may not be / or under /proc: " + str(p))
    if p == Path("/dev") or Path("/dev") in p.parents:
        raise BadInput(label + " may not be under /dev: " + str(p))
    return p


def resolve_path(path: Path, label: str) -> Path:
    try:
        return path.resolve(strict=False)
    except (OSError, RuntimeError, ValueError) as exc:
        raise BadInput("cannot resolve " + label + " " + str(path) + ": " + str(exc))


def display(path: Path | None) -> str | None:
    return None if path is None else str(path)


def under(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def source_label(path: Path, roots: list[Path]) -> str | None:
    for root in roots:
        if under(path, root):
            if path == root:
                return "explicit"
            if root == ROOT:
                return "repo"
            try:
                return path.relative_to(root).parts[0]
            except (ValueError, IndexError):
                return root.name
    return None


def search_bases(roots: list[Path]) -> list[Path]:
    """Deterministic, bounded one-level expansion of explicit roots.

    Worktree roots contain child worktrees, so ``<root>/tmp/t94/...`` is not a
    useful probe. Expand one level only; no recursive hunt and no forbidden
    roots can enter this list because ``normalize_root`` already rejects them.
    """
    bases: list[Path] = []
    for root in sorted(roots, key=str):
        try:
            children = sorted(
                (p for p in root.iterdir() if p.is_dir(follow_symlinks=False)),
                key=lambda p: p.name)
        except OSError:
            children = []
        for candidate in [root] + children[:MAX_ROOT_CHILDREN]:
            if looks_like_reference(candidate):
                continue
            try:
                resolved = candidate.resolve(strict=False)
            except (OSError, RuntimeError):
                continue
            if resolved not in bases:
                bases.append(resolved)
    return sorted(bases, key=str)


def read_bytes_limited(path: Path, limit: int, label: str) -> bytes:
    try:
        size = path.stat().st_size
    except OSError as exc:
        raise BadInput("cannot stat " + label + " " + str(path) + ": " + str(exc))
    if size > limit:
        raise BadInput(label + " is too large (" + str(size) + " bytes): " + str(path))
    try:
        with path.open("rb") as fh:
            return fh.read(limit + 1)
    except OSError as exc:
        raise BadInput("cannot read " + label + " " + str(path) + ": " + str(exc))


def read_json_bounded(path: Path, label: str) -> Any:
    data = read_bytes_limited(path, MAX_MANIFEST_BYTES, label)
    if len(data) > MAX_MANIFEST_BYTES:
        raise BadInput(label + " exceeds size limit: " + str(path))
    try:
        return json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BadInput(label + " is not valid UTF-8 JSON: " + str(path) + ": " + str(exc))


def sha256_file(path: Path, budget: int) -> tuple[str, int]:
    digest = hashlib.sha256()
    used = 0
    try:
        with path.open("rb") as fh:
            while used < budget:
                chunk = fh.read(min(CHUNK, budget - used))
                if not chunk:
                    break
                digest.update(chunk)
                used += len(chunk)
    except OSError as exc:
        raise BadInput("cannot hash " + str(path) + ": " + str(exc))
    return digest.hexdigest(), used


def clipped(items: list[str]) -> list[str]:
    return items[:MAX_LIST_ITEMS]


def pattern_regex(pattern: str) -> re.Pattern[str]:
    escaped = re.escape(pattern)
    for token, replacement in ((r"\%05d", r"\d{5}"), ("%05d", r"\d{5}"),
                               (r"\%d", r"\d+"), ("%d", r"\d+")):
        escaped = escaped.replace(token, replacement)
    return re.compile("^" + escaped + "$")


def looks_like_reference(path: Path) -> bool:
    bad = {"reference", "references", "ref", "ref_frames", "frames_ref", "reference_frames"}
    return any(part.lower() in bad for part in path.parts)


def normalize_size(value: Any) -> str | None:
    if isinstance(value, str):
        m = re.fullmatch(r"\s*(\d+)\s*[xX×]\s*(\d+)\s*", value)
        return m.group(1) + "x" + m.group(2) if m else None
    if isinstance(value, (list, tuple)) and len(value) == 2:
        return str(int(value[0])) + "x" + str(int(value[1]))
    if isinstance(value, dict):
        w, h = value.get("width"), value.get("height")
        if w is not None and h is not None:
            return str(int(w)) + "x" + str(int(h))
    return None


def check_manifest(manifest: Any, args: argparse.Namespace, result: dict[str, Any]) -> str:
    issues: list[str] = []
    if not isinstance(manifest, dict):
        raise BadInput("manifest JSON must be an object")
    fields = result["manifest"]["fields"]
    for key in ("path", "count", "expected", "missing", "extra", "total_bytes",
                "naming", "size", "fps", "spot_sha_every", "spot_sha", "files"):
        fields[key] = manifest.get(key)
    result["manifest"]["ok"] = True

    if not isinstance(manifest.get("path"), str) or not manifest["path"].strip():
        issues.append("manifest: path is missing; regenerate the t94 manifest")
    count = manifest.get("count")
    if not isinstance(count, int) or count != args.expected_frames:
        issues.append("manifest: count=%r, expected %d; use the accepted t94 manifest"
                      % (count, args.expected_frames))
    expected_field = manifest.get("expected")
    if expected_field is not None and expected_field != args.expected_frames:
        issues.append("manifest: expected=%r, expected %d; regenerate the manifest"
                      % (expected_field, args.expected_frames))
    for key in ("missing", "extra"):
        value = manifest.get(key)
        if not isinstance(value, list):
            issues.append("manifest: %s is not a list" % key)
        elif value:
            issues.append("manifest: %s has %d entries (%s); use a complete frame manifest"
                          % (key, len(value), ", ".join(map(str, clipped(value)))))
    naming = manifest.get("naming")
    if naming != "f_%05d.png":
        issues.append("manifest: naming=%r, expected 'f_%05d.png'" % (naming,))
    size = normalize_size(manifest.get("size"))
    if size != "720x1280":
        issues.append("manifest: size=%r, expected '720x1280'" % (manifest.get("size"),))
    fps = manifest.get("fps")
    if fps != args.fps:
        issues.append("manifest: fps=%r, expected %d" % (fps, args.fps))

    spot = manifest.get("spot_sha")
    if not isinstance(spot, list) or not spot:
        issues.append("manifest: spot_sha must be a non-empty list")
        spot = []
    elif len(spot) > MAX_SPOT_ENTRIES:
        issues.append("manifest: spot_sha has %d entries (limit %d)" % (len(spot), MAX_SPOT_ENTRIES))
        spot = spot[:MAX_SPOT_ENTRIES]
    for item in spot:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str) \
                or not re.fullmatch(r"[0-9a-fA-F]{64}", str(item.get("sha256") or "")):
            issues.append("manifest: each spot_sha entry needs name and 64-hex sha256")
            break

    files = manifest.get("files")
    if files is not None:
        if not isinstance(files, list) or len(files) != args.expected_frames:
            issues.append("manifest: files has %s entries, expected %d"
                          % (len(files) if isinstance(files, list) else "no", args.expected_frames))
        else:
            names = [f.get("name") if isinstance(f, dict) else None for f in files]
            rx = pattern_regex(str(naming or "f_%05d.png"))
            bad_names = [n for n in names if not isinstance(n, str) or not rx.fullmatch(n)]
            if bad_names:
                issues.append("manifest: %d file names do not match %s"
                              % (len(bad_names), naming))
            total = 0
            for f in files:
                if isinstance(f, dict) and isinstance(f.get("bytes"), int):
                    total += f["bytes"]
            declared = manifest.get("total_bytes")
            if declared is not None and total != declared:
                issues.append("manifest: total_bytes=%r but files sum to %d" % (declared, total))
    result["frames"]["fps"] = {"expected": args.fps, "manifest": fps, "ok": fps == args.fps}
    result["frames"]["size"]["expected"] = size or "720x1280"
    result["frames"]["naming"]["expected"] = str(naming or "f_%05d.png")
    result["blockers"].extend(issues)
    return str(naming or "f_%05d.png")


def build_frame_candidates(project_rel: str, manifest: dict[str, Any],
                           roots: list[Path], explicit: Path | None) -> tuple[list[tuple[Path, str]], list[str]]:
    """Collect bounded candidates; evidence ranking and cap happen in resolve_frames.

    Explicit --frame-dir stays first. Other candidates are de-duplicated and
    sorted by label priority then path, so CLI/root order and directory
    iteration order cannot decide which paths reach the evidence ranking.
    """
    candidates: list[tuple[Path, str]] = []
    notes: list[str] = []
    seen: dict[Path, str] = {}
    explicit_resolved: Path | None = None

    def add(raw: Path | str | None, label: str) -> None:
        nonlocal explicit_resolved
        if raw is None or str(raw) == "":
            return
        path = Path(raw)
        if not path.is_absolute() and label != "manifest.path-relative":
            path = ROOT / path
        try:
            resolved = resolve_path(path, label)
        except BadInput as exc:
            notes.append(str(exc))
            return
        if not any(under(resolved, root) for root in roots):
            notes.append("frames: skipped %s outside allowed roots: %s" % (label, resolved))
            return
        if looks_like_reference(resolved):
            notes.append("frames: skipped reference-derived path: %s" % resolved)
            return
        if label == "frame-dir":
            explicit_resolved = resolved
        if resolved in seen:
            if LABEL_PRIORITY.get(label, 99) < LABEL_PRIORITY.get(seen[resolved], 99):
                seen[resolved] = label
            return
        seen[resolved] = label

    if explicit is not None:
        add(explicit, "frame-dir")
    hint = manifest.get("path")
    if isinstance(hint, str) and hint.strip():
        hint_path = Path(hint)
        if hint_path.is_absolute():
            for root in sorted(roots, key=str):
                if under(resolve_path(hint_path, "manifest.path"), root):
                    add(hint_path, "manifest.path")
        else:
            add(hint_path, "manifest.path-relative")
    suffix: Path | None = None
    if isinstance(hint, str):
        parts = Path(hint).parts
        if "tmp" in parts:
            suffix = Path(*parts[parts.index("tmp"):])
    if suffix is None:
        suffix = Path("tmp/t94/proj/frames")
    for base in search_bases(roots):
        add(base / suffix, "root-suffix")
        add(base / "tmp/t94/proj/frames", "t94-suffix")
        add(base / project_rel / "frames", "project-frames")
    add(ROOT / "tmp/t94/proj/frames", "repo-t94-suffix")
    add(ROOT / project_rel / "frames", "repo-project-frames")
    others = sorted(
        ((p, label) for p, label in seen.items() if p != explicit_resolved),
        key=lambda item: (LABEL_PRIORITY.get(item[1], 99), str(item[0])))
    if explicit_resolved is not None:
        candidates.append((explicit_resolved, "frame-dir"))
    candidates.extend(others)
    return candidates, notes


def scan_frames(path: Path, pattern: str, expected: int) -> dict[str, Any]:
    rx = pattern_regex(pattern)
    names: list[str] = []
    sizes: dict[str, int] = {}
    truncated = False
    try:
        with os.scandir(path) as entries:
            for entry in entries:
                if not entry.name.lower().endswith(".png"):
                    continue
                try:
                    if not entry.is_file(follow_symlinks=False):
                        continue
                    st = entry.stat(follow_symlinks=False)
                except OSError:
                    continue
                if len(names) >= MAX_FRAME_ENTRIES:
                    truncated = True
                    continue
                names.append(entry.name)
                sizes[entry.name] = int(st.st_size)
    except OSError as exc:
        return {"error": "cannot scan " + str(path) + ": " + str(exc)}
    names.sort()
    found = set(names)
    expected_names = {pattern % i for i in range(expected)} if "%" in pattern else set()
    missing = sorted(expected_names - found)
    extra = sorted(found - expected_names)
    bad_names = sorted(n for n in names if not rx.fullmatch(n))
    total_bytes = sum(sizes.get(pattern % i, 0) for i in range(expected)) if expected_names else 0
    return {
        "path": path,
        "count": len(names),
        "names": names,
        "sizes": sizes,
        "missing": missing,
        "extra": extra,
        "bad_names": bad_names,
        "total_bytes": total_bytes,
        "truncated": truncated,
    }


def png_size(path: Path) -> str | None:
    try:
        with path.open("rb") as fh:
            head = fh.read(24)
    except OSError:
        return None
    if len(head) < 24 or head[:8] != PNG_SIGNATURE or head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return "%dx%d" % (width, height)


def check_frame_size(scan: dict[str, Any], pattern: str, expected: int, want: str) -> dict[str, Any]:
    indexes = sorted({0, expected // 2, expected - 1})
    observed: list[str] = []
    checked = 0
    for i in indexes:
        name = pattern % i
        if name not in scan["sizes"]:
            continue
        got = png_size(scan["path"] / name)
        checked += 1
        if got is not None and got not in observed:
            observed.append(got)
    return {
        "expected": want,
        "observed": observed,
        "checked": checked,
        "ok": bool(observed) and all(value == want for value in observed),
    }


def verify_spot(path: Path, spot: list[dict[str, Any]], scan: dict[str, Any],
                budget: int) -> tuple[int, list[str], int]:
    passed = 0
    failed: list[str] = []
    for item in spot:
        name = str(item.get("name") or "")
        want_sha = str(item.get("sha256") or "").lower()
        want_bytes = item.get("bytes")
        got_bytes = scan["sizes"].get(name)
        if got_bytes is None:
            failed.append(name + ":missing")
            continue
        if isinstance(want_bytes, int) and want_bytes != got_bytes:
            failed.append(name + ":bytes")
            continue
        if budget <= 0:
            failed.append(name + ":hash-budget")
            continue
        got_sha, used = sha256_file(path / name, budget)
        budget -= used
        if got_sha != want_sha:
            failed.append(name + ":sha")
        else:
            passed += 1
    return passed, failed, budget


def resolve_frames(project_rel: str, manifest: dict[str, Any], args: argparse.Namespace,
                   roots: list[Path], result: dict[str, Any]) -> None:
    frames = result["frames"]
    pattern = str(manifest.get("naming") or "f_%05d.png")
    want_size = normalize_size(manifest.get("size")) or "720x1280"
    spot_raw = manifest.get("spot_sha") if isinstance(manifest.get("spot_sha"), list) else []
    spot = [x for x in spot_raw[:MAX_SPOT_ENTRIES] if isinstance(x, dict)]
    explicit = resolve_path(Path(args.frame_dir), "--frame-dir") if args.frame_dir else None
    worktree_root = normalize_root(args.worktrees_root, "--worktrees-root")
    extra_roots = [normalize_root(value, "--extra-root") for value in args.extra_root]

    def root_rank(path: Path) -> int:
        if under(path, worktree_root):
            return 0
        if any(under(path, root) for root in extra_roots):
            return 1
        return 2

    candidates, notes = build_frame_candidates(project_rel, manifest, roots, explicit)
    if not candidates:
        frames["candidates_checked"] = clipped(notes)
        result["blockers"].append(
            "frames: no frame dir resolved under the supplied roots; pass --frame-dir "
            "with the accepted t94 frames or add --extra-root <worktree>")
        return

    quick: list[dict[str, Any]] = []
    for path, label in candidates:
        if not path.is_dir():
            continue
        scan = scan_frames(path, pattern, args.expected_frames)
        if "error" in scan:
            notes.append(scan["error"])
            continue
        size_info = check_frame_size(scan, pattern, args.expected_frames, want_size)
        quick.append({
            "path": path,
            "label": label,
            "scan": scan,
            "size": size_info,
            "complete": (scan["count"] == args.expected_frames
                         and not scan["missing"] and not scan["extra"]),
            "explicit": explicit is not None and path == explicit,
            "count_gap": abs(scan["count"] - args.expected_frames),
            "naming_ok": (not scan["bad_names"] and not scan["missing"]
                          and not scan["extra"]),
            "root_rank": root_rank(path),
        })
    if not quick:
        frames["candidates_checked"] = clipped(notes + ["no directory candidates"])
        result["blockers"].append(
            "frames: no readable frame directory under the supplied roots; "
            "pass --frame-dir or --extra-root <worktree>")
        return

    # Rank on evidence before any shortlist cap. Hashing is bounded by one
    # disk budget and follows a deterministic preliminary order, so spot
    # evidence cannot depend on root or filesystem iteration order.
    pre_ranked = sorted(quick, key=lambda q: (
        0 if q["explicit"] else 1,
        q["count_gap"],
        0 if q["naming_ok"] else 1,
        q["root_rank"], str(q["path"])))
    rank_budget = MAX_SPOT_HASH_BYTES
    for q in pre_ranked:
        passed, failed, rank_budget = verify_spot(q["path"], spot, q["scan"], rank_budget)
        q["spot_ok"] = bool(spot) and passed == len(spot) and not failed
    ranked = sorted(quick, key=lambda q: (
        0 if q["explicit"] else 1,
        q["count_gap"],
        0 if q["spot_ok"] else 1,
        0 if q["naming_ok"] else 1,
        q["root_rank"], str(q["path"])))[:MAX_FRAME_CANDIDATES]

    shortlist = [q for q in ranked if q["complete"] and not q["scan"]["bad_names"]
                 and q["size"]["ok"]]
    ordered = shortlist or sorted(ranked, key=lambda q: (
        -q["scan"]["count"], len(q["scan"]["missing"]), len(q["scan"]["extra"]),
        0 if q["naming_ok"] else 1, q["root_rank"], str(q["path"])))
    chosen: dict[str, Any] | None = None
    detail: dict[str, Any] = {"checked": 0, "passed": 0, "failed": []}
    best_detail: dict[str, Any] | None = None
    budget = MAX_SPOT_HASH_BYTES
    for q in ordered[:MAX_SHA_CANDIDATES]:
        passed, failed, budget = verify_spot(q["path"], spot, q["scan"], budget)
        candidate_detail = {"checked": len(spot), "passed": passed,
                            "failed": clipped(failed), "candidate": display(q["path"])}
        if best_detail is None:
            best_detail = candidate_detail
        if passed == len(spot) and not failed:
            chosen = q
            detail = candidate_detail
            break
    if chosen is None:
        chosen = ordered[0]
        detail = best_detail or detail

    scan = chosen["scan"]
    frames["resolved"] = display(chosen["path"])
    frames["source_worktree"] = source_label(chosen["path"], roots)
    frames["count"] = scan["count"]
    frames["missing"] = clipped(scan["missing"])
    frames["extra"] = clipped(scan["extra"])
    frames["total_bytes"] = scan["total_bytes"]
    frames["naming"] = {
        "expected": pattern,
        "ok": not scan["bad_names"],
        "bad": clipped(scan["bad_names"]),
    }
    frames["size"] = chosen["size"]
    frames["spot_sha_verified"] = bool(spot) and detail["passed"] == len(spot) and not detail["failed"]
    frames["spot_sha_detail"] = detail
    frames["candidates_checked"] = clipped(
        [display(q["path"]) + " (" + q["label"] + ", " + str(q["scan"]["count"]) + " PNGs)"
         for q in ranked] + notes)

    if scan["count"] != args.expected_frames:
        result["blockers"].append(
            "frames: %s has %d PNGs, expected %d; use the accepted t94 render, not a partial dir"
            % (frames["resolved"], scan["count"], args.expected_frames))
    if scan["missing"]:
        result["blockers"].append(
            "frames: missing %d expected PNGs (e.g. %s); re-resolve the frame dir"
            % (len(scan["missing"]), ", ".join(scan["missing"][:3])))
    if scan["extra"]:
        result["blockers"].append(
            "frames: %d unexpected PNGs (e.g. %s); do not mix renders"
            % (len(scan["extra"]), ", ".join(scan["extra"][:3])))
    if scan["bad_names"]:
        result["blockers"].append(
            "frames: %d PNG names do not match %s" % (len(scan["bad_names"]), pattern))
    if not frames["size"]["ok"]:
        result["blockers"].append(
            "frames: PNG sample size %s, expected %s; do not resize or substitute frames"
            % (frames["size"]["observed"] or ["unreadable"], want_size))
    if not frames["spot_sha_verified"]:
        result["blockers"].append(
            "frames: spot SHA mismatch at %s (%s); use the manifest's t94 frames"
            % (detail.get("candidate") or frames["resolved"],
               ", ".join(detail["failed"]) or "no hashes checked"))


def project_dirs(project_rel: str, roots: list[Path]) -> list[Path]:
    dirs: list[Path] = []
    seen: set[Path] = set()
    for root in search_bases(roots + [ROOT]):
        candidate = root / project_rel if project_rel.startswith("shorts/") \
            else root / "shorts/projects" / project_rel
        try:
            resolved = resolve_path(candidate, "project")
        except BadInput:
            continue
        if resolved not in seen:
            seen.add(resolved)
            dirs.append(resolved)
    return dirs


def wav_duration(path: Path) -> float | None:
    try:
        with wave.open(str(path), "rb") as wav:
            rate = wav.getframerate()
            if rate <= 0:
                return None
            return round(wav.getnframes() / float(rate), 3)
    except (OSError, EOFError, wave.Error):
        return None


def verify_mix(project_rel: str, args: argparse.Namespace, roots: list[Path],
               result: dict[str, Any]) -> Path | None:
    checked: list[tuple[Path, str]] = []
    for project in project_dirs(project_rel, roots):
        mix = project / "edit" / "mix.wav"
        if not mix.is_file():
            continue
        try:
            sha, _ = sha256_file(mix, MAX_MIX_BYTES)
        except BadInput as exc:
            result["blockers"].append("mix: " + str(exc))
            continue
        checked.append((mix, sha))
        if sha.startswith(args.mix_sha.lower()):
            try:
                size = mix.stat().st_size
            except OSError as exc:
                raise BadInput("cannot stat mix " + str(mix) + ": " + str(exc))
            result["mix"] = {"path": display(mix), "sha256": sha, "bytes": size,
                             "duration": wav_duration(mix)}
            return mix.parent.parent
    if checked:
        mix, sha = checked[0]
        result["mix"] = {"path": display(mix), "sha256": sha,
                         "bytes": mix.stat().st_size if mix.exists() else 0,
                         "duration": wav_duration(mix)}
        result["blockers"].append(
            "mix: %s sha256 %s does not start with %s; resolve the mix before publish"
            % (mix, sha, args.mix_sha))
        return mix.parent.parent
    else:
        result["blockers"].append(
            "mix: no edit/mix.wav found under the project roots; pass --extra-root "
            "with the tree that holds the accepted mix")
    return None


def count_subs(text: str, kind: str) -> int:
    if kind == "srt":
        return sum(1 for line in text.splitlines() if "-->" in line)
    return sum(1 for line in text.splitlines()
               if line.strip().lower().startswith("dialogue:"))


def verify_inputs(project: Path | None, slug: str, result: dict[str, Any]) -> None:
    inputs = result["inputs"]
    if project is None or not project.is_dir():
        result["blockers"].append(
            "inputs: no project dir with a mix was found, so VO/subs/story could not be checked")
        return
    inputs["project"] = display(project)

    story_path = project / "story.json"
    if story_path.is_file():
        story = read_json_bounded(story_path, "story.json")
        story_id = story.get("id") if isinstance(story, dict) else None
        inputs["story_id"] = story_id
        if story_id != slug:
            result["blockers"].append(
                "inputs: story.json id %r does not match project slug %s" % (story_id, slug))

    vo_entries: list[str] = []
    for rel in ("vo/vo.json", "vo/words.json"):
        path = project / rel
        if not path.is_file():
            continue
        data = read_json_bounded(path, rel)
        if isinstance(data, dict):
            entries = data.values() if rel.endswith("vo.json") else (data.get("clauses") or [])
            for item in entries:
                if isinstance(item, dict) and isinstance(item.get("file"), str):
                    vo_entries.append(item["file"])
        break
    if not vo_entries and (project / "vo").is_dir():
        vo_entries = sorted(p.name for p in (project / "vo").glob("*.wav"))
    vo_entries = sorted(set(vo_entries))
    if not vo_entries:
        inputs["vo_files"]["ok"] = True
    if vo_entries:
        missing: list[str] = []
        for rel in vo_entries:
            rel_path = Path(rel)
            candidate = project / rel_path if not rel_path.is_absolute() else rel_path
            if rel_path.is_absolute() or ".." in rel_path.parts or not candidate.is_file():
                missing.append(rel)
        inputs["vo_files"] = {
            "expected": len(vo_entries),
            "present": len(vo_entries) - len(missing),
            "missing": clipped(missing),
            "ok": not missing,
        }
        if missing:
            result["blockers"].append(
                "inputs: VO files missing for %s; restore the clause WAVs before publish"
                % ", ".join(missing[:3]))

    cues: dict[str, int | None] = {"srt": None, "ass": None}
    for kind, rel in (("srt", "subs/subs.srt"), ("ass", "subs/subs.ass")):
        path = project / rel
        if path.is_file():
            text = read_bytes_limited(path, MAX_TEXT_BYTES, rel).decode("utf-8", "replace")
            cues[kind] = count_subs(text, kind)
    present_counts = [v for v in cues.values() if isinstance(v, int)]
    inputs["subs_cues"] = {
        "srt": cues["srt"], "ass": cues["ass"],
        "ok": len(set(present_counts)) <= 1,
    }
    if not inputs["subs_cues"]["ok"]:
        result["blockers"].append(
            "inputs: subs cue counts disagree (srt=%s, ass=%s); regenerate subtitles"
            % (cues["srt"], cues["ass"]))

    clauses_path = project / "clauses.json"
    if clauses_path.is_file():
        clauses = read_json_bounded(clauses_path, "clauses.json")
        if isinstance(clauses, dict) and isinstance(clauses.get("clauses"), list):
            inputs["clauses"] = len(clauses["clauses"])


def verify_catalog(slug: str, story_id: str | None, roots: list[Path],
                   result: dict[str, Any]) -> None:
    catalog_path = ROOT / "shorts" / "catalog.csv"
    row: dict[str, str] | None = None
    if catalog_path.is_file():
        text = read_bytes_limited(catalog_path, MAX_TEXT_BYTES, "catalog.csv").decode("utf-8", "replace")
        lines = text.splitlines()[:10000]
        for record in csv.DictReader(lines):
            if record.get("id") in (slug, story_id):
                row = record
                break
    if row is None:
        result["blockers"].append(
            "catalog: no row for %s in shorts/catalog.csv; add the row in the publish task"
            % slug)
        return
    path = (row.get("mp4") or "").strip()
    candidate = Path(path) if path else None
    repo_relative = bool(path) and candidate is not None and not candidate.is_absolute() \
        and not re.match(r"^[A-Za-z]:", path) and ".." not in candidate.parts
    if repo_relative:
        resolved = resolve_path(ROOT / candidate, "catalog.mp4")
        if any(under(resolved, root) for root in roots) and not under(resolved, ROOT):
            repo_relative = False
    result["catalog"] = {
        "id": row.get("id"), "path": path, "repo_relative": repo_relative,
        "row": {k: row.get(k) for k in ("id", "status", "dur", "MB", "mp4", "at")},
    }
    if not repo_relative:
        result["blockers"].append(
            "catalog: mp4 path %r is not repo-relative; use a path such as "
            "shorts/projects/<date>/<id>/out/<id>.mp4" % path)


def run(args: argparse.Namespace) -> tuple[dict[str, Any], int]:
    project_rel, slug, manifest_arg, roots = validate_common(args)
    result = blank_result()
    manifest_path = manifest_arg if manifest_arg.is_absolute() else ROOT / manifest_arg
    manifest = read_json_bounded(manifest_path, "manifest")
    result["manifest"]["path"] = display(manifest_path)
    pattern = check_manifest(manifest, args, result)
    resolve_frames(project_rel, manifest, args, roots, result)
    project = verify_mix(project_rel, args, roots, result)
    verify_inputs(project, slug, result)
    verify_catalog(slug, str(result["inputs"]["story_id"] or ""), roots, result)
    result["manifest"]["ok"] = not any(b.startswith("manifest:") for b in result["blockers"])
    if result["blockers"]:
        return result, 2
    result["status"] = "READY"
    return result, 0


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    try:
        result, code = run(args)
    except BadInput as exc:
        result = blank_result()
        result["blockers"] = ["input: " + str(exc)]
        emit(result)
        return 3
    except Exception as exc:  # deterministic fallback, no traceback on stdout
        result = blank_result()
        result["blockers"] = ["internal: " + type(exc).__name__ + ": " + str(exc)]
        emit(result)
        return 1
    emit(result)
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
