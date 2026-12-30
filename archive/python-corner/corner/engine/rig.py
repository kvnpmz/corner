import numpy as np, sys, os, json, io

sys.path.insert(0, "kit")
import glb
from scipy.spatial.transform import Rotation as Rot
from PIL import Image

A = np.array


def rot(x=0, y=0, z=0):
    return Rot.from_euler("xyz", [x, y, z], degrees=True).as_matrix()


def unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-10)


def mat(p=(0, 0, 0), r=np.eye(3)):
    m = np.eye(4)
    m[:3, :3] = r
    m[:3, 3] = p
    return m


def trans(p, m):
    return p @ m[:3, :3].T + m[:3, 3]


class Cast:
    def __init__(s, w):
        s.w = w
        j, b = glb.read("library/cast_sh2/" + {"G": "gus", "M": "marv", "D": "destiny"}[w] + ".glb")
        s.j = j
        s.acc = lambda i: glb.accessor(j, b, i)
        s.geo = {}
        s.im = {}
        for n in j["nodes"]:
            if "mesh" not in n or not n["name"].startswith("hero_"):
                continue
            k = int(n["name"][-1])
            p = j["meshes"][n["mesh"]]["primitives"][0]
            a = p["attributes"]
            s.geo[k] = tuple(
                s.acc(a[f]).copy() for f in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0")
            ) + (s.acc(p["indices"]).reshape(-1, 3).astype(int),)
            m = j["materials"][p["material"]]
            t = m.get("emissiveTexture") or m["pbrMetallicRoughness"]["baseColorTexture"]
            v = j["bufferViews"][j["images"][j["textures"][t["index"]]["source"]]["bufferView"]]
            o = v["byteOffset"]
            s.im[k] = Image.open(io.BytesIO(b[o : o + v["byteLength"]])).convert("RGBA")
        s.skin = j["skins"][0]
        s.inv = s.acc(s.skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        s.joints = [j["nodes"][i]["name"] for i in s.skin["joints"]]

    def pose(s, name=None, seconds=0.0):
        j = s.j
        ns = [dict(n) for n in j["nodes"]]
        if name:
            a = next(a for a in j["animations"] if a["name"] == name)
            for c in a["channels"]:
                t = c["target"]
                sampler = a["samplers"][c["sampler"]]
                time = s.acc(sampler["input"]).ravel()
                values = s.acc(sampler["output"])
                u = np.interp(seconds, time, np.arange(len(time)))
                i = int(u)
                v, w = values[i], values[min(i + 1, len(time) - 1)]
                if t["path"] == "rotation" and v @ w < 0:
                    w = -w
                ns[t["node"]][t["path"]] = v + (u - i) * (w - v)
        bones = {}

        def rec(i, m):
            n = ns[i]
            m = m @ mat(
                n.get("translation", [0] * 3), Rot.from_quat(n.get("rotation", [0, 0, 0, 1])).as_matrix()
            )
            bones[n["name"]] = m
            for u in n.get("children", []):
                rec(u, m)

        rec(56, np.eye(4))
        return bones, np.stack([bones[k] for k in s.joints]) @ s.inv

    def deform(s, k, skin):
        p, n, uv, j, w, f = s.geo[k]
        m = (skin[j] * w[:, :, None, None]).sum(axis=1)
        return (
            np.einsum("ijk,ik->ij", m[:, :3, :3], p) + m[:, :3, 3],
            np.einsum("ijk,ik->ij", m[:, :3, :3], n),
            uv,
            f,
        )
