"""Build the test character from CC0 MakeHuman parts.

Two versions share every UV layout:
  hi  full base mesh, high-poly eyes, full clothes, dense hair shell  (lighting is baked here)
  lo  male1591 proxy, low-poly eyes, decimated clothes, coarse shell  (what the camera sees)
Because the layouts match, a texture baked on hi drops straight onto lo.

usage: python character.py POSE [extra pose json]
writes build/char/POSE.npz
"""
import collections
import json
import sys
from pathlib import Path

import numpy as np

import mh

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build" / "char"

SHAPE = {
    "macrodetails/universal-male-young-averagemuscle-averageweight": 0.75,
    "macrodetails/universal-male-young-maxmuscle-averageweight": 0.25,
    "macrodetails/caucasian-male-young": 0.65,
    "macrodetails/caucasian-male-old": 0.35,
    "head/head-square": 0.35,
    "head/head-age-incr": 0.15,
    "chin/chin-width-incr": 0.3,
    "chin/chin-prominent-incr": 0.2,
    "cheek/l-cheek-bones-incr": 0.3,
    "cheek/r-cheek-bones-incr": 0.3,
    "eyebrows/eyebrows-trans-down": 0.35,
    "nose/nose-hump-incr": 0.25,
    "nose/nose-scale-horiz-incr": 0.12,
    "mouth/mouth-lowerlip-volume-incr": 0.25,
    "mouth/mouth-scale-horiz-incr": 0.1,
    "neck/neck-scale-horiz-incr": 0.4,
    "neck/neck-scale-depth-incr": 0.2,
}

LOWPOLY = mh.ASSETS / "proxymeshes/male1591/male1591.proxy"
EYES_HI = mh.MH / "eyes/high-poly/high-poly.mhclo"
EYES_LO = mh.ASSETS / "eyes/low-poly/low-poly.mhclo"
BROW = mh.ASSETS / "eyebrows/eyebrow012/eyebrow012.mhclo"
LASH = mh.ASSETS / "eyelashes/eyelashes02/eyelashes02.mhclo"
CLOTH = mh.ASSETS / "clothes/male_casualsuit02/male_casualsuit02.mhclo"

EXPRESSIONS = {
    "blink": {"expression/units/caucasian/eye-left-closure": 1.0,
              "expression/units/caucasian/eye-right-closure": 1.0},
    "smile": {"expression/units/caucasian/mouth-corner-puller": 0.55,
              "expression/units/caucasian/mouth-upward-retraction": 0.15},
    "brow_up": {"expression/units/caucasian/eyebrows-left-inner-up": 0.5,
                "expression/units/caucasian/eyebrows-right-inner-up": 0.5,
                "expression/units/caucasian/eyebrows-left-up": 0.25,
                "expression/units/caucasian/eyebrows-right-up": 0.25},
    "squint": {"expression/units/caucasian/eye-left-slit": 0.35,
               "expression/units/caucasian/eye-right-slit": 0.35},
}


def curl(side, deg, thumb=None):
    out = {f"finger{i}-{j}.{side}": (deg, 0, 0) for i in range(2, 6) for j in (1, 2, 3)}
    if thumb is not None:
        out.update({f"finger1-{j}.{side}": thumb for j in (2, 3)})
    return out


POSES = {
    "rest": {},
    "seated": {
        "upperleg01.L": (-88, 0, -4), "upperleg01.R": (-88, 0, 4),
        "lowerleg01.L": (86, 0, 0), "lowerleg01.R": (86, 0, 0),
        "spine04": (4, 0, 0), "spine03": (5, 0, 0), "spine02": (3, 0, 0),
        "neck01": (-2, 0, 0), "head": (8, 0, 0),
        "upperarm01.L": (-12, -32, -24), "lowerarm01.L": (-20, -33, 0),
        "upperarm01.R": (-12, 32, 24), "lowerarm01.R": (-20, 33, 0),
        **curl("L", 30), **curl("R", 30),
    },
    "bust": {
        "upperarm01.L": (4, 0, -40), "upperarm01.R": (4, 0, 40),
        "lowerarm01.L": (-12, 0, 0), "lowerarm01.R": (-12, 0, 0),
        **curl("L", 20), **curl("R", 20),
    },
}


def shaped():
    v, vt, fv, ft = mh.load_base()
    return mh.apply_targets(v, SHAPE), vt, fv, ft


class Character:
    def __init__(self):
        v0, vt, fv_all, ft_all = mh.load_obj(mh.MH / "3dobjs/base.obj")
        self.rest = mh.apply_targets(v0, SHAPE)
        self.vt = vt
        self.fv = np.array(fv_all["body"])
        self.ft = np.array(ft_all["body"])
        self.n = len(self.rest)
        eye = np.unique(np.array(fv_all["helper-l-eye"]).ravel())
        self.eye_l = self.rest[eye].mean(0)
        eye = np.unique(np.array(fv_all["helper-r-eye"]).ravel())
        self.eye_r = self.rest[eye].mean(0)
        self.lo = mh.Proxy(LOWPOLY)
        self.eyes_hi = mh.Proxy(EYES_HI)
        self.eyes_lo = mh.Proxy(EYES_LO)
        self.cloth = mh.Proxy(CLOTH)
        self.brow = mh.Proxy(BROW)
        self.lash = mh.Proxy(LASH)
        self.rig = mh.Rig(self.rest)
        self.morphs = {k: mh.morph(self.n, d) for k, d in EXPRESSIONS.items()}
        self._hair_fields()

    # Painted regions as smooth per-vertex fields on the rest mesh (MakeHuman decimetres).
    def _hair_fields(self):
        p = self.rest
        ey = (self.eye_l[1] + self.eye_r[1]) / 2
        ez = (self.eye_l[2] + self.eye_r[2]) / 2
        self.ey, self.ez = ey, ez
        cz = ez - 0.75
        th = np.arctan2(p[:, 0], p[:, 2] - cz)
        a = np.abs(th)
        front = ey + 0.66
        side = ey + 0.20
        back = ey - 0.78
        line = np.where(a < 1.15, front + (side - front) * np.clip((a - 0.30) / 0.85, 0, 1) ** 1.2,
                        side + (back - side) * np.clip((a - 1.15) / 1.30, 0, 1) ** 0.8)
        line = line + 0.10 * np.exp(-((th - 0.55) / 0.22) ** 2)
        burn = np.exp(-((a - 1.24) / 0.09) ** 2)
        line = line - 0.42 * burn
        ear = np.exp(-((a - 1.60) / 0.22) ** 2) * np.exp(-((p[:, 1] - (ey - 0.10)) / 0.40) ** 2)
        line = line + 0.50 * ear
        h = p[:, 1] - line
        self.hair_h = h
        self.hair_w = np.clip(h / 0.06 + 0.5, 0, 1) * (p[:, 1] > ey - 1.2) * (np.abs(p[:, 0]) < 1.3)
        top = np.clip((p[:, 1] - (ey + 0.1)) / 0.9, 0, 1)
        # A full, chunky mass (in dm): about 1 cm over the temples rising to 4 cm on the crown,
        # with a lift at the front; on the low-poly head it turns into a faceted silhouette.
        thick = 0.10 + 0.30 * top ** 1.3
        thick += 0.12 * np.exp(-((th + 0.35) / 0.45) ** 2) * top
        thick *= 1 - 0.45 * np.clip((a - 1.0) / 0.6, 0, 1) * (1 - top)
        rise = np.clip(h / 0.12, 0, 1)
        self.hair_t = thick * rise ** 0.7 * (p[:, 1] > ey - 1.2)
        mouth_y = 7.385
        self.mouth_y = mouth_y
        ax = np.abs(p[:, 0])
        cheek = 7.52 + 0.26 * np.clip((ax - 0.30) / 0.55, 0, 1) + 0.14 * np.clip((ax - 0.78) / 0.18, 0, 1)
        up = np.clip((cheek - p[:, 1]) / 0.12, 0, 1)
        neck = np.clip((p[:, 1] - 6.55) / 0.25, 0, 1)
        fwd = np.clip((p[:, 2] - 0.25) / 0.25, 0, 1)
        lip = (np.clip(1 - ax / 0.27, 0, 1) ** 0.6 * np.clip(1 - np.abs(p[:, 1] - mouth_y) / 0.085, 0, 1)
               * (p[:, 2] > 1.30))
        self.lip_w = np.clip(lip * 1.6, 0, 1)
        self.beard_w = up * neck * fwd * (1 - self.lip_w) * (1 - self.hair_w)

    def hair_faces(self, fv, weights):
        return np.array([f for f in fv if all(weights[f] > 0)])

    def pose(self, angles, expr=None):
        v = self.rest.copy()
        for k, w in (expr or {}).items():
            if w:
                v = v + w * self.morphs[k]
        posed, rot = self.rig.pose(v, angles)
        return v, posed, rot

    def normals(self, p, faces):
        faces = np.asarray(faces)
        a, b, c = p[faces[:, 0]], p[faces[:, 1]], p[faces[:, 2]]
        fn = np.cross(b - a, c - a)
        n = np.zeros_like(p)
        for k in range(faces.shape[1]):
            np.add.at(n, faces[:, k], fn)
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)

    def build(self, angles, expr=None, deleted=True):
        v = self.rest.copy()
        for k, w in (expr or {}).items():
            if w:
                v = v + w * self.morphs[k]
        n = self.normals(v, self.fv)
        v = v + n * self.hair_t[:, None]
        posed, rot = self.rig.pose(v, angles)
        out = {}
        delete = np.zeros(self.n, bool)
        if deleted:
            delete[list(self.cloth.delete)] = True
        keep = ~np.all(delete[self.fv], axis=1)
        out["body_hi"] = self._part(posed, self.fv[keep], self.ft[keep], self.vt)
        lo_pos = self.lo.fit(posed, rot, rest=self.rest)
        lo_fv = np.array([f + [f[-1]] * (4 - len(f)) for f in self.lo.fv])
        lo_ft = np.array([f + [f[-1]] * (4 - len(f)) for f in self.lo.ft])
        lo_del = np.all(delete[self.lo.idx] | (self.lo.w == 0), axis=1)
        keep = ~np.all(lo_del[lo_fv], axis=1)
        out["body_lo"] = self._part(lo_pos, lo_fv[keep], lo_ft[keep], self.lo.vt)
        for name, prox in (("eyes_hi", self.eyes_hi), ("eyes_lo", self.eyes_hi), ("cloth_hi", self.cloth)):
            pos = prox.fit(posed, rot, rest=self.rest)
            fv = np.array([f + [f[-1]] * (4 - len(f)) for f in prox.fv])
            ft = np.array([f + [f[-1]] * (4 - len(f)) for f in prox.ft])
            if name.startswith("eyes"):
                # The cornea shell maps to a small corner of the eye texture and is meant to
                # be transparent; drawn opaque it hides the iris, so leave it out.
                cu = prox.vt[ft].mean(1)
                keep = ~((cu[:, 0] > 0.85) & (cu[:, 1] < 0.15))
                fv, ft = fv[keep], ft[keep]
            out[name] = self._part(pos, fv, ft, prox.vt)
        self.last = (v, posed, rot)
        return out

    def fields(self):
        vuv = mh.vertex_uv(self.fv, self.ft, self.vt, self.n)
        out = {"vt": self.vt.astype(np.float32), "fv": self.fv.astype(np.int32), "ft": self.ft.astype(np.int32),
               "hair": self.hair_w.astype(np.float32), "hair_h": self.hair_h.astype(np.float32),
               "beard": self.beard_w.astype(np.float32), "lip": self.lip_w.astype(np.float32),
               "pos": self.rest.astype(np.float32)}
        for name, prox in (("brow", self.brow), ("lash", self.lash)):
            skin_uv = (vuv[prox.idx] * prox.w[:, :, None]).sum(1)
            tris = np.array([t for f in prox.fv for t in ([f[0], f[1], f[2]], [f[0], f[2], f[3]])[: len(f) - 2]])
            ttri = np.array([t for f in prox.ft for t in ([f[0], f[1], f[2]], [f[0], f[2], f[3]])[: len(f) - 2]])
            out[f"{name}_skinuv"] = skin_uv[tris].astype(np.float32)
            out[f"{name}_texuv"] = prox.vt[ttri].astype(np.float32)
            out[f"{name}_tex"] = np.array(str(prox.texture()))
        return out

    @staticmethod
    def _part(pos, fv, ft, vt):
        fv = np.asarray(fv)
        ft = np.asarray(ft)
        used = np.unique(fv.ravel())
        remap = -np.ones(len(pos), int)
        remap[used] = np.arange(len(used))
        uv = vt[ft]
        return {"pos": mh.to_blender(pos[used]).astype(np.float32), "faces": remap[fv].astype(np.int32),
                "uv": uv.astype(np.float32)}

    def textures(self):
        return {
            "eyes": str(mh.ASSETS / "eyes/materials/brown_eye.png"),
            "cloth": str(self.cloth.texture()),
            "cloth_normal": str(self.cloth.texture("normalmapTexture")),
            "cloth_ao": str(self.cloth.texture("aomapTexture")),
        }


def save(name, parts, meta):
    BUILD.mkdir(parents=True, exist_ok=True)
    flat = {}
    for k, d in parts.items():
        for kk, vv in d.items():
            flat[f"{k}.{kk}"] = vv
    np.savez_compressed(BUILD / f"{name}.npz", **flat)
    (BUILD / f"{name}.json").write_text(json.dumps(meta, indent=1))


def main():
    pose = sys.argv[1] if len(sys.argv) > 1 else "bust"
    ch = Character()
    angles = POSES[pose]
    parts = ch.build(angles)
    meta = {"textures": ch.textures(), "parts": {k: [len(v["pos"]), len(v["faces"])] for k, v in parts.items()}}
    save(pose, parts, meta)
    np.savez_compressed(BUILD / "fields.npz", **ch.fields())
    print(json.dumps(meta["parts"]))


if __name__ == "__main__":
    main()
