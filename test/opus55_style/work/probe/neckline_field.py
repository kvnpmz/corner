"""Neckline field for Marv's body atlas (run in Blender, rest pose).

The shirt mesh (hero_5) ends in a zig-zag polygon edge around the neck. We fit a
smooth neckline height z_n(theta) just above its highest boundary vertices and
export, for every body (hero_0) triangle near the neck, its UVs and the signed
height field  z - z_n(theta)  at its corners.  prep_cloth_tex.py rasterises it.
"""
import bpy
import bmesh
import math
import sys
import numpy as np

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/films/ps2/corner/media/cast_sh2/marv.glb")

shirt = bpy.data.objects["hero_5"]
bm = bmesh.new()
bm.from_mesh(shirt.data)
bm.transform(shirt.matrix_world)
bnd = set()
for e in bm.edges:
    if len(e.link_faces) == 1:
        for v in e.verts:
            if v.co.z > 0.55 and abs(v.co.x) < 0.26:
                bnd.add((v.co.x, v.co.y, v.co.z))
bnd = np.array(sorted(bnd))
print("neck boundary verts", len(bnd), "z %.3f..%.3f" % (bnd[:, 2].min(), bnd[:, 2].max()))
cx, cy = bnd[:, 0].mean(), bnd[:, 1].mean()
th = np.arctan2(bnd[:, 0] - cx, -(bnd[:, 1] - cy))

NB = 72
bins = np.linspace(-math.pi, math.pi, NB, endpoint=False)
zt = np.zeros(NB)
for i, b in enumerate(bins):
    d = np.abs((th - b + math.pi) % (2 * math.pi) - math.pi)
    sel = d < math.radians(14)
    zt[i] = bnd[sel, 2].max() if sel.any() else np.nan
zt = np.where(np.isnan(zt), np.nanmin(zt), zt)
# circular smoothing
k = np.exp(-0.5 * (np.arange(-6, 7) / 3.0) ** 2)
k /= k.sum()
zs = np.convolve(np.concatenate([zt[-6:], zt, zt[:6]]), k, "valid")
zs = np.maximum(zs, zt)          # never below a boundary vertex
zn = zs + 0.004
print("z_n by theta (deg: z)", [(int(math.degrees(b)), round(float(z), 3)) for b, z in zip(bins[::9], zn[::9])])


def z_n(t):
    i = ((t + math.pi) / (2 * math.pi) * NB) % NB
    i0 = int(math.floor(i)) % NB
    f = i - math.floor(i)
    return zn[i0] * (1 - f) + zn[(i0 + 1) % NB] * f


def neck_val(co):
    r = math.hypot(co.x - cx, co.y - cy)
    if co.z > 0.50 and r < 0.20:
        return co.z - z_n(math.atan2(co.x - cx, -(co.y - cy)))
    return float("nan")


def field_tris(ob, fn):
    me = ob.data
    me.calc_loop_triangles()
    uv = me.uv_layers.active.data
    vals = np.array([fn(ob.matrix_world @ v.co) for v in me.vertices])
    tuv, tf = [], []
    for t in me.loop_triangles:
        f = vals[list(t.vertices)]
        if np.isnan(f).any():
            continue
        tuv.append([tuple(uv[li].uv) for li in t.loops])
        tf.append(f)
    print(ob.name, "triangles", len(tuv))
    return np.array(tuv), np.array(tf)


sys.path.insert(0, "/workspace/test/opus55_style/work")
import marv_fix  # noqa: E402
SH, BO = bpy.data.objects["hero_5"], bpy.data.objects["hero_0"]
print("snapped shirt neck verts", marv_fix.snap_shirt_neckline(SH, BO, zn, (cx, cy)))
moved, planes = marv_fix.snap_shirt_sleeves(SH, BO)
print("snapped sleeve verts", moved, [(round(dmin, 3), round(dmax, 3), cnt) for c, n, dmin, dmax, cnt in planes])


def sleeve_val(co):
    if abs(co.x) < 0.08:
        return float("nan")
    c, n, dmin, dmax, cnt = planes[0] if co.x < 0 else planes[1]
    if (co - c).length > 0.16:
        return float("nan")
    return (co - c).dot(n) - dmin


buv, bf = field_tris(BO, neck_val)
suv, sf = field_tris(SH, neck_val)
bsuv, bsf = field_tris(BO, sleeve_val)
ssuv, ssf = field_tris(SH, sleeve_val)
np.savez(out, body_uv=buv, body_f=bf, shirt_uv=suv, shirt_f=sf,
         body_sl_uv=bsuv, body_sl_f=bsf, shirt_sl_uv=ssuv, shirt_sl_f=ssf,
         center=np.array([cx, cy]), zn=zn)
