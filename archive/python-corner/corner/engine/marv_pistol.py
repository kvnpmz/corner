"""Painted close-up for The Corner. Local frames start at zero, Y is up and +X is forward."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation

from directions import when
from kit import glb


ROOT = Path(__file__).resolve().parents[1]
FOLDER = Path("library/props/marv_pistol")
TAKE = FOLDER / "marv_pistol.glb"
PROP = FOLDER / "pistol_400_painted.glb"
FLASH = FOLDER / "muzzle_flash.glb"
SOUND = FOLDER / "sync.wav"
FRAMES = 84
PEAK = 31
MUZZLE = (.108, .1197, 0)
PREFIX = "marv_pistol/"


def inputs():
    """Files for the direction receipt, relative to the project root."""
    return [str(p) for p in (TAKE, PROP, FLASH, SOUND, "kit/glb.py")]


def upload(scope):
    """Install the six embedded paintings once in staging.stage, after creating Look."""
    doc, blob = glb.read(ROOT / TAKE)
    for image in doc["images"]:
        view = doc["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        with Image.open(BytesIO(blob[start:start + view["byteLength"]])) as im:
            scope.map(PREFIX + image["name"], np.asarray(im.convert("RGB"), "f") / 255)


@lru_cache(maxsize=3)
def _clip(asset):
    """Resolve the approved Blender exports once per worker. No GL or playback state."""
    count, rate = {TAKE: (FRAMES, 30), PROP: (1, 30), FLASH: (21, 120)}[asset]
    doc, blob = glb.read(ROOT / asset)

    def array(i):
        a = doc["accessors"][i]
        if "sparse" not in a:
            return glb.accessor(doc, blob, i)
        sparse = a["sparse"]
        width = glb.NC[a["type"]]
        dtype = glb.CT[a["componentType"]]

        def unpack(ref, size, kind):
            view = doc["bufferViews"][ref["bufferView"]]
            offset = view.get("byteOffset", 0) + ref.get("byteOffset", 0)
            return np.frombuffer(blob, kind, sparse["count"] * size, offset)

        ind = sparse["indices"]
        ids = unpack(ind, 1, glb.CT[ind["componentType"]])
        values = np.zeros((a["count"], width), dtype)
        values[ids] = unpack(sparse["values"], width, dtype).reshape(-1, width)
        return values

    tracks = {}
    for animation in doc.get("animations", ()):
        for channel in animation["channels"]:
            sampler = animation["samplers"][channel["sampler"]]
            times = array(sampler["input"]).ravel()
            if len(times) != count or not np.allclose(times, np.arange(count) / rate):
                raise ValueError(f"{asset} requires uniformly sampled channels at {rate} fps")
            target = channel["target"]
            tracks[target["node"], target["path"]] = array(sampler["output"]).reshape(count, -1)

    parts = []
    world = {}

    def visit(i, parent):
        node = doc["nodes"][i]

        def track(key, default):
            return tracks.get((i, key), np.broadcast_to(node.get(key, default), (count, len(default))))

        m = np.tile(np.eye(4), (count, 1, 1))
        m[:, :3, 3] = track("translation", (0, 0, 0))
        m[:, :3, :3] = Rotation.from_quat(track("rotation", (0, 0, 0, 1))).as_matrix()
        m[:, :3, :3] *= track("scale", (1, 1, 1))[:, None, :]
        xf = world[node["name"]] = parent @ m
        for child in node.get("children", ()):
            visit(child, xf)
        if "mesh" not in node:
            return
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            def attr(key):
                base = array(p["attributes"][key])
                if "targets" not in p:
                    return base[None]
                delta = np.stack([array(t[key]) for t in p["targets"]])
                return base + np.tensordot(tracks[i, "weights"], delta, axes=1)

            mat = doc["materials"][p["material"]]
            tex = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
            name = doc["images"][doc["textures"][tex]["source"]]["name"]
            uv = array(p["attributes"]["TEXCOORD_0"]).copy()
            uv[:, 1] = 1 - uv[:, 1]
            faces = array(p["indices"]).reshape(-1, 3)
            tag = {"marv_hand": 5, "midnight": 2, "linen": 2, "burst": -1}.get(name, 8)
            colour = np.array((.58, .44, .51) if mat["name"] == "Horn" else (1., 1., 1.))
            if tag == -1:
                strength = mat["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"]
                colour = np.array((1.38, 1.08, .89)) * np.sqrt(strength / 1.68)
            parts.append((xf, attr("POSITION"), attr("NORMAL"), faces, uv, PREFIX + name, colour, tag))

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, np.eye(4))
    return parts, world.get("Muzzle flash")


def muzzle(frame):
    """The take's local muzzle transform, with the barrel along its first column."""
    if not 0 <= frame < FRAMES:
        raise ValueError("frame outside the pistol take")
    return _clip(TAKE)[1][frame].copy()


def draw(batch, frame=0, asset=TAKE):
    """Append a 30 fps local frame under batch.at(). PROP stays visible at any frame."""
    if asset == TAKE and not 0 <= frame < FRAMES:
        return
    if asset == FLASH and not 0 <= frame < 5:
        return
    t = 0 if asset == PROP else frame * (4 if asset == FLASH else 1)
    parts, muzzle = _clip(asset)
    pulse = {PEAK: 1., PEAK + 1: .19}.get(t, 0.) if asset == TAKE else 0.
    for matrices, xyz, normals, faces, uv, tex, tint, tag in parts:
        m = matrices[t]
        linear = m[:3, :3]
        if not linear.any():
            continue
        k = 0 if len(xyz) == 1 else t
        pos = xyz[k] @ linear.T + m[:3, 3]
        normal = normals[k] @ np.linalg.inv(linear)
        normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-10)
        if tag == 5:
            tint = tint * (.94 + .24 * normal[:, 1:2])
        if pulse and tag > 0:
            to_light = muzzle[t, :3, 3] + muzzle[t, :3, 0] * .023 - pos
            distance = np.linalg.norm(to_light, axis=1, keepdims=True)
            facing = np.sum(to_light * normal, axis=1, keepdims=True) / np.maximum(distance, 1e-6)
            bounce = pulse * .0211 * (.109 + np.maximum(0, facing)) / (.00165 + distance**2)
            tint = tint + bounce * (1., .39, .089)
        batch.mesh(pos, faces, uv, tint, tex, spec=tag, n=normal)


def prop(*shots, flash=1.):
    """How the pistol looks, for PROPS in staging.py, with its muzzle flash at each shot: prop("moment.bang")."""
    def show(batch, frame):
        draw(batch, asset=PROP)
        for shot in shots:
            with batch.at(MUZZLE, flash*np.eye(3)):
                draw(batch, frame - (when(shot) if isinstance(shot, str) else shot), FLASH)
    return show
