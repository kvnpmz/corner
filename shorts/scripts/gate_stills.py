#!/usr/bin/env python3
"""Deterministic picture gate.

Loose mode (default) is unchanged from t7: compare_stills mean, reference
contract and review findings.  ``--strict`` replaces that with the
reference-video instrument (SSIM + edge agreement + per-shot two-time
consistency) from ``picture_gate.py``; any miss fails and names the sample and
metric.  ``--two-time-only`` is the Option C acceptance: the per-shot
two-time track gates, while SSIM and edge are still computed and printed as
non-gating diagnostics.  Missing/stale samples still fail.  Boards are not
scored.

Usage:
    python gate_stills.py --project <proj> [--scores preview/compare_stills.json]
    python gate_stills.py --project <proj> --strict [--manifest samples.json]
    python gate_stills.py --project <proj> --two-time-only [--manifest samples.json]
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def arg(name: str, default=None):
    if name in sys.argv:
        i = sys.argv.index(name)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


def acceptance_mode() -> str:
    """CLI/env -> acceptance mode.  Default stays ``strict``.

    Explicit flags win over the environment; ``--acceptance`` is the most
    specific, then ``--two-time-only`` / ``--strict``.
    """
    import picture_gate

    mode = os.environ.get("PICTURE_ACCEPTANCE", "")
    if "--acceptance" in sys.argv:
        mode = arg("--acceptance") or mode
    elif "--two-time-only" in sys.argv:
        mode = picture_gate.ACCEPTANCE_TWO_TIME
    elif "--strict" in sys.argv:
        mode = picture_gate.ACCEPTANCE_STRICT
    return mode or picture_gate.ACCEPTANCE_STRICT


def strict_picture_gate(proj: Path, acceptance: str | None = None) -> int:
    """Release bar: every sample passes SSIM + edge + two-time by default.

    With ``acceptance="two_time"`` the per-shot two-time track is the bar and
    SSIM/edge are reported as non-gating diagnostics.
    """
    import picture_gate

    acceptance = acceptance or acceptance_mode()
    report = gate_project(proj, acceptance=acceptance)
    picture_gate.print_result(report)
    return 0 if report["ok"] else 1


def gate_project(proj: Path, acceptance: str = "strict") -> dict:
    import picture_gate

    manifest = arg("--manifest") or str(proj / "preview" / "gate" / "samples.json")
    if not Path(manifest).exists():
        manifest = None
    return picture_gate.gate_project(
        proj, manifest, arg("--ref-video"), acceptance=acceptance)


def main() -> int:
    proj = Path(arg("--project", ".")).resolve()
    strict = ("--strict" in sys.argv
              or "--two-time-only" in sys.argv
              or "--acceptance" in sys.argv
              or os.environ.get("PICTURE_STRICT") == "1"
              or os.environ.get("PICTURE_ACCEPTANCE", "") != "")
    if strict:
        rc = strict_picture_gate(proj)
        mode = acceptance_mode()
        if mode == "two_time":
            print("GATE %s two-time acceptance" % ("ok" if rc == 0 else "fail"))
        else:
            print("GATE %s strict picture" % ("ok" if rc == 0 else "fail"))
        return rc

    threshold = float(os.environ.get("PICTURE_MIN_SCORE", "0.30"))
    cmp_p = proj / (arg("--scores") or "preview/compare_stills.json")
    if not cmp_p.is_absolute():
        cmp_p = proj / cmp_p
    if not cmp_p.exists():
        print("GATE fail no preview/compare_stills.json")
        return 1

    data = json.loads(cmp_p.read_text(encoding="utf-8"))
    mean = float(data.get("mean") or 0.0)
    bad = []

    if mean < threshold:
        bad.append("score %.3f < %.3f" % (mean, threshold))

    ref_p = proj / "reference.json"
    if data.get("ref") and not ref_p.exists():
        bad.append("missing reference contract")
    if ref_p.exists():
        ref = json.loads(ref_p.read_text(encoding="utf-8"))
        spec_p = proj / "scene" / "spec.json"
        if not spec_p.exists():
            bad.append("no scene/spec.json")
        else:
            spec = json.loads(spec_p.read_text(encoding="utf-8"))
            want_rig = str(ref.get("rig") or "")
            got_rig = str(spec.get("rig") or "")
            if want_rig and got_rig != want_rig:
                bad.append("rig %s not %s" % (got_rig or "?", want_rig))
            want_kinds = list(ref.get("actor_kinds") or [])
            got_kinds = [str(a.get("kind") or "") for a in (spec.get("actors") or [])]
            if want_kinds and got_kinds != want_kinds:
                bad.append("actors %s not %s" % (got_kinds or "?", want_kinds))
            want_dur = float(ref.get("duration") or 0)
            got_dur = float(((spec.get("format") or {}).get("dur")) or 0)
            if want_dur and abs(got_dur - want_dur) > 0.6:
                bad.append("duration %.2f not %.2f" % (got_dur, want_dur))
            want_shots = list(ref.get("shots") or [])
            scenes = list(spec.get("scenes") or [])
            if len(want_shots) != len(scenes):
                bad.append("shots %d not %d" % (len(scenes), len(want_shots)))
            else:
                for i, (want, got) in enumerate(zip(want_shots, scenes)):
                    gv0, gv1 = got.get("ref_t0"), got.get("ref_t1")
                    if gv0 is None or gv1 is None:
                        bad.append("shot %d bounds" % (i + 1))
                        break
                    w0 = float(want.get("ref_t0") or 0)
                    w1 = float(want.get("ref_t1") or 0)
                    g0, g1 = float(gv0), float(gv1)
                    if abs(w0 - g0) > 0.06 or abs(w1 - g1) > 0.06:
                        bad.append("shot %d bounds" % (i + 1))
                        break

    findings_p = proj / "pilot" / "findings.jsonl"
    if findings_p.exists():
        for line in findings_p.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if str(row.get("sev")) == "fail":
                bad.append("%s/%s" % (row.get("beat"), row.get("code")))

    if bad:
        print("GATE fail " + "; ".join(bad[:8]))
        return 1

    print("GATE ok mean=%.3f threshold=%.3f fails=0" % (mean, threshold))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
