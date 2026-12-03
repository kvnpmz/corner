#!/usr/bin/env python3
"""t83: base-camera + staging re-solve for the 14 shots (two-time gate).

t82 measured that keyed offsets alone (with the mid key pinned at zero) cannot
reach the reference track: 2/14 shots pass.  This module keeps t82's
instrument (targets, descriptor probes, LSQ, measure) and changes what is
solved:

  * the base camera of every shot is re-solved first (position, aim, lens)
    by a measured candidate search at the shot's mid sample;
  * the keyed motion is then solved as a Gauss-Newton step on *all three*
    anchors (start, mid, end), so the mid key is free and the authored
    camera drift over a short shot can be cancelled;
  * staging knobs (blue and red actor translation) join the camera knobs, so
    a reference delta that is actor/scene change is not forced through a pan;
  * every probe is rendered around the *current* keys, so pass 2 measures a
    local Jacobian at the pose it is correcting.

Commands (all paths relative to the repo root):
    python t83_shot_solve.py base    --project P --outdir D --params OUT
    python t83_shot_solve.py probes  --project P --params IN --outdir D --record R
    python t83_shot_solve.py solve   --project P --probe D --record R \
                                     --targets T --params IN --out OUT
    python t83_shot_solve.py samples --project P --params IN --outdir D \
                                     --manifest M [--shots c01,c02]
    python t83_shot_solve.py measure --project P --manifest M --targets T \
                                     --out R
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

import numpy as np  # noqa: E402
import picture_gate as pg  # noqa: E402
import shot_samples as ss  # noqa: E402

import t82_shot_tracks as t82  # noqa: E402

TAGS = ("start", "mid", "end")
CAMS = ("yaw", "pitch", "rad", "lift")
BASE_KEYS = ("az", "az1", "rad", "rad1", "dy", "dy1", "fov", "fov1")

# (name, epsilon, kind, axis).  One epsilon is a moderate pose change; the
# solver works in epsilon-normalised units so the ridge prior is uniform.
KNOBS = (
    ("yaw", 6.0, "cam", 0),
    ("pitch", 4.0, "cam", 0),
    ("rad", 0.08, "cam", 0),
    ("lift", 0.5, "cam", 0),
    ("bx", 0.5, "blue", 0),
    ("by", 0.6, "blue", 1),
    ("bz", 0.4, "blue", 2),
    ("rx", 0.5, "red", 0),
    ("ry", 0.6, "red", 1),
    ("rz", 0.4, "red", 2),
)
EPS = np.array([k[1] for k in KNOBS], dtype=float)
MAX_UNITS = 3.0          # hard bound on any key, in epsilons
MAX_STEP = 2.5           # hard bound on one Gauss-Newton increment
RIDGE = 0.05
BASE_LOSS_MIN = 0.01     # only move a base camera for a real improvement


# --------------------------------------------------------------- plumbing
def load(path, default=None):
    return t82.load(path, default)


def write(path, data):
    t82.write(path, data)


def ref_path(proj):
    return t82.ref_path(proj)


def overlay_for(proj):
    return pg.overlay_mask(Path(proj), ref_path(proj))


def ref_descs(proj):
    """Reference descriptor at every (shot, tag), overlay-masked."""
    tg = {}
    job = ss.load_json(Path(proj) / "scene" / "blender.json")
    rows = ss.gate_times(Path(proj), job, ref_path(proj))
    ref = ref_path(proj)
    overlay = overlay_for(proj)
    by_shot = {}
    for row in rows:
        by_shot.setdefault(row["shot"], {})[row["tag"]] = row
    for sid, tags in by_shot.items():
        tg[sid] = {}
        for tag in TAGS:
            t = float(tags[tag]["time"])
            tg[sid][tag] = {"time": t,
                            "desc": t82.ref_desc(ref, t, overlay)}
    return tg


def merge_base(job, base):
    job = json.loads(json.dumps(job))
    for sc in job.get("scenes") or []:
        sid = str(sc.get("id"))
        patch = (base or {}).get(sid) or {}
        cam = sc.setdefault("camera", {})
        for k in BASE_KEYS:
            if k in patch:
                cam[k] = float(patch[k])
        if "at" in patch:
            cam["at"] = [float(v) for v in patch["at"]]
    return job


def keys_for(params, sid):
    entry = ((params or {}).get("shots") or {}).get(sid) or {}
    cam = {k: [0.0, 0.0, 0.0] for k in CAMS}
    for k, v in (entry.get("camera") or {}).items():
        if k in CAMS and isinstance(v, (list, tuple)) and len(v) == 3:
            cam[k] = [float(x) for x in v]
    actors = {}
    for aid, mv in (entry.get("actors") or {}).items():
        if isinstance(mv, (list, tuple)) and len(mv) == 3:
            actors[aid] = [[float(x) for x in p] for p in mv]
    return cam, actors


def _actor_ids(sc, actors):
    ids = set((sc.get("actor_states") or {}).keys()) | {"blue", "red"}
    ids |= set(actors.keys())
    return sorted(ids)


def scene_with(sc, cam, actors, u, patch=None):
    """Copy `sc` with all keys zeroed and `cam`/`actors` keys installed.

    `u` are the gate sample anchors.  `patch=(tag_index, knob, value)` adds a
    probe offset to one knob at one anchor.
    """
    sc = json.loads(json.dumps(sc))
    ck = sc.setdefault("camera", {})
    keys = ck.setdefault("keys", {})
    for k in CAMS:
        keys[k] = [float(x) for x in cam.get(k, [0, 0, 0])]
    keys["u"] = [float(x) for x in u]
    states = sc.setdefault("actor_states", {})
    ids = _actor_ids(sc, actors)
    moves = {}
    for aid in ids:
        mv = actors.get(aid) or [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        moves[aid] = [list(p) for p in mv]
        st = states.setdefault(aid, {})
        st["keys"] = {"move": [list(p) for p in moves[aid]],
                      "u": [float(x) for x in u]}
    if patch:
        ti, name, value = patch
        hit = [k for k in KNOBS if k[0] == name]
        if not hit:
            raise KeyError(name)
        _n, _e, kind, axis = hit[0]
        if kind == "cam":
            keys[name][ti] = float(value)
        else:
            moves[kind][ti][axis] = float(value)
            states[kind]["keys"]["move"] = [list(p) for p in moves[kind]]
    return sc


def rows_for(proj, job, sid=None):
    rows = ss.gate_times(Path(proj), job, ref_path(proj))
    if sid:
        rows = [r for r in rows if r["shot"] == sid]
    return rows


# ------------------------------------------------------------ base re-solve
def base_variants(sc):
    """Measured candidates around the authored base camera."""
    cam = sc.get("camera") or {}
    az = float(cam.get("az", 1.0))
    az1 = float(cam.get("az1", az))
    rad = float(cam.get("rad", 4.0))
    rad1 = float(cam.get("rad1", rad))
    dy = float(cam.get("dy", 2.0))
    dy1 = float(cam.get("dy1", dy))
    fov = float(cam.get("fov", 39.0))
    fov1 = float(cam.get("fov1", fov))
    at = [float(v) for v in (cam.get("at") or [0, 0.8, 1.2])]
    yield "authored", {}

    def variant(name, daz=0.0, drad=1.0, ddy=0.0, dfov=0.0, dat=None):
        a = [at[0], at[1], at[2]]
        if dat:
            a = [a[i] + dat[i] for i in range(3)]
        return name, {"az": az + daz, "az1": az1 + daz,
                      "rad": rad * drad, "rad1": rad1 * drad,
                      "dy": dy + ddy, "dy1": dy1 + ddy,
                      "fov": fov + dfov, "fov1": fov1 + dfov,
                      "at": a}

    for s in (-1.0, 1.0):
        yield variant("az%+.2f" % (0.15 * s), daz=0.15 * s)
        yield variant("rad%+.0f%%" % (12 * s), drad=1.0 + 0.12 * s)
        yield variant("dy%+.1f" % (0.4 * s), ddy=0.4 * s)
        yield variant("fov%+.0f" % (3 * s), dfov=3.0 * s)
        yield variant("at_z%+.2f" % (0.35 * s), dat=[0, 0, 0.35 * s])
        yield variant("at_y%+.2f" % (0.6 * s), dat=[0, 0.6 * s, 0])
    # aim high at the bunker mouth: the flat-floor failure mode (c03)
    yield variant("aim_up", daz=-0.10, drad=0.72, ddy=0.3, dfov=2.0,
                  dat=[0.0, 1.6, 1.4])
    yield variant("aim_door", daz=-0.05, drad=0.62, ddy=0.2, dfov=1.0,
                  dat=[0.2, 3.0, 1.5])


def base_loss(ssim_val, d, dref):
    """Picture agreement at the mid sample, descriptor mismatch included."""
    return ((1.0 - float(ssim_val))
            + 0.50 * abs(d[0] - dref[0])
            + 0.25 * (abs(d[1] - dref[1]) + abs(d[2] - dref[2])))


def cmd_base(proj, outdir, params_out, workers=0):
    import blender_render
    proj = Path(proj)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    job = ss.load_json(proj / "scene" / "blender.json")
    ref = ref_path(proj)
    overlay = overlay_for(proj)
    tg = ref_descs(proj)
    rows = []
    meta = []
    for sc in job.get("scenes") or []:
        sid = str(sc.get("id"))
        mid = [r for r in rows_for(proj, job, sid) if r["tag"] == "mid"][0]
        u = ss.sample_u(sid, rows_for(proj, job, sid), sc)
        for name, patch in base_variants(sc):
            j2 = merge_base(job, {sid: patch})
            row = next(r for r in rows_for(proj, j2, sid) if r["tag"] == "mid")
            sc2 = scene_with(row["scene"], {}, {}, u)
            out = outdir / ("%s__%s.png" % (sid, name.replace("%", "p")))
            rows.append({"out": str(out), "time": float(mid["time"]),
                         "scene": sc2, "w": 720, "h": 1280})
            meta.append({"shot": sid, "cand": name, "patch": patch,
                         "out": str(out), "time": float(mid["time"])})
    rc = blender_render.render(proj, job, rows, "t83-base", stills=True,
                               workers=workers)
    if rc != 0:
        return rc
    base = {}
    report = {}
    for sc in job.get("scenes") or []:
        sid = str(sc.get("id"))
        t = tg[sid]["mid"]["time"]
        dref = tg[sid]["mid"]["desc"]
        cands = [m for m in meta if m["shot"] == sid]
        scored = []
        for m in cands:
            c = pg.compare(m["out"], ref, t)
            d = t82.gen_desc(m["out"], ref, t, overlay)
            loss = base_loss(c["ssim"], d, dref)
            scored.append({"cand": m["cand"], "patch": m["patch"],
                           "ssim": c["ssim"], "edge": c["edge"],
                           "desc": [round(float(x), 4) for x in d],
                           "loss": round(float(loss), 5)})
        scored.sort(key=lambda x: x["loss"])
        best = scored[0]
        authored = next(x for x in scored if x["cand"] == "authored")
        pick = authored
        if best["cand"] != "authored" and \
                authored["loss"] - best["loss"] >= BASE_LOSS_MIN:
            pick = best
            base[sid] = dict(pick["patch"])
        report[sid] = {"pick": pick["cand"], "loss": pick["loss"],
                       "authored_loss": authored["loss"],
                       "ref_desc": [round(float(x), 4) for x in dref],
                       "candidates": scored}
        print("BASE %s pick=%s loss=%.4f (authored %.4f) ssim=%.3f"
              % (sid, pick["cand"], pick["loss"], authored["loss"],
                 pick["ssim"]))
    params = {"base": base, "shots": {},
              "meta": {"stage": "base", "base_moved": sorted(base)}}
    write(params_out, params)
    write(Path(outdir) / "base_report.json",
          {"min_gain": BASE_LOSS_MIN, "shots": report})
    print("STEP ok base moved=%s" % sorted(base))
    return 0


# ---------------------------------------------------------------- probing
def cmd_probes(proj, params, outdir, record, workers=0, only=""):
    import blender_render
    proj = Path(proj)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    p = load(params, {}) or {}
    job = merge_base(ss.load_json(proj / "scene" / "blender.json"),
                     p.get("base") or {})
    by_shot = {}
    for row in rows_for(proj, job):
        by_shot.setdefault(row["shot"], {})[row["tag"]] = row
    want = set(x for x in str(only).split(",") if x)
    if want:
        by_shot = {k: v for k, v in by_shot.items() if k in want}
    shots, records = [], []
    for sid in sorted(by_shot):
        tags = by_shot[sid]
        u = ss.sample_u(sid, [tags[t] for t in TAGS], tags["start"]["scene"])
        cam, actors = keys_for(p, sid)
        for ti, tag in enumerate(TAGS):
            t = float(tags[tag]["time"])
            out = outdir / ("%s_%s_base.png" % (sid, tag))
            shots.append({"out": str(out), "time": t,
                          "scene": scene_with(tags[tag]["scene"], cam,
                                              actors, u),
                          "w": 720, "h": 1280})
            records.append({"shot": sid, "tag": tag, "probe": "base",
                            "knob": "", "eps": 0.0, "time": t})
            for name, eps, _kind, _axis in KNOBS:
                cur = cam[name][ti] if _kind == "cam" else \
                    actors.get(_kind, [[0, 0, 0]] * 3)[ti][_axis]
                out = outdir / ("%s_%s_%s.png" % (sid, tag, name))
                shots.append({"out": str(out), "time": t,
                              "scene": scene_with(tags[tag]["scene"], cam,
                                                  actors, u,
                                                  (ti, name, cur + eps)),
                              "w": 720, "h": 1280})
                records.append({"shot": sid, "tag": tag, "probe": name,
                                "knob": name, "eps": eps, "time": t})
    rc = blender_render.render(proj, job, shots, "t83-probe", stills=True,
                               workers=workers)
    if rc != 0:
        return rc
    write(record, {"dir": str(outdir), "records": records,
                   "knobs": [[n, e, k, a] for n, e, k, a in KNOBS]})
    print("STEP ok probes %d -> %s" % (len(shots), outdir))
    return 0


def local_jacobians(probe_dir, records, sid, ref, overlay):
    """(d0 by tag, J by tag) at the probed keys, in physical units."""
    d0 = {}
    for tag in TAGS:
        rec = next(r for r in records if r["shot"] == sid and r["tag"] == tag
                   and r["probe"] == "base")
        d0[tag] = t82.gen_desc(Path(probe_dir) / ("%s_%s_base.png" % (sid, tag)),
                               ref, rec["time"], overlay)
    jac = {}
    for tag in TAGS:
        cols = []
        for name, eps, _kind, _axis in KNOBS:
            rec = next(r for r in records if r["shot"] == sid and r["tag"] == tag
                       and r["probe"] == name)
            d1 = t82.gen_desc(Path(probe_dir) / ("%s_%s_%s.png" % (sid, tag, name)),
                              ref, rec["time"], overlay)
            cols.append((d1 - d0[tag]) / float(eps))
        jac[tag] = np.array(cols).T     # 3 x k, physical units
    return d0, jac


def solve_step(d0, jac, refd, cur, lam=RIDGE):
    """One Gauss-Newton step on all three anchors; returns new keys."""
    k = len(KNOBS)
    b1 = np.array(refd["d01"]) - (d0["mid"] - d0["start"])
    b2 = np.array(refd["d12"]) - (d0["end"] - d0["mid"])
    a = np.zeros((6, 3 * k))
    a[0:3, k:2 * k] = jac["mid"] * EPS
    a[0:3, 0:k] = -jac["start"] * EPS
    a[3:6, 2 * k:3 * k] = jac["end"] * EPS
    a[3:6, k:2 * k] = -jac["mid"] * EPS
    b = np.concatenate([b1, b2])
    ata = a.T @ a
    ridge = lam * max(1e-12, float(np.trace(ata)) / max(1, 3 * k))
    y = np.linalg.solve(ata + ridge * np.eye(3 * k), a.T @ b)
    y = np.clip(y, -MAX_STEP, MAX_STEP)
    step = y.reshape(3, k) * EPS[None, :]
    cam = {kk: [float(v) for v in cur[0][kk]] for kk in CAMS}
    actors = {aid: [[float(x) for x in p] for p in mv]
              for aid, mv in cur[1].items()}
    for i, (name, _e, kind, axis) in enumerate(KNOBS):
        for ti in range(3):
            v = cur[0][name][ti] if kind == "cam" else \
                actors.get(kind, [[0, 0, 0]] * 3)[ti][axis]
            v = v + float(step[ti, i])
            lim = MAX_UNITS * _e
            v = max(-lim, min(lim, v))
            if kind == "cam":
                cam[name][ti] = v
            else:
                mv = actors.setdefault(kind, [[0, 0, 0], [0, 0, 0], [0, 0, 0]])
                mv[ti][axis] = v
    return cam, actors


def params_with(p, sid, cam, actors):
    p = json.loads(json.dumps(p or {}))
    p.setdefault("shots", {})[sid] = {"camera": cam, "actors": actors}
    return p


def cmd_solve(proj, probe, record, targets, params, out):
    probe = Path(probe)
    recs = []
    for part in str(record).split(","):
        if part:
            recs.extend((load(part) or {}).get("records") or [])
    rec = {"records": recs}
    tg = load(targets)
    ref = ref_path(proj)
    overlay = overlay_for(proj)
    p = load(params, {}) or {}
    shots = {}
    for sid in sorted(tg["shots"]):
        cam, actors = keys_for(p, sid)
        d0, jac = local_jacobians(probe, rec["records"], sid, ref, overlay)
        refd = tg["shots"][sid]
        cam, actors = solve_step(d0, jac, refd, (cam, actors))
        p2 = params_with(p, sid, cam, actors)
        shots[sid] = p2["shots"][sid]
        print("SOLVE %s d01 ref=%s keys yaw=%s rad=%s"
              % (sid, refd["d01"],
                 [round(v, 2) for v in cam["yaw"]],
                 [round(v, 3) for v in cam["rad"]]))
    out_p = json.loads(json.dumps(p))
    out_p["shots"] = shots
    out_p.setdefault("meta", {})["stage"] = "solve"
    write(out, out_p)
    print("STEP ok solve -> %s" % out)
    return 0


# --------------------------------------------------------------- sampling
def cmd_samples(proj, params, outdir, manifest, shots="", workers=0):
    proj = Path(proj)
    outdir = Path(outdir).resolve()
    p = load(params, {}) or {}
    job = merge_base(ss.load_json(proj / "scene" / "blender.json"),
                     p.get("base") or {})
    rows = rows_for(proj, job)
    job = apply_keys(job, p, rows)
    rows = rows_for(proj, job)
    want = set(x for x in str(shots).split(",") if x)
    if want:
        rows = [r for r in rows if r["shot"] in want]
    rc = ss.render(proj, job, rows, Path(outdir), workers=workers)
    if rc != 0:
        return rc
    ss.write_manifest(rows, Path(outdir), Path(manifest))
    print("STEP ok samples %d -> %s" % (len(rows), outdir))
    return 0


def apply_keys(job, params, rows):
    job = json.loads(json.dumps(job))
    shots = (params or {}).get("shots") or {}
    by_shot = {}
    for r in rows:
        by_shot.setdefault(r["shot"], {})[r["tag"]] = r
    for sc in job.get("scenes") or []:
        sid = str(sc.get("id"))
        if sid not in by_shot:
            continue
        cam, actors = keys_for(params, sid)
        u = ss.sample_u(sid, [by_shot[sid][t] for t in TAGS], sc)
        edited = scene_with(sc, cam, actors, u)
        sc.clear()
        sc.update(edited)
    return job


# --------------------------------------------------------------- measuring
def cmd_measure(proj, manifest, targets, out, label=""):
    ref = ref_path(proj)
    overlay = overlay_for(proj)
    tg = load(targets)
    man = load(manifest)
    entries = (man.get("samples") or []) if isinstance(man, dict) else man
    by_shot = {}
    for e in entries:
        by_shot.setdefault(e["shot"], {})[e["tag"]] = e
    shots, passing = {}, []
    for sid, tags in sorted(by_shot.items()):
        d = {tag: t82.gen_desc(tags[tag]["still"], ref,
                               float(tags[tag]["ref_t"]), overlay)
             for tag in TAGS}
        d01 = [float(d["mid"][k] - d["start"][k]) for k in range(3)]
        d12 = [float(d["end"][k] - d["mid"][k]) for k in range(3)]
        refd = tg["shots"][sid]
        checks, detail = [], []
        for interval, got in (("d01", d01), ("d12", d12)):
            for k, name in enumerate(("coverage", "cx", "cy")):
                tol = pg.TWO_TIME_TOL[k]
                a, b = got[k], float(refd[interval][k])
                ok = ((abs(a) <= tol and abs(b) <= tol)
                      or (a > tol and b > tol) or (a < -tol and b < -tol))
                checks.append(bool(ok))
                detail.append({"interval": interval, "metric": name,
                               "gen": round(a, 4), "ref": round(b, 4),
                               "ok": bool(ok)})
        rows = []
        for tag in TAGS:
            c = pg.compare(tags[tag]["still"], ref, float(tags[tag]["ref_t"]))
            rows.append({"tag": tag, "ref_t": tags[tag]["ref_t"],
                         "ssim": c.get("ssim"), "edge": c.get("edge")})
        score = sum(checks) / 6.0
        if score >= pg.T_TWO_TIME:
            passing.append(sid)
        shots[sid] = {"score": score, "hits": int(sum(checks)), "checks": 6,
                      "d_d01": [round(v, 4) for v in d01],
                      "d_d12": [round(v, 4) for v in d12],
                      "ref_d01": refd["d01"], "ref_d12": refd["d12"],
                      "detail": detail, "samples": rows}
        print("MEASURE %s score=%.3f (%d/6) d01=%s d12=%s"
              % (sid, score, int(sum(checks)), shots[sid]["d_d01"],
                 shots[sid]["d_d12"]))
    data = {"label": label, "threshold": pg.T_TWO_TIME,
            "tolerance": list(pg.TWO_TIME_TOL),
            "passing": passing, "shots": shots}
    write(out, data)
    print("STEP ok measure %d/%d shots pass" % (len(passing), len(shots)))
    return data


# ------------------------------------------------------------------- main
def arg(argv, name, default=None):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return default


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv else ""
    proj = arg(argv, "--project", ".")
    workers = int(arg(argv, "--workers", "0") or 0)
    if cmd == "base":
        return cmd_base(proj, arg(argv, "--outdir"), arg(argv, "--params"),
                        workers)
    if cmd == "probes":
        return cmd_probes(proj, arg(argv, "--params"),
                          arg(argv, "--outdir"), arg(argv, "--record"),
                          workers, arg(argv, "--shots", ""))
    if cmd == "solve":
        return cmd_solve(proj, arg(argv, "--probe"), arg(argv, "--record"),
                         arg(argv, "--targets"), arg(argv, "--params"),
                         arg(argv, "--out"))
    if cmd == "samples":
        return cmd_samples(proj, arg(argv, "--params"),
                           arg(argv, "--outdir"), arg(argv, "--manifest"),
                           arg(argv, "--shots", ""), workers)
    if cmd == "measure":
        cmd_measure(proj, arg(argv, "--manifest"),
                    arg(argv, "--targets"), arg(argv, "--out"),
                    arg(argv, "--label", ""))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
