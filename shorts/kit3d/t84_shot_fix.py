#!/usr/bin/env python3
"""t84: pass-3+ correction of the nine short shots under the frozen gate.

t83 solved the shots against the raw reference deltas (LSQ over all six
checks).  Pass 2 (t84) reproduced 5/14.  Six of the nine misses are one
tolerance step (one side inside the 0.01/0.02 band, the other just outside),
and c08/c10 overshoot because their keys saturate while the generated
descriptor moves 0.34 where the reference moves 0.07.

The gate accepts a check when the two deltas have the same sign and both are
outside tolerance, *or* both are inside it.  So the honest target is not the
raw reference delta but the nearest delta that satisfies that rule:

    |ref| >  tol : target = 1.3 * ref      (same sign, with margin)
    |ref| <= tol : target = 0              (both inside the band)

This module keeps t83's instrument (targets, probe Jacobians, keys, clamp)
and changes only the objective:

  * ``targets`` rewrites ref_targets.json into those safe targets;
  * ``solve`` weights the checks that currently fail, bounds one step in
    epsilons, and can raise/lower the key clamp;
  * ``search`` is a measured per-shot ladder: it renders real stills for one
    knob at one anchor and keeps a move only when it raises the gate hits.

Commands (paths relative to the repo root):
    python t84_shot_fix.py targets --targets T --out S
    python t84_shot_fix.py solve --probe D --record R --targets S \\
                                 --params IN --out OUT [--lam L] \\
                                 [--max-units U] [--max-step M] [--shots ids]
    python t84_shot_fix.py search --project P --params IN --out OUT \\
                                  --manifest M [--shots ids] [--ladder D]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import picture_gate as pg  # noqa: E402
import shot_samples as ss  # noqa: E402

import t82_shot_tracks as t82  # noqa: E402
import t83_shot_solve as t83  # noqa: E402

TOL = tuple(float(v) for v in pg.TWO_TIME_TOL)
MARGIN = 1.3


def load(path, default=None):
    return t82.load(path, default)


def write(path, data):
    t82.write(path, data)


def safe_targets(tg, margin=MARGIN):
    """Reference deltas rewritten to the nearest gate-satisfying delta."""
    out = json.loads(json.dumps(tg))
    for sid, shot in (out.get("shots") or {}).items():
        for iv in ("d01", "d12"):
            vals = []
            for k, ref in enumerate(shot[iv]):
                ref = float(ref)
                vals.append(round(ref * margin if abs(ref) > TOL[k] else 0.0, 4))
            shot[iv] = vals
        shot["raw"] = {"d01": tg["shots"][sid]["d01"],
                       "d12": tg["shots"][sid]["d12"]}
    out["safe_of"] = "ref_targets + gate tolerance"
    out["margin"] = margin
    return out


def check_ok(gen, ref, k):
    tol = TOL[k]
    return ((abs(gen) <= tol and abs(ref) <= tol)
            or (gen > tol and ref > tol) or (gen < -tol and ref < -tol))


def hits_of(d01, d12, refd):
    n = 0
    for iv, got in (("d01", d01), ("d12", d12)):
        for k in range(3):
            n += int(check_ok(float(got[k]), float(refd[iv][k]), k))
    return n


def solve_weighted(d0, jac, refd, cur, lam=0.02, max_step=2.0):
    """One weighted Gauss-Newton step on all three anchors.

    Rows whose current delta already passes get weight 0.35, failing rows 1.0,
    so the step does not trade a passing check for a failing one.
    """
    k = len(t83.KNOBS)
    b1 = np.array(refd["d01"]) - (d0["mid"] - d0["start"])
    b2 = np.array(refd["d12"]) - (d0["end"] - d0["mid"])
    a = np.zeros((6, 3 * k))
    a[0:3, k:2 * k] = jac["mid"] * t83.EPS
    a[0:3, 0:k] = -jac["start"] * t83.EPS
    a[3:6, 2 * k:3 * k] = jac["end"] * t83.EPS
    a[3:6, k:2 * k] = -(jac["mid"] * t83.EPS)
    b = np.concatenate([b1, b2])
    cur1 = d0["mid"] - d0["start"]
    cur2 = d0["end"] - d0["mid"]
    w = np.array([1.0 if not check_ok(float(cur1[i]), float(refd["d01"][i]), i)
                  else 0.35 for i in range(3)]
                 + [1.0 if not check_ok(float(cur2[i]), float(refd["d12"][i]), i)
                    else 0.35 for i in range(3)])
    aw = a * w[:, None]
    bw = b * w
    ata = a.T @ aw
    ridge = lam * max(1e-12, float(np.trace(ata)) / max(1, 3 * k))
    y = np.linalg.solve(ata + ridge * np.eye(3 * k), a.T @ bw)
    y = np.clip(y, -max_step, max_step)
    step = y.reshape(3, k) * t83.EPS[None, :]
    cam = {kk: [float(v) for v in cur[0][kk]] for kk in t83.CAMS}
    actors = {aid: [[float(x) for x in p] for p in mv]
              for aid, mv in cur[1].items()}
    for i, (name, eps, kind, axis) in enumerate(t83.KNOBS):
        for ti in range(3):
            v = cur[0][name][ti] if kind == "cam" else \
                actors.get(kind, [[0, 0, 0]] * 3)[ti][axis]
            v = v + float(step[ti, i])
            lim = t83.MAX_UNITS * eps
            v = max(-lim, min(lim, v))
            if kind == "cam":
                cam[name][ti] = v
            else:
                mv = actors.setdefault(kind, [[0, 0, 0], [0, 0, 0], [0, 0, 0]])
                mv[ti][axis] = v
    return cam, actors


def cmd_targets(targets, out, margin=MARGIN):
    tg = load(targets)
    data = safe_targets(tg, margin)
    write(out, data)
    print("STEP ok safe targets -> %s (%d shots)" % (out, len(data["shots"])))
    return 0


def cmd_solve(proj, probe, record, targets, params, out, lam, max_units,
              max_step, shots=""):
    probe = Path(probe)
    recs = []
    for part in str(record).split(","):
        if part:
            recs.extend((load(part) or {}).get("records") or [])
    tg = load(targets)
    ref = t83.ref_path(proj)
    overlay = t83.overlay_for(proj)
    p = load(params, {}) or {}
    want = set(x for x in str(shots).split(",") if x)
    t83.MAX_UNITS = float(max_units)
    result = {}
    for sid in sorted(tg["shots"]):
        if want and sid not in want:
            continue
        cam, actors = t83.keys_for(p, sid)
        d0, jac = t83.local_jacobians(probe, recs, sid, ref, overlay)
        raw = tg["shots"][sid]
        cam, actors = solve_weighted(d0, jac, raw, (cam, actors),
                                     lam=lam, max_step=max_step)
        p2 = t83.params_with(p, sid, cam, actors)
        result[sid] = p2["shots"][sid]
        cur1 = d0["mid"] - d0["start"]
        cur2 = d0["end"] - d0["mid"]
        print("SOLVE %s before %d/6 -> keys yaw=%s rad=%s blue=%s"
              % (sid, hits_of(cur1, cur2, raw),
                 [round(v, 2) for v in cam["yaw"]],
                 [round(v, 3) for v in cam["rad"]],
                 [[round(x, 2) for x in q] for q in actors.get("blue", [])]))
    out_p = json.loads(json.dumps(p))
    out_p.setdefault("shots", {}).update(result)
    out_p.setdefault("meta", {})["stage"] = "t84-solve"
    write(out, out_p)
    print("STEP ok solve %d shots -> %s" % (len(result), out))
    return 0


# ------------------------------------------------------------ measured search
def shot_context(proj, params, sid):
    """Job, gate u, current keys and the three gate rows for one shot."""
    proj = Path(proj)
    job = t83.merge_base(ss.load_json(proj / "scene" / "blender.json"),
                         (params or {}).get("base") or {})
    rows = [r for r in ss.gate_times(proj, job, t83.ref_path(proj))
            if r["shot"] == sid]
    by_tag = {r["tag"]: r for r in rows}
    u = ss.sample_u(sid, [by_tag[t] for t in t83.TAGS], by_tag["start"]["scene"])
    cam, actors = t83.keys_for(params, sid)
    return job, u, cam, actors, by_tag


def current_keys(cam, actors, ti, name):
    hit = [k for k in t83.KNOBS if k[0] == name][0]
    _n, _eps, kind, axis = hit
    if kind == "cam":
        return float(cam[name][ti])
    return float((actors.get(kind) or [[0, 0, 0]] * 3)[ti][axis])


def render_frames(proj, job, items, outdir, workers):
    import blender_render
    outdir.mkdir(parents=True, exist_ok=True)
    shots = [{"out": str(outdir / (it["name"] + ".png")),
              "time": round(float(it["time"]), 3), "scene": it["scene"],
              "w": 720, "h": 1280} for it in items]
    return blender_render.render(proj, job, shots, "t84-search", stills=True,
                                 workers=workers)


def desc_of(path, ref, t, overlay):
    return np.array(t82.gen_desc(path, ref, t, overlay), dtype=float)


def weighted_dist(got, target, weights):
    return float(np.sum((np.asarray(got) - np.asarray(target)) ** 2
                        * np.asarray(weights) ** 2))


def cmd_search(proj, params, out, targets, outdir, shots, rounds, ladder,
               anchors, workers=0):
    proj = Path(proj)
    p = load(params) or {}
    tg = load(targets)
    safe = safe_targets(tg)["shots"]
    ref = t83.ref_path(proj)
    overlay = t83.overlay_for(proj)
    weights = [1.0 / t for t in TOL]
    ladder = [float(x) for x in str(ladder).split(",") if x]
    want_anchors = set(x for x in str(anchors).split(",") if x)
    report, updated = {}, {}
    for sid in [s.strip() for s in str(shots).split(",") if s.strip()]:
        job, u, cam, actors, rows = shot_context(proj, p, sid)
        raw = tg["shots"][sid]
        st = safe[sid]
        times = {tag: float(rows[tag]["time"]) for tag in t83.TAGS}
        odir = Path(outdir) / sid
        descs = {}
        # baseline frames
        items = [{"name": "base_" + tag,
                  "time": times[tag],
                  "scene": t83.scene_with(rows[tag]["scene"], cam, actors, u)}
                 for tag in t83.TAGS]
        rc = render_frames(proj, job, items, odir, workers)
        if rc != 0:
            return rc
        for tag in t83.TAGS:
            descs[tag] = desc_of(odir / ("base_" + tag + ".png"), ref,
                                 times[tag], overlay)
        mid = descs["mid"]
        tgt = {"start": mid - np.array(st["d01"]),
               "end": mid + np.array(st["d12"])}
        need = []
        for anch in ("start", "end"):
            iv = "d01" if anch == "start" else "d12"
            gen = descs[anch] - mid
            if any(not check_ok(float(gen[i]), float(raw[iv][i]), i)
                   for i in range(3)):
                need.append(anch)
        need = [a for a in need if (not want_anchors or a in want_anchors)]

        def score(dd):
            d01 = dd["mid"] - dd["start"]
            d12 = dd["end"] - dd["mid"]
            h = hits_of(d01, d12, raw)
            dist = (weighted_dist(dd["start"], tgt["start"], weights)
                    + weighted_dist(dd["end"], tgt["end"], weights))
            return h, -dist

        best = score(descs)
        print("SEARCH %s start hits=%d/6 need=%s" % (sid, best[0], need))
        history = [{"round": 0, "hits": best[0],
                    "desc": {k: [round(float(x), 3) for x in v]
                             for k, v in descs.items()}}]
        for rnd in range(1, int(rounds) + 1):
            if not need or best[0] >= 6:
                break
            items, meta = [], []
            for ti, tag in enumerate(t83.TAGS):
                if tag not in need:
                    continue
                for name, eps, _kind, _axis in t83.KNOBS:
                    cur = current_keys(cam, actors, ti, name)
                    for mult in ladder:
                        for sign in (1.0, -1.0):
                            val = cur + sign * mult * eps
                            lim = 4.0 * eps
                            if abs(val) > lim:
                                continue
                            nm = "%s_%s_%s%.1f" % (tag, name,
                                                   "p" if sign > 0 else "m",
                                                   mult)
                            items.append({
                                "name": nm, "time": times[tag],
                                "scene": t83.scene_with(rows[tag]["scene"],
                                                        cam, actors, u,
                                                        (ti, name, val))})
                            meta.append((tag, name, val, nm))
            rc = render_frames(proj, job, items, odir, workers)
            if rc != 0:
                return rc
            picks = []
            for tag, name, val, nm in meta:
                d = dict(descs)
                d[tag] = desc_of(odir / (nm + ".png"), ref, times[tag],
                                 overlay)
                picks.append((score(d), tag, name, val, nm, d))
            picks.sort(key=lambda x: (x[0][0], x[0][1]), reverse=True)
            sc, tag, name, val, nm, d = picks[0]
            if sc[0] <= best[0] and sc[1] <= best[1] + 1e-9:
                print("SEARCH %s round %d no gain (best %s %s=%.3f)"
                      % (sid, rnd, sc[0], name, val))
                history.append({"round": rnd, "gain": False,
                                "top": [[p[0][0], p[1], p[2], round(p[3], 4)]
                                        for p in picks[:5]]})
                break
            ti = t83.TAGS.index(tag)
            hit = [k for k in t83.KNOBS if k[0] == name][0]
            _n, _e, kind, axis = hit
            if kind == "cam":
                cam[name][ti] = float(val)
            else:
                mv = actors.setdefault(kind, [[0, 0, 0], [0, 0, 0], [0, 0, 0]])
                mv[ti][axis] = float(val)
            descs = d
            best = sc
            history.append({"round": rnd, "gain": True, "tag": tag,
                            "knob": name, "value": round(float(val), 4),
                            "hits": sc[0],
                            "desc": {k: [round(float(x), 3) for x in v]
                                     for k, v in d.items()}})
            print("SEARCH %s round %d take %s %s=%.3f -> %d/6"
                  % (sid, rnd, tag, name, val, sc[0]))
        updated[sid] = {"camera": cam, "actors": actors}
        report[sid] = {"hits": best[0], "need": need, "history": history,
                       "raw": {"d01": raw["d01"], "d12": raw["d12"]},
                       "safe": {"d01": st["d01"], "d12": st["d12"]}}
    out_p = json.loads(json.dumps(p))
    out_p.setdefault("shots", {}).update(updated)
    out_p.setdefault("meta", {})["stage"] = "t84-search"
    write(out, out_p)
    write(Path(outdir) / "search_report.json",
          {"shots": report, "ladder": ladder, "rounds": rounds})
    print("STEP ok search -> %s (%d shots)" % (out, len(updated)))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv else ""
    a = lambda n, d=None: (argv[argv.index(n) + 1]          # noqa: E731
                           if n in argv and argv.index(n) + 1 < len(argv)
                           else d)
    if cmd == "targets":
        return cmd_targets(a("--targets"), a("--out"),
                           float(a("--margin", MARGIN)))
    if cmd == "solve":
        return cmd_solve(a("--project", "."), a("--probe"), a("--record"),
                         a("--targets"), a("--params"), a("--out"),
                         float(a("--lam", 0.02)), float(a("--max-units", 3.0)),
                         float(a("--max-step", 2.0)), a("--shots", ""))
    if cmd == "search":
        return cmd_search(a("--project", "."), a("--params"), a("--out"),
                          a("--targets"), a("--outdir"), a("--shots"),
                          int(a("--rounds", 3)), a("--ladder", "1,2"),
                          a("--anchors", ""), int(a("--workers", "0") or 0))
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
