"""Performance and camera for the shot (numpy). Writes:

  build/char/seated_down.npz, seated_turn.npz   hi + lo parts at the two lighting keys
  build/char/anim.npz                            per-frame low-poly vertices (body, eyes, cloth)
  build/char/anim.json                           per-frame texture blend between the two bakes
  build/char/camera.json                         per-frame camera, lens and focus

He looks down into his mug, then turns his face into the low sun at the window, blinks,
and lets a small smile settle while the camera eases in and drifts toward the light.
"""
import json
import math
from pathlib import Path

import numpy as np

import character as C
import mh

FPS = 30
N = 150
OUT = C.BUILD

BASE = dict(C.POSES["seated"])
DOWN = {
    "neck01": (4, 2, 0), "neck02": (4, 0, 0), "head": (16, 4, 0),
    "eye.L": (10, 0, 0), "eye.R": (10, 0, 0),
}
TURN = {
    "neck01": (-4, -12, 0), "neck02": (-2, -6, 0), "head": (-4, -20, 3),
    "eye.L": (-2, -10, 0), "eye.R": (-2, -10, 0),
}


def smoother(t):
    t = np.clip(t, 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


def lerp_angles(a, b, t):
    keys = set(a) | set(b)
    out = {}
    for k in keys:
        va = np.array(a.get(k, (0, 0, 0)), float)
        vb = np.array(b.get(k, (0, 0, 0)), float)
        out[k] = tuple(va + (vb - va) * t)
    return out


def merged(extra):
    out = dict(BASE)
    out.update(extra)
    return out


def timeline():
    t = np.arange(N) / FPS
    turn = smoother((t - 1.15) / 1.30)
    eyes = smoother((t - 1.02) / 0.75)
    blink = np.zeros(N)
    for start in (0.55, 2.86):
        f0 = int(start * FPS)
        for i, w in enumerate((0.45, 1.0, 1.0, 0.7, 0.35, 0.12)):
            if f0 + i < N:
                blink[f0 + i] = max(blink[f0 + i], w)
    smile = smoother((t - 2.95) / 1.1) * 0.85
    squint = smoother((t - 2.4) / 0.9) * 0.5
    breathe = np.sin(2 * math.pi * t / 3.6)
    return t, turn, eyes, blink, smile, squint, breathe


def pose_at(i, tl):
    t, turn, eyes, blink, smile, squint, breathe = tl
    head = lerp_angles({k: v for k, v in DOWN.items() if not k.startswith("eye")},
                       {k: v for k, v in TURN.items() if not k.startswith("eye")}, turn[i])
    gaze = lerp_angles({k: v for k, v in DOWN.items() if k.startswith("eye")},
                       {k: v for k, v in TURN.items() if k.startswith("eye")}, eyes[i])
    ang = merged({**head, **gaze})
    b = breathe[i]
    for k, amt in (("spine03", 0.5), ("spine04", 0.4)):
        x, y, z = ang.get(k, (0, 0, 0))
        ang[k] = (x - amt * b, y, z)
    for k, s in (("clavicle.L", 1), ("clavicle.R", -1)):
        x, y, z = ang.get(k, (0, 0, 0))
        ang[k] = (x, y, z + s * 0.5 * b)
    expr = {"blink": blink[i], "smile": smile[i], "squint": squint[i] * (1 - blink[i])}
    return ang, expr


def camera(tl, heads):
    t = tl[0]
    s = smoother(t / t[-1] * 0.92 + 0.04)
    a_loc, b_loc = np.array([0.56, -1.52, 0.86]), np.array([0.27, -1.20, 0.83])
    a_tgt, b_tgt = np.array([-0.05, -0.12, 0.69]), np.array([-0.10, -0.10, 0.73])
    a_lens, b_lens = 43.0, 47.0
    frames = []
    for i in range(N):
        loc = a_loc + (b_loc - a_loc) * s[i]
        tgt = a_tgt + (b_tgt - a_tgt) * s[i]
        lens = a_lens + (b_lens - a_lens) * s[i]
        focus = float(np.linalg.norm(heads[i] - loc))
        frames.append({"loc": loc.tolist(), "target": tgt.tolist(), "lens": lens, "focus": focus, "fstop": 2.2})
    start = frames[0]
    return {"start": {"loc": start["loc"], "target": start["target"], "lens": start["lens"]}, "frames": frames}


def main():
    ch = C.Character()
    tl = timeline()
    for name, extra in (("down", {**DOWN}), ("turn", {**TURN})):
        parts = ch.build(merged(extra))
        C.save(f"seated_{name}", parts, {"textures": ch.textures()})
    ref = np.load(OUT / "seated_down.npz")
    body, eyes, cloth, heads = [], [], [], []
    for i in range(N):
        ang, expr = pose_at(i, tl)
        parts = ch.build(ang, expr)
        body.append(parts["body_lo"]["pos"])
        eyes.append(parts["eyes_lo"]["pos"])
        cloth.append(parts["cloth_hi"]["pos"])
        hp = ch.rig.hp["head"]
        heads.append(mh.to_blender(hp + np.array([0, 0.9, 0.9])))
        assert len(parts["body_lo"]["pos"]) == len(ref["body_lo.pos"])
    np.savez_compressed(OUT / "anim.npz", body=np.array(body), eyes=np.array(eyes), cloth=np.array(cloth))
    (OUT / "anim.json").write_text(json.dumps({"fps": FPS, "frames": N, "blend": tl[1].tolist()}))
    (OUT / "camera.json").write_text(json.dumps(camera(tl, heads)))
    print("frames", N)


if __name__ == "__main__":
    main()
