#!/usr/bin/env python3
"""Read-only, deterministic preflight for the port 7882 bunker visual rebuild.

Usage:
  python3 /workspace/shorts/scripts/rebuild_preflight.py
  python3 /workspace/shorts/scripts/rebuild_preflight.py --json
  python3 /workspace/shorts/scripts/rebuild_preflight.py \
    --project /workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts \
    --reference /workspace/shorts/ref/fs-ytP2dzZs/video.mp4 \
    --handoff /workspace/HANDOFF_BUNKER_REBUILD.md \
    --skill-root /workspace/tools/thirdparty/blender-skills-arjun988/.claude/skills

Prints one JSON object on stdout. Reads only explicitly named files, a small
fixed set of tool/gate files, and SKILL.md files under the named skill root.
It never reads copied/extracted reference frames, scans / or /proc, edits
thresholds/gates, or writes files. ffprobe is used only for media facts; the
version probes use <tool> --version. Exit codes: 0 READY, 2 BLOCKED, 3 bad
args/unreadable input, 1 internal error.
"""

import sys
sys.dont_write_bytecode = True

import argparse
import fnmatch
import hashlib
import json
import os
import platform
import shutil
import stat
import subprocess
from fractions import Fraction
from pathlib import Path
from typing import Any

DEFAULT_PROJECT = Path("/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts")
DEFAULT_REFERENCE = Path("/workspace/shorts/ref/fs-ytP2dzZs/video.mp4")
DEFAULT_HANDOFF = Path("/workspace/HANDOFF_BUNKER_REBUILD.md")
DEFAULT_SKILL_ROOT = Path(
    "/workspace/tools/thirdparty/blender-skills-arjun988/.claude/skills"
)
PUBLISHED_MP4 = Path(
    "/workspace/shorts/publish/2026-12-02/008-blue-soldier-hunts.mp4"
)

PROJECT_CONFIGS = (
    "project.yaml",
    "story.json",
    "clauses.json",
    "subs/subs.srt",
    "subs/subs.ass",
)

TOOL_FILES = (
    Path("/workspace/shorts/scripts/frames.py"),
    Path("/workspace/shorts/scripts/check.py"),
    Path("/workspace/shorts/scripts/compare_stills.py"),
    Path("/workspace/shorts/scripts/compare_board.py"),
    Path("/workspace/shorts/scripts/blender_render.py"),
    Path("/workspace/shorts/scripts/picture_gate.py"),
    Path("/workspace/shorts/scripts/gate_stills.py"),
    Path("/workspace/tools/thirdparty/keep-warm/tools/kwm30_driver.py"),
)

CHUNK = 1024 * 1024
MAX_HASH_BYTES = 256 * 1024 * 1024
MAX_SKILL_FILES = 512
MAX_SKILL_DEPTH = 3
MAX_DIR_FILES = 256
MAX_DIR_DEPTH = 3
MAX_DIR_BYTES = 64 * 1024 * 1024
MAX_VERSION_CHARS = 240
MAX_ERROR_CHARS = 400
FFPROBE_TIMEOUT = 30
VERSION_TIMEOUT = 20

FORBIDDEN_ROOTS = (Path("/proc"), Path("/sys"), Path("/dev"))
SKILL_DIGEST_SCHEME = (
    "sha256 over UTF-8 lines '<posix-relative-path>\\t<file-sha256>\\n', "
    "sorted by relative path"
)

REFERENCE_EXPECTATIONS = {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "nb_frames": 1212,
    "duration": 40.4,
}


class BadInput(Exception):
    """Bad CLI argument."""


class UnreadableInput(Exception):
    """Explicitly named input exists but cannot be read."""


def compact(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def emit(payload: dict[str, Any]) -> None:
    sys.stdout.write(compact(payload) + "\n")
    sys.stdout.flush()


def blank_result() -> dict[str, Any]:
    return {
        "status": "BLOCKED",
        "handoff": {
            "path": None,
            "exists": False,
            "sha256": None,
            "bytes": 0,
            "error": None,
        },
        "reference": {
            "path": None,
            "sha256": None,
            "bytes": 0,
            "error": None,
            "ffprobe": {
                "codec": None,
                "width": None,
                "height": None,
                "fps": None,
                "fps_raw": None,
                "nb_frames": None,
                "duration": None,
                "duration_source": None,
                "format_duration": None,
                "ok": False,
                "error": None,
            },
            "expectations": {
                **REFERENCE_EXPECTATIONS,
                "matches": False,
                "mismatches": [],
            },
        },
        "project": {
            "path": None,
            "exists": False,
            "config_sha256": {rel: None for rel in PROJECT_CONFIGS},
            "config_bytes": {rel: 0 for rel in PROJECT_CONFIGS},
            "missing_configs": [],
            "error": None,
        },
        "published": {
            "path": str(PUBLISHED_MP4),
            "exists": False,
            "sha256": None,
            "bytes": 0,
            "must_not_overwrite": True,
            "error": None,
        },
        "tools": {"files": {}, "missing": []},
        "frozen_do_not_edit": {"entries": [], "missing": []},
        "environment": {
            "blender": {"path": None, "version": None, "ok": False, "error": None},
            "ffmpeg": {"path": None, "version": None, "ok": False, "error": None},
            "ffprobe": {"path": None, "version": None, "ok": False, "error": None},
            "python": {"version": None, "executable": None},
        },
        "skills": {
            "path": None,
            "exists": False,
            "skill_md_count": 0,
            "aggregate_sha256": None,
            "digest_scheme": SKILL_DIGEST_SCHEME,
            "max_depth": MAX_SKILL_DEPTH,
            "capped": False,
            "error": None,
        },
        "guardrails": {
            "modifies_files": False,
            "copied_or_extracted_reference_frames_used_as_inputs": False,
            "frame_files_read": 0,
            "root_or_proc_scans": False,
            "threshold_or_gate_edits": False,
            "max_file_bytes": MAX_HASH_BYTES,
            "max_skill_files": MAX_SKILL_FILES,
            "max_directory_files": MAX_DIR_FILES,
            "external_commands": ["ffprobe", "blender --version", "ffmpeg --version", "ffprobe --version"],
        },
        "warnings": [],
        "blockers": [],
    }


class JsonArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        payload = blank_result()
        payload["blockers"] = ["args: " + message + "; use --help for the expected form"]
        emit(payload)
        raise SystemExit(3)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = JsonArgumentParser(
        prog="rebuild_preflight.py",
        description=(
            "Read-only preflight for the bunker visual rebuild handoff on port 7882; "
            "prints one JSON object."
        ),
        epilog=(
            "Exit codes: 0 READY, 2 BLOCKED, 3 bad args/unreadable input, "
            "1 internal error. --json is accepted for compatibility; JSON is default."
        ),
    )
    parser.add_argument("--project", default=str(DEFAULT_PROJECT), help="project directory")
    parser.add_argument("--reference", default=str(DEFAULT_REFERENCE), help="reference video")
    parser.add_argument("--handoff", default=str(DEFAULT_HANDOFF), help="handoff markdown")
    parser.add_argument("--skill-root", default=str(DEFAULT_SKILL_ROOT), help="skills root")
    parser.add_argument(
        "--json",
        action="store_true",
        help="accepted for compatibility; JSON is the default output",
    )
    return parser.parse_args(argv)


def resolve_cli_path(value: str, flag: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise BadInput(flag + " must be a non-empty path")
    if "\x00" in value:
        raise BadInput(flag + " contains a NUL byte")
    raw = value.strip()
    if raw in ("/", "") or any(part == ".." for part in raw.split("/") if part):
        raise BadInput(flag + " must be a bounded path, not / or a path with ..")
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


def short_error(exc: BaseException) -> str:
    text = str(exc) or exc.__class__.__name__
    if len(text) > MAX_ERROR_CHARS:
        return text[:MAX_ERROR_CHARS] + "..."
    return text


def hash_file(path: Path, cap: int = MAX_HASH_BYTES) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            block = handle.read(CHUNK)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def file_record(path: Path, cap: int = MAX_HASH_BYTES, strict: bool = False) -> dict[str, Any]:
    rec: dict[str, Any] = {
        "path": str(path),
        "exists": False,
        "is_file": False,
        "sha256": None,
        "bytes": 0,
        "error": None,
    }
    try:
        info = path.stat()
    except FileNotFoundError:
        return rec
    except OSError as exc:
        if strict:
            raise UnreadableInput(str(path) + ": " + short_error(exc)) from exc
        rec["error"] = short_error(exc)
        return rec
    rec["exists"] = True
    if not stat.S_ISREG(info.st_mode):
        rec["error"] = "not a regular file"
        return rec
    rec["is_file"] = True
    rec["bytes"] = int(info.st_size)
    if info.st_size > cap:
        rec["error"] = "exceeds bounded read cap of " + str(cap) + " bytes"
        return rec
    try:
        rec["sha256"] = hash_file(path, cap=cap)
    except OSError as exc:
        if strict:
            raise UnreadableInput(str(path) + ": " + short_error(exc)) from exc
        rec["error"] = short_error(exc)
    return rec


def iter_bounded_files(
    root: Path,
    max_depth: int,
    max_files: int,
    name_filter: str | None = None,
) -> tuple[list[Path], bool]:
    found: list[Path] = []
    capped = False
    base_depth = len(root.parts)
    try:
        walker = os.walk(str(root), topdown=True, followlinks=False)
        for dirpath, dirnames, filenames in walker:
            current = Path(dirpath)
            depth = len(current.parts) - base_depth
            if depth >= max_depth:
                dirnames[:] = []
            dirnames[:] = sorted(
                name
                for name in dirnames
                if name != "__pycache__" and not (current / name).is_symlink()
            )
            for name in sorted(filenames):
                if name_filter is not None and not fnmatch.fnmatchcase(name, name_filter):
                    continue
                candidate = current / name
                if candidate.is_symlink():
                    continue
                try:
                    if not candidate.is_file():
                        continue
                except OSError:
                    continue
                found.append(candidate)
                if len(found) >= max_files:
                    capped = True
                    break
            if capped:
                break
    except OSError:
        return found, capped
    return found, capped


def aggregate_digest(entries: list[tuple[str, str]]) -> str:
    digest = hashlib.sha256()
    for rel, sha in sorted(entries, key=lambda item: item[0]):
        digest.update((rel + "\t" + sha + "\n").encode("utf-8"))
    return digest.hexdigest()


def directory_record(root: Path, name_filter: str | None = None) -> dict[str, Any]:
    rec: dict[str, Any] = {
        "path": str(root),
        "exists": root.is_dir(),
        "kind": "directory",
        "pattern": name_filter or "*",
        "file_count": 0,
        "bytes": 0,
        "sha256": None,
        "files": [],
        "capped": False,
        "error": None,
    }
    if not rec["exists"]:
        return rec
    paths, capped = iter_bounded_files(
        root, MAX_DIR_DEPTH, MAX_DIR_FILES, name_filter=name_filter
    )
    entries: list[tuple[str, str]] = []
    total = 0
    for path in paths:
        file_rec = file_record(path, cap=MAX_DIR_BYTES)
        if file_rec["exists"] and file_rec["is_file"] and file_rec["sha256"]:
            rel = path.relative_to(root).as_posix()
            entries.append((rel, file_rec["sha256"]))
            total += int(file_rec["bytes"])
            rec["files"].append(
                {
                    "path": str(path),
                    "relative_path": rel,
                    "sha256": file_rec["sha256"],
                    "bytes": int(file_rec["bytes"]),
                }
            )
        elif file_rec["error"]:
            rec["error"] = file_rec["error"]
            break
    rec["file_count"] = len(entries)
    rec["bytes"] = total
    rec["capped"] = capped
    if entries and not rec["error"]:
        rec["sha256"] = aggregate_digest(entries)
    if capped:
        rec["error"] = "bounded file cap reached (" + str(MAX_DIR_FILES) + ")"
    return rec


def skill_record(root: Path) -> dict[str, Any]:
    rec: dict[str, Any] = {
        "path": str(root),
        "exists": root.is_dir(),
        "skill_md_count": 0,
        "aggregate_sha256": None,
        "digest_scheme": SKILL_DIGEST_SCHEME,
        "max_depth": MAX_SKILL_DEPTH,
        "capped": False,
        "error": None,
    }
    if not rec["exists"]:
        return rec
    paths, capped = iter_bounded_files(
        root, MAX_SKILL_DEPTH, MAX_SKILL_FILES, name_filter="SKILL.md"
    )
    entries: list[tuple[str, str]] = []
    for path in paths:
        file_rec = file_record(path, cap=MAX_HASH_BYTES)
        if file_rec["exists"] and file_rec["is_file"] and file_rec["sha256"]:
            entries.append((path.relative_to(root).as_posix(), file_rec["sha256"]))
        elif file_rec["error"]:
            rec["error"] = file_rec["error"]
            break
    rec["skill_md_count"] = len(entries)
    rec["capped"] = capped
    if entries and not rec["error"]:
        rec["aggregate_sha256"] = aggregate_digest(entries)
    if capped:
        rec["error"] = "bounded SKILL.md cap reached (" + str(MAX_SKILL_FILES) + ")"
    return rec


def which_tool(name: str) -> Path | None:
    found = shutil.which(name)
    if not found:
        return None
    try:
        return Path(found).resolve(strict=False)
    except (OSError, RuntimeError, ValueError):
        return Path(found)


def run_version(name: str) -> dict[str, Any]:
    path = which_tool(name)
    rec: dict[str, Any] = {
        "path": str(path) if path else None,
        "version": None,
        "ok": False,
        "returncode": None,
        "error": None,
    }
    if path is None:
        rec["error"] = name + " not found on PATH"
        return rec
    try:
        proc = subprocess.run(
            [str(path), "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=VERSION_TIMEOUT,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        rec["error"] = short_error(exc)
        return rec
    rec["returncode"] = proc.returncode
    lines = [line.strip() for line in (proc.stdout or "").splitlines() if line.strip()]
    if lines:
        first = lines[0]
        rec["version"] = first[:MAX_VERSION_CHARS] + ("..." if len(first) > MAX_VERSION_CHARS else "")
    if not rec["version"]:
        rec["error"] = name + " --version produced no short version"
        return rec
    if proc.returncode != 0:
        rec["error"] = name + " --version exited " + str(proc.returncode) + " but printed a version"
    rec["ok"] = True
    return rec


def parse_int(value: Any) -> int | None:
    if value is None or value == "" or value == "N/A":
        return None
    text = str(value)
    try:
        return int(text)
    except ValueError:
        try:
            return int(float(text))
        except ValueError:
            return None


def parse_float(value: Any) -> float | None:
    if value is None or value == "" or value == "N/A":
        return None
    text = str(value)
    if "/" in text:
        try:
            ratio = Fraction(text)
            return round(float(ratio), 6)
        except (ValueError, ZeroDivisionError):
            return None
    try:
        return round(float(text), 6)
    except ValueError:
        return None


def probe_reference(reference: Path, ffprobe_path: Path | None) -> dict[str, Any]:
    result: dict[str, Any] = {
        "codec": None,
        "width": None,
        "height": None,
        "fps": None,
        "fps_raw": None,
        "nb_frames": None,
        "duration": None,
        "duration_source": None,
        "format_duration": None,
        "ok": False,
        "error": None,
    }
    if ffprobe_path is None:
        result["error"] = "ffprobe not found on PATH"
        return result
    cmd = [
        str(ffprobe_path),
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=codec_type,codec_name,width,height,avg_frame_rate,r_frame_rate,nb_frames,duration",
        "-show_entries",
        "format=duration",
        "-of",
        "json",
        str(reference),
    ]
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=FFPROBE_TIMEOUT,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        result["error"] = short_error(exc)
        return result
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()
        result["error"] = "ffprobe exit " + str(proc.returncode)
        if tail:
            result["error"] += ": " + short_error(tail[-1])
        return result
    try:
        payload = json.loads(proc.stdout or "{}")
    except json.JSONDecodeError as exc:
        result["error"] = "ffprobe JSON parse failed: " + short_error(exc)
        return result
    streams = payload.get("streams") or []
    video = next((item for item in streams if item.get("codec_type") == "video"), None)
    if video is None and streams:
        video = streams[0]
    if video is None:
        result["error"] = "ffprobe reported no video stream"
        return result
    fmt = payload.get("format") or {}
    result["codec"] = video.get("codec_name")
    result["width"] = parse_int(video.get("width"))
    result["height"] = parse_int(video.get("height"))
    result["fps_raw"] = video.get("avg_frame_rate") or video.get("r_frame_rate")
    result["fps"] = parse_float(result["fps_raw"])
    result["nb_frames"] = parse_int(video.get("nb_frames"))
    result["format_duration"] = parse_float(fmt.get("duration"))
    stream_duration = parse_float(video.get("duration"))
    if stream_duration is not None:
        result["duration"] = stream_duration
        result["duration_source"] = "stream.duration"
    elif result["format_duration"] is not None:
        result["duration"] = result["format_duration"]
        result["duration_source"] = "format.duration"
    missing = [
        key
        for key in ("codec", "width", "height", "fps", "nb_frames", "duration")
        if result.get(key) is None
    ]
    if missing:
        result["error"] = "ffprobe missing facts: " + ", ".join(missing)
        return result
    result["ok"] = True
    return result


def expectations_result(probe: dict[str, Any]) -> dict[str, Any]:
    mismatches: list[str] = []
    for key, expected in REFERENCE_EXPECTATIONS.items():
        observed = probe.get(key)
        if observed is None:
            mismatches.append(key + ": observed null, expected " + str(expected))
            continue
        if key == "duration":
            ok = abs(float(observed) - float(expected)) <= 0.01
        else:
            ok = observed == expected
        if not ok:
            mismatches.append(key + ": observed " + str(observed) + ", expected " + str(expected))
    return {
        **REFERENCE_EXPECTATIONS,
        "matches": probe.get("ok", False) and not mismatches,
        "mismatches": mismatches,
    }


def add_missing_warning(result: dict[str, Any], label: str, path: str) -> None:
    result["warnings"].append(label + " missing: " + path)


def build_result(args: argparse.Namespace, result: dict[str, Any]) -> None:
    project = resolve_cli_path(args.project, "--project")
    reference = resolve_cli_path(args.reference, "--reference")
    handoff = resolve_cli_path(args.handoff, "--handoff")
    skill_root = resolve_cli_path(args.skill_root, "--skill-root")

    result["environment"]["python"] = {
        "version": platform.python_version(),
        "executable": sys.executable,
    }
    for name in ("blender", "ffmpeg", "ffprobe"):
        result["environment"][name] = run_version(name)
    if not result["environment"]["ffprobe"]["ok"]:
        result["warnings"].append(
            "ffprobe --version probe did not report a clean version; media probe may still run"
        )

    ffprobe_path = which_tool("ffprobe")
    ffprobe_path_obj = Path(ffprobe_path).resolve(strict=False) if ffprobe_path else None

    handoff_rec = file_record(handoff, strict=True)
    result["handoff"] = {
        "path": str(handoff),
        "exists": handoff_rec["exists"] and handoff_rec["is_file"],
        "sha256": handoff_rec["sha256"],
        "bytes": int(handoff_rec["bytes"]),
        "error": handoff_rec["error"],
    }
    if not result["handoff"]["exists"]:
        if handoff_rec["error"]:
            result["blockers"].append("handoff unreadable: " + str(handoff) + " (" + handoff_rec["error"] + ")")
        else:
            result["blockers"].append("handoff missing: " + str(handoff))

    reference_rec = file_record(reference, strict=True)
    probe = probe_reference(reference, ffprobe_path_obj) if reference_rec["is_file"] else {
        **blank_result()["reference"]["ffprobe"],
        "error": "reference file not readable",
    }
    result["reference"] = {
        "path": str(reference),
        "exists": reference_rec["exists"] and reference_rec["is_file"],
        "sha256": reference_rec["sha256"],
        "bytes": int(reference_rec["bytes"]),
        "error": reference_rec["error"],
        "ffprobe": probe,
        "expectations": expectations_result(probe),
    }
    if not result["reference"]["exists"]:
        if reference_rec["error"]:
            result["blockers"].append("reference unreadable: " + str(reference) + " (" + reference_rec["error"] + ")")
        else:
            result["blockers"].append("reference missing: " + str(reference))
    if result["reference"]["exists"] and not probe.get("ok"):
        result["blockers"].append(
            "reference ffprobe facts unavailable: " + str(reference) + " (" + str(probe.get("error")) + ")"
        )
    if not result["reference"]["expectations"]["matches"] and probe.get("ok"):
        result["warnings"].append(
            "reference facts differ from handoff expectations: "
            + "; ".join(result["reference"]["expectations"]["mismatches"])
        )

    project_exists = project.is_dir()
    project_result: dict[str, Any] = {
        "path": str(project),
        "exists": project_exists,
        "config_sha256": {rel: None for rel in PROJECT_CONFIGS},
        "config_bytes": {rel: 0 for rel in PROJECT_CONFIGS},
        "missing_configs": [],
        "error": None,
    }
    if not project_exists:
        result["blockers"].append("project directory missing: " + str(project))
    else:
        for rel in PROJECT_CONFIGS:
            cfg_path = project / rel
            rec = file_record(cfg_path, strict=True)
            if rec["exists"] and rec["is_file"] and rec["sha256"]:
                project_result["config_sha256"][rel] = rec["sha256"]
                project_result["config_bytes"][rel] = int(rec["bytes"])
            else:
                project_result["missing_configs"].append(rel)
    result["project"] = project_result
    for rel in project_result["missing_configs"]:
        add_missing_warning(result, "project config " + rel, str(project / rel))

    published_rec = file_record(PUBLISHED_MP4, strict=True)
    result["published"] = {
        "path": str(PUBLISHED_MP4),
        "exists": published_rec["exists"] and published_rec["is_file"],
        "sha256": published_rec["sha256"],
        "bytes": int(published_rec["bytes"]),
        "must_not_overwrite": True,
        "error": published_rec["error"],
    }
    if not result["published"]["exists"]:
        if published_rec["error"]:
            result["blockers"].append("published MP4 unreadable: " + str(PUBLISHED_MP4) + " (" + published_rec["error"] + ")")
        else:
            result["blockers"].append("published MP4 missing; do not overwrite: " + str(PUBLISHED_MP4))

    tools_result: dict[str, Any] = {"files": {}, "missing": []}
    for tool in TOOL_FILES:
        rec = file_record(tool)
        tools_result["files"][str(tool)] = rec
        if not rec["exists"] or not rec["is_file"]:
            tools_result["missing"].append(str(tool))
            add_missing_warning(result, "tool", str(tool))
        elif rec["error"]:
            result["warnings"].append("tool unreadable: " + str(tool) + " (" + rec["error"] + ")")
    result["tools"] = tools_result

    frozen: dict[str, Any] = {"entries": [], "missing": []}
    for label, path in (
        ("video-pass/profiles", Path("/workspace/tools/video-pass/profiles")),
        ("gates/profiles", Path("/workspace/frameloop/gates/profiles")),
    ):
        entry = directory_record(path)
        entry["label"] = label
        frozen["entries"].append(entry)
        if not entry["exists"]:
            frozen["missing"].append(str(path))
            add_missing_warning(result, "frozen " + label, str(path))
        elif entry["error"]:
            result["warnings"].append("frozen " + label + ": " + entry["error"])

    threshold_candidates = [
        Path("/workspace/frameloop/gates/thresholds.json"),
        Path("/workspace/tools/video-pass/thresholds.json"),
    ]
    threshold_recs = [file_record(path) for path in threshold_candidates]
    chosen_index = next(
        (idx for idx, rec in enumerate(threshold_recs) if rec["exists"]),
        0,
    )
    chosen = threshold_recs[chosen_index]
    frozen["entries"].append(
        {
            "label": "thresholds.json",
            "path": str(threshold_candidates[chosen_index]),
            "kind": "file",
            "candidates_checked": [str(path) for path in threshold_candidates],
            "exists": chosen["exists"] and chosen["is_file"],
            "sha256": chosen["sha256"],
            "bytes": int(chosen["bytes"]),
            "error": chosen["error"],
        }
    )
    if not chosen["exists"]:
        frozen["missing"].append(str(threshold_candidates[chosen_index]))
        add_missing_warning(result, "frozen thresholds.json", str(threshold_candidates[chosen_index]))

    for label, path in (
        ("picture_gate.py", Path("/workspace/shorts/scripts/picture_gate.py")),
        ("gate_stills.py", Path("/workspace/shorts/scripts/gate_stills.py")),
        ("stylegate.py", Path("/workspace/tools/thirdparty/keep-warm/src/stylegate.py")),
    ):
        rec = file_record(path)
        frozen["entries"].append(
            {
                "label": label,
                "path": str(path),
                "kind": "file",
                "exists": rec["exists"] and rec["is_file"],
                "sha256": rec["sha256"],
                "bytes": int(rec["bytes"]),
                "error": rec["error"],
            }
        )
        if not rec["exists"]:
            frozen["missing"].append(str(path))
            add_missing_warning(result, "frozen " + label, str(path))
        elif rec["error"]:
            result["warnings"].append("frozen " + label + ": " + rec["error"])

    for label, path in (
        (
            "style preset .sha256 files",
            Path("/workspace/tools/thirdparty/keep-warm/style/presets"),
        ),
        (
            "calibration .sha256 files",
            Path("/workspace/tools/thirdparty/keep-warm/generations/calibration"),
        ),
    ):
        entry = directory_record(path, name_filter="*.sha256")
        entry["label"] = label
        frozen["entries"].append(entry)
        if not entry["exists"]:
            frozen["missing"].append(str(path))
            add_missing_warning(result, "frozen " + label, str(path))
        elif entry["error"]:
            result["warnings"].append("frozen " + label + ": " + entry["error"])
    result["frozen_do_not_edit"] = frozen

    skill_rec = skill_record(skill_root)
    result["skills"] = skill_rec
    if not skill_rec["exists"]:
        add_missing_warning(result, "skill root", str(skill_root))
    elif skill_rec["error"]:
        result["warnings"].append("skills: " + skill_rec["error"])

    result["status"] = "READY" if not result["blockers"] else "BLOCKED"


def main(argv: list[str]) -> int:
    result = blank_result()
    try:
        args = parse_args(argv)
        build_result(args, result)
    except (BadInput, UnreadableInput) as exc:
        error = blank_result()
        error["blockers"] = ["input: " + short_error(exc)]
        error["status"] = "BLOCKED"
        emit(error)
        return 3
    except SystemExit:
        raise
    except Exception as exc:  # internal failures must also produce one JSON object
        error = blank_result()
        error["blockers"] = ["internal: " + short_error(exc)]
        error["status"] = "BLOCKED"
        emit(error)
        return 1
    emit(result)
    return 0 if result["status"] == "READY" else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
