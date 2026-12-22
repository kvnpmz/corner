"""Runtime for the verified pink coupe v1. Depends on numpy and the live engine/model.py.

make() returns a model.Mesh. layers() adds the seated cast with separate bindings.
All transformations except the root are in car space, in metres and degrees.
"""

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
from model import A, Mesh, O, rx, ry, rz

HERE = Path(__file__).resolve().parents[2] / "library/vehicles/pink_coupe/v1"
RIG = json.loads((HERE / "rig.json").read_text())
SAMPLERS = ("key", "coupeView")


@dataclass(frozen=True)
class Controls:
    wheel_spin: float = 0.0  # +X rotation for forward travel
    front_steer: float = 0.0  # + toward car left
    door_left: float = 0.0  # positive opens outward
    door_right: float = 0.0
    boot_angle: float = 0.0  # positive lifts the rear hatch
    travel: float = 0.0  # optional forward travel in metres, added to spin

    def rotation(self, joint):
        if joint.startswith(("wheel_", "brake_")):
            steer = self.front_steer if "_front_" in joint else 0
            spin = self.wheel_spin if joint.startswith("wheel_") else 0
            if joint.startswith("wheel_"):
                radius = RIG["parts"][joint]["pivot"][1]
                spin += np.degrees(self.travel / radius)
            return ry(steer) @ rx(spin)
        if joint == "door_L":
            return ry(-self.door_left)
        if joint == "door_R":
            return ry(self.door_right)
        if joint == "boot":
            return rx(self.boot_angle)
        if joint == "steering":
            tilt = rx(RIG["steering_tilt"])
            return tilt @ rz(-3 * self.front_steer) @ tilt.T
        return np.eye(3)


@lru_cache(maxsize=3)
def _load(name):
    result = {}
    with np.load(HERE / (name + ".npz"), allow_pickle=False) as data:
        for key, block in data.items():
            part, tex = key.split("__")
            block.flags.writeable = False
            result.setdefault(part, {})[tex] = block
    return result


def draw(mesh, controls=Controls(), *, exterior=True, cabin=True, glass=True, omit=()):
    """Append to a Mesh, respecting its current mesh.at frame.

    Glass is painted opaque for the exterior look. Set glass=False for
    dialogue through the openings. Individual parts can be omitted by name.
    """
    for group, active in (("exterior", exterior), ("cabin", cabin)):
        if not active:
            continue
        for name, batches in _load(group).items():
            if name in omit or (not glass and name.startswith("glass_")):
                continue
            part = RIG["parts"][name]
            basis = mesh.rot @ controls.rotation(part["joint"])
            origin = mesh.pos + mesh.rot @ A(part["pivot"])
            for tex, block in batches.items():
                v = _place(block, origin, basis)
                if name.startswith("wheel_") and tex == "grain":
                    # A 32-sided tyre otherwise lifts up to 1.82 mm between spokes.
                    # Flatten just the contact patch, keeping the hub and rim rigid.
                    up = mesh.rot[:, 1]
                    y = (v[:, :3] - mesh.pos) @ up
                    patch = (v[:, 11] == 43) & (y < 0.006)
                    relief = np.clip((0.006 - y[patch]) / 0.004, 0, 1)
                    v[patch, :3] -= np.outer(relief * y[patch], up)
                mesh.batches[tex].append(v)
    return mesh


def _place(block, origin, basis):
    v = block.copy()
    v[:, :3] = block[:, :3] @ basis.T + origin
    v[:, 3:6] = block[:, 3:6] @ basis.T
    return v


def make(controls=Controls(), **options):
    return draw(Mesh(), controls, **options)


def layers(controls=Controls(), *, cast="GM", pos=O, rot=None, **options):
    """Layers for Look.render. Pass cast='' for an unoccupied car."""
    basis = np.eye(3) if rot is None else A(rot)
    m = Mesh()
    with m.at(A(pos), basis):
        draw(m, controls, **options)
    result = [{"mesh": m.pack(), "uniforms": {"cabin": 0, "coupeTransmission": 0.0}}]
    for key in cast:
        actor = RIG["actors"][key]
        packed = {k: _place(v, pos, basis) for k, v in _load("cast")[key].items()}
        uniforms = {
            "anchor": A(pos) + basis @ actor["anchor"],
            "speech": 0.0,
            "artist": "MG".index(key),
            "cabin": 2,
        }
        result.append({"mesh": packed, "bind": actor["bind"], "uniforms": uniforms})
    return result


def shader(*, studio=False):
    """A complete Look episode hook. For other sets, route tags 40..59 to coupePaint."""
    src = (HERE / "coupe.glsl").read_text() + (HERE / "actors.glsl").read_text()
    if studio:
        src += (HERE / "studio.glsl").read_text()
    src += "\nint episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){\n"
    if studio:
        src += "    if(id<=-40)return promenade(id,c,n,v);\n"
    return (
        src
        + """
    if(id>=40 && id<=59)return coupePaint(id,c,n,v);
    if(id>=10 && id<30)return seated(id,c,n,v,loc);
    return 0;
}
"""
    )


def upload(scope):
    """Maps are already quantized by engine.art.pixels, with top row first."""
    with np.load(HERE / "maps.npz", allow_pickle=False) as images:
        for name, image in images.items():
            scope.plain(name, image)


def through_glass(
    scope, camera, controls=Controls(), *, transmission=0.81, scene=(), common=None, readback=None, **options
):
    """Two passes for dialogue. Reuse the lit cabin on the GPU, then shade the glazing.

    Supply preceding set layers as scene. The same camera, cast, pose and set are
    used on both passes. The paint, depth prepass and finish all stay in Look. Only the final
    pass writes to the optional caller-owned RGBA readback buffer.
    """
    if not 0 <= transmission <= 1:
        raise ValueError("Transmission must be in [0, 1]")
    if "coupeView" not in scope.units:
        raise ValueError("Initialize Look with samplers=coupe.SAMPLERS")
    if not hasattr(scope, "_coupe_frame"):
        tex = scope.ctx.texture((scope.w, scope.h), 4, dtype="f2")
        scope._coupe_frame = scope.ctx.framebuffer([tex])
        scope.atlas["coupe_interior"] = tex
    scene = list(scene)
    first = layers(controls, glass=False, **options)
    scope.render(scene + first, camera, common)
    scope.ctx.copy_framebuffer(scope._coupe_frame, scope.out)
    shell = layers(controls, **dict(options, cast=""))[0]
    shell["uniforms"]["coupeTransmission"] = transmission
    shell["bind"] = {"coupeView": "coupe_interior"}
    final = scene + [shell] + first[1:]
    if readback is None:
        return scope.render(final, camera, common)
    return scope.render(final, camera, common, readback=readback)
