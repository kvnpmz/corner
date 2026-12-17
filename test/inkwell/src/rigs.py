"""Light rigs for bakes and live comparison renders (inside Blender)."""
import bpy

import bl_util as U


def backdrop(name="wall", loc=(0, 0.75, 0.9), size=(3.0, 2.4), color=(0.55, 0.42, 0.30)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(1.5708, 0, 0))
    ob = bpy.context.object
    ob.name = name
    ob.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    U.assign(ob, U.principled(name, None, color=(*color, 1), rough=0.9))
    return ob


def window_rig():
    """Soft late-afternoon window from camera left, warm bounce, warm rim."""
    U.world_color((0.20, 0.17, 0.15), 0.6)
    U.area_light("window", (-1.5, -0.9, 1.35), (0, 0, 0.8), size=1.1, size_y=1.4, energy=520,
                 color=(0.93, 0.96, 1.0))
    U.area_light("bounce", (1.3, -0.8, 0.3), (0, 0, 0.7), size=1.4, energy=70, color=(1.0, 0.72, 0.48))
    U.area_light("rim", (0.9, 0.9, 1.6), (0, 0, 0.85), size=0.35, energy=150, color=(1.0, 0.78, 0.52))


RIGS = {"window": window_rig}


def build(name, obs=None):
    RIGS[name]()
