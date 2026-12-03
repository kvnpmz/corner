#!/usr/bin/env python3
"""Render the gate's own start/mid/end samples for every shot.

The picture gate (``picture_gate.discover_samples``) derives its sample times
from each scene's ``ref_t0``/``ref_t1`` with ``sample_times`` (t67 rules:
margin inside the shot, transition pad).  This script renders exactly those
times through ``blender_render`` so the gate can score real pictures, and
writes a manifest with the same shot/tag/ref_t keys the gate reads.

Per-shot tracks are applied from a params file rather than hand-edited into
the job:

    {"shots": {"c01": {"camera": {"yaw": [s, 0, e], ...},
                       "actors": {"blue": [[sx,sy,sz], [0,0,0], [ex,ey,ez]]}}}}

The renderer reads ``camera.keys`` and ``actor_states[aid].keys.move``; a
missing key falls back to the global t70 profile, so a job without params
renders exactly as before.

Usage:
    python shot_samples.py --project <proj> [--params p.json] [--outdir D]
        [--manifest <proj>/preview/gate/samples.json] [--tags start,mid,end]
        [--workers 4]
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import picture_gate  # noqa: E402

TAGS = ("start", "mid", "end")


def load_json(path: Path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def gate_times(proj: Path, job: dict, ref: str = ""):
    """(scene, id, tag, time, window) for every shot, gate sampling rules."""
    ref = ref or str((load_json(proj / "reference.json", {}) or {}).get("source") or "")
    breakdown = picture_gate.breakdown_shots(proj, ref)
    rows = []
    for i, sc in enumerate(job.get("scenes") or []):
        sid = str(sc.get("id") or "s%d" % (i + 1))
        t0 = float(sc.get("ref_t0", sc.get("t0", 0.0)))
        t1 = float(sc.get("ref_t1", sc.get("t1", t0)))
        times = picture_gate.sample_times(
            t0, t1, picture_gate._transitions_for(breakdown, i, t0, t1))
        for tag in TAGS:
            rows.append({"scene": sc, "index": i, "shot": sid, "tag": tag,
                         "time": times[tag], "window": times["window"],
                         "narrow": times.get("narrow", False)})
    return rows


def sample_u(sid: str, rows: list, scene: dict) -> list:
    """Normalised (0..1) u of the three gate samples inside the shot."""
    t0 = float(scene.get("t0") or 0.0)
    t1 = float(scene.get("t1") or t0 + 1e-6)
    times = {r["tag"]: float(r["time"]) for r in rows if r["shot"] == sid}
    span = max(1e-6, t1 - t0)
    return [round(min(1.0, max(0.0, (times[t] - t0) / span)), 6)
            for t in TAGS]


def apply_params(job: dict, params: dict | None, rows: list | None = None) -> dict:
    """Copy `job` with per-shot camera/actor keys merged into its scenes.

    When `rows` is given, the keys are anchored at the gate's own sample times
    ("u") so a key is exact at start/mid/end instead of diluted near the shot
    edge.  Without rows the renderer's default anchors (0, 0.5, 1) apply.
    """
    job = json.loads(json.dumps(job))
    shots = ((params or {}).get("shots") or {})
    for i, sc in enumerate(job.get("scenes") or []):
        sid = str(sc.get("id") or "s%d" % (i + 1))
        entry = shots.get(sid) or {}
        cam_keys = entry.get("camera") or {}
        if cam_keys:
            cam = sc.setdefault("camera", {})
            cam["keys"] = {k: [float(v) for v in val]
                           for k, val in cam_keys.items() if len(val) == 3}
            if rows:
                cam["keys"]["u"] = sample_u(sid, rows, sc)
        actor_keys = entry.get("actors") or {}
        states = sc.setdefault("actor_states", {})
        for aid, move in actor_keys.items():
            st = states.setdefault(aid, {})
            if isinstance(move, (list, tuple)) and len(move) == 3:
                st["keys"] = {"move": [[float(v) for v in p] for p in move]}
                if rows:
                    st["keys"]["u"] = sample_u(sid, rows, sc)
    return job


def build_shots(job: dict, rows: list, outdir: Path) -> list:
    fmt = job.get("format") or {}
    w, h = int(fmt.get("width") or 720), int(fmt.get("height") or 1280)
    outdir.mkdir(parents=True, exist_ok=True)
    shots = []
    for row in rows:
        out = outdir / ("%s_%s.png" % (row["shot"], row["tag"]))
        shots.append({"out": str(out), "time": round(float(row["time"]), 3),
                      "scene": row["scene"], "w": w, "h": h})
        side = out.with_suffix(".json")
        side.write_text(json.dumps({"t": round(float(row["time"]), 3),
                                    "shot": row["shot"], "tag": row["tag"]},
                                   indent=1))
    return shots


def write_manifest(rows: list, outdir: Path, path: Path) -> dict:
    entries = [{"shot": r["shot"], "tag": r["tag"],
                "ref_t": round(float(r["time"]), 3),
                "still": str(outdir / ("%s_%s.png" % (r["shot"], r["tag"])))}
               for r in rows]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"samples": entries, "source": "shot_samples.py"},
                               indent=1))
    return {"samples": entries}


def render(proj: Path, job: dict, rows: list, outdir: Path,
           workers: int = 0, look_hash: str = "") -> int:
    import blender_render
    shots = build_shots(job, rows, outdir)
    if not shots:
        return 0
    return blender_render.render(proj, job, shots, look_hash, stills=True,
                                 workers=workers)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)

    def arg(name, default=None):
        if name in argv:
            i = argv.index(name)
            if i + 1 < len(argv):
                return argv[i + 1]
        return default

    proj = Path(arg("--project", ".")).resolve()
    job = load_json(proj / "scene" / "blender.json")
    if not job:
        print("STEP fail no scene/blender.json")
        return 1
    params = load_json(Path(arg("--params")), None) if arg("--params") else None
    job = apply_params(job, params)
    tags = [t.strip() for t in str(arg("--tags", "start,mid,end")).split(",")
            if t.strip()]
    rows = [r for r in gate_times(proj, job) if r["tag"] in tags]
    want = set(str(x) for x in (arg("--shots") or "").split(",") if x)
    if want:
        rows = [r for r in rows if r["shot"] in want]
    outdir = Path(arg("--outdir") or (proj / "frames" / "shots")).resolve()
    manifest = Path(arg("--manifest") or (proj / "preview" / "gate"
                                          / "samples.json")).resolve()
    workers = int(arg("--workers", "0") or 0)
    rc = render(proj, job, rows, outdir, workers=workers)
    if rc != 0:
        return rc
    missing = [r for r in rows
               if not (outdir / ("%s_%s.png" % (r["shot"], r["tag"]))).is_file()]
    if missing:
        print("STEP fail %d samples missing (first %s/%s)"
              % (len(missing), missing[0]["shot"], missing[0]["tag"]))
        return 1
    write_manifest(rows, outdir, manifest)
    print("STEP ok samples %d %s manifest %s" % (len(rows), outdir, manifest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
