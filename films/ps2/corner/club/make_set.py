"""make_set.py - build the Part 3 club interior and its props as glbs in ../media/part3/.

Static set (club_set.glb): room shell, crescent booth, table, stage with pole and truss, bar run,
stools, neon signs, a second booth for the background patrons.
Props (each its own glb so a shot can show or hide it):
  cash_bundle.glb   Gus's banded cash, on the table at his hand
  bills_air.glb     loose bills frozen mid-air over the table
  bills_table.glb   loose bills scattered on the table
  wallet_twenty.glb open wallet with one twenty, in front of Marv
  wallet_empty.glb  open wallet, empty
  twenty_table.glb  a single twenty on the table between Marv and Destiny
  drink.glb         Marv's glass

Coordinates: metres, y up, the booth opens toward +z. Marv sits at x=-0.45, Gus at x=+0.45,
Destiny stands across the table at z=+1.45 facing -z. Stage is behind the booth at z=-3.6.

usage: python3 make_set.py   (reads PolyFork glbs from ./media)
       python3 make_set.py part4   Part 4 props only, to ../media/part4/ (Part 3 outputs are not rewritten)
"""
import os

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "media")
OUT = os.path.join(HERE, "..", "media", "part3")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)

TABLE_Y = 0.78
PART4 = os.sys.argv[1:] == ["part4"]


def pf(name):
    return trimesh.load(os.path.join(SRC, name + ".glb"))


def place(scene, src, pos, yaw=0.0, name=None):
    T = trimesh.transformations.rotation_matrix(yaw, [0, 1, 0])
    T[:3, 3] = pos
    if isinstance(src, trimesh.Scene):
        for node in src.graph.nodes_geometry:
            M, g = src.graph[node]
            scene.add_geometry(src.geometry[g].copy(), transform=T @ M, node_name=f"{name or g}_{len(scene.geometry)}")
    else:
        scene.add_geometry(src, transform=T, node_name=f"{name or 'mesh'}_{len(scene.geometry)}")


def recolor(scene, hexcol, rough):
    """Tint every material of a PolyFork piece (keeps its shading detail, swaps the colour)."""
    c = np.r_[trimesh.visual.color.hex_to_rgba(hexcol)[:3] / 255, 1.0]
    for g in scene.geometry.values():
        g.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            baseColorFactor=list(c), roughnessFactor=rough, metallicFactor=0.0))
    return scene


def neon_sign(text, color, w=1.4, h=0.42):
    """Neon lettering: an emissive text card on a dark backing board."""
    W, H = int(w * 400), int(h * 400)
    im = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/TTF/C059-Bold.ttf", int(H * 0.72))
    tw = d.textlength(text, font=f)
    d.text(((W - tw) / 2, H * 0.08), text, fill=color, font=f)
    v = np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]])
    m = trimesh.Trimesh(v, [[0, 1, 2], [0, 2, 3]], process=False)
    mat = trimesh.visual.material.PBRMaterial(baseColorTexture=im, emissiveTexture=im, emissiveFactor=[4.0, 4.0, 4.0],
                                              baseColorFactor=[1, 1, 1, 1], doubleSided=True)
    m.visual = trimesh.visual.TextureVisuals(uv=np.array([[0, 0], [1, 0], [1, 1], [0, 1]]), material=mat)
    sc = trimesh.Scene()
    sc.add_geometry(box([w + 0.06, h + 0.06, 0.03], "#09070a"), transform=trimesh.transformations.translation_matrix([0, 0, -0.02]))
    sc.add_geometry(m)
    return sc


def box(size, color, rough=0.85, metal=0.0, emissive=None):
    m = trimesh.creation.box(extents=size)
    mat = trimesh.visual.material.PBRMaterial(baseColorFactor=list(np.r_[trimesh.visual.color.hex_to_rgba(color)[:3] / 255, 1.0]),
                                              roughnessFactor=rough, metallicFactor=metal,
                                              emissiveFactor=emissive)
    m.visual = trimesh.visual.TextureVisuals(material=mat)
    return m


def cyl(r, h, color, rough=0.3, metal=0.9, sections=24):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=sections)
    m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    mat = trimesh.visual.material.PBRMaterial(baseColorFactor=list(np.r_[trimesh.visual.color.hex_to_rgba(color)[:3] / 255, 1.0]),
                                              roughnessFactor=rough, metallicFactor=metal)
    m.visual = trimesh.visual.TextureVisuals(material=mat)
    return m


def bill_texture():
    W, H = 312, 132
    im = Image.new("RGB", (W, H), (150, 168, 138))
    d = ImageDraw.Draw(im)
    d.rectangle([5, 5, W - 6, H - 6], outline=(70, 92, 66), width=4)
    d.ellipse([W // 2 - 34, 22, W // 2 + 34, H - 22], fill=(118, 138, 110), outline=(60, 80, 58), width=3)
    try:
        f = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf", 30)
    except OSError:
        f = ImageFont.load_default()
    for x, y in ((14, 10), (W - 54, 10), (14, H - 44), (W - 54, H - 44)):
        d.text((x, y), "20", fill=(52, 72, 50), font=f)
    return im


BILL_IMG = bill_texture()


def bill():
    """A flat banknote, 156 x 66 mm, double sided."""
    w, h = 0.156, 0.066
    v = np.array([[-w / 2, 0, -h / 2], [w / 2, 0, -h / 2], [w / 2, 0, h / 2], [-w / 2, 0, h / 2]])
    f = np.array([[0, 2, 1], [0, 3, 2], [0, 1, 2], [0, 2, 3]])
    uv = np.array([[0, 1], [1, 1], [1, 0], [0, 0]])
    m = trimesh.Trimesh(v, f, process=False)
    mat = trimesh.visual.material.PBRMaterial(baseColorTexture=BILL_IMG, roughnessFactor=0.9, doubleSided=True)
    m.visual = trimesh.visual.TextureVisuals(uv=uv, material=mat)
    return m


def rot(rx, ry, rz):
    return trimesh.transformations.euler_matrix(rx, ry, rz)


def add_bill(scene, pos, rx, ry, rz):
    b = bill()
    T = rot(rx, ry, rz)
    T[:3, 3] = pos
    scene.add_geometry(b, transform=T, node_name=f"bill_{len(scene.geometry)}")


def save(scene, name):
    if PART4:
        return
    path = os.path.join(OUT, name)
    scene.export(path)
    print(name, len(scene.geometry), "parts")


S = trimesh.Scene()
place(S, box([10.0, 0.04, 10.0], "#1b1218", rough=0.95), [0, -0.02, 0], name="floor")
place(S, box([10.0, 4.2, 0.1], "#140d14"), [0, 2.1, -5.0], name="wall_back")
place(S, box([10.0, 4.2, 0.1], "#140d14"), [0, 2.1, 5.0], name="wall_front")
place(S, box([0.1, 4.2, 10.0], "#160f17"), [-5.0, 2.1, 0], name="wall_left")
place(S, box([0.1, 4.2, 10.0], "#160f17"), [5.0, 2.1, 0], name="wall_right")
place(S, box([10.0, 0.06, 10.0], "#0b080c"), [0, 4.2, 0], name="ceiling")

place(S, recolor(pf("crescent-velvet-booth-c97ac6"), "#6e1426", 0.9), [0, 0, 0], name="booth")
place(S, box([1.5, 0.05, 0.62], "#2a1a12", rough=0.35, metal=0.1), [0, TABLE_Y - 0.025, 0.76], name="table_top")
place(S, cyl(0.06, TABLE_Y - 0.05, "#1a1a1d", metal=0.8), [0, (TABLE_Y - 0.05) / 2, 0.76], name="table_post")
place(S, cyl(0.28, 0.03, "#1a1a1d", metal=0.8), [0, 0.015, 0.76], name="table_foot")

def riser(x, seams):
    """One 2 m deck with its side walls removed where it butts a neighbour (local x = +-1): the
    three decks touch at world x = +-1 and the doubled walls there z-fought."""
    d = pf("stage-riser-deck-6f7c04")
    for g in d.geometry.values():
        c = g.triangles_center[:, 0]
        keep = np.ones(len(g.faces), bool)
        for sx in seams:
            keep &= ~(np.abs(c - sx) < 1e-4) | ~(np.abs(g.vertices[g.faces][:, :, 0] - sx) < 1e-4).all(1)
        g.update_faces(keep); g.remove_unreferenced_vertices()
    return d


for x, seams in ((-2.0, (1.0,)), (0.0, (-1.0, 1.0)), (2.0, (-1.0,))):
    place(S, riser(x, seams), [x, 0, -3.8], name="stage")
place(S, cyl(0.025, 3.8, "#d9d9e0", rough=0.15, metal=1.0), [0, 0.4 + 1.9, -3.6], name="pole")
place(S, box([6.0, 0.04, 0.05], "#ff3fa4", emissive=[1.0, 0.25, 0.65]), [0, 0.42, -2.78], name="stage_edge_neon")
for x in (-2.0, 0.0, 2.0):
    place(S, pf("stage-lighting-truss-run-34a824"), [x, -0.2, -3.2], name="truss")

for z in (0.0, 2.0):
    place(S, pf("onyx-bar-counter-run-636495"), [3.9, 0, z], yaw=-np.pi / 2, name="bar")
    place(S, pf("backlit-onyx-back-bar-0cb6e3"), [4.75, 0, z], yaw=-np.pi / 2, name="backbar")
for z in (-0.6, 0.2, 1.0, 1.8, 2.6):
    place(S, pf("bar-stool-0de3c8"), [3.2, 0, z], name="stool")

place(S, pf("diner-booth-d804ce"), [-3.2, 0, -0.6], name="booth2")

place(S, neon_sign("LIVE", (255, 70, 170)), [-3.4, 2.4, -4.93], name="neon")
place(S, neon_sign("GIRLS", (90, 170, 255)), [3.4, 2.4, -4.93], name="neon")
place(S, neon_sign("VIP", (255, 70, 170), w=1.0), [-0.9, 2.1, 4.93], yaw=np.pi, name="neon")
place(S, neon_sign("BAR", (90, 170, 255), w=1.0), [3.6, 2.6, 4.93], yaw=np.pi, name="neon")
save(S, "club_set.glb")

P = trimesh.Scene(); place(P, pf("banded-cash-bundle-7da278"), [0, 0, 0], name="bundle")
place(P, pf("banded-cash-bundle-7da278"), [0.01, 0.022, 0.0], yaw=0.2, name="bundle2")
save(P, "cash_bundle.glb")

P = trimesh.Scene()
for i in range(16):
    p = [rng.uniform(-0.75, 0.75), rng.uniform(0.95, 1.75), rng.uniform(0.25, 1.05)]
    add_bill(P, p, rng.uniform(-1.2, 1.2), rng.uniform(0, 6.28), rng.uniform(-1.2, 1.2))
save(P, "bills_air.glb")

P = trimesh.Scene()
for i in range(10):
    p = [rng.uniform(-0.6, 0.65), TABLE_Y + 0.002 + 0.001 * i, rng.uniform(0.5, 1.0)]
    add_bill(P, p, 0, rng.uniform(0, 6.28), 0)
save(P, "bills_table.glb")


def wallet(with_twenty):
    W = trimesh.Scene()
    leather = "#8a5a32"
    place(W, box([0.11, 0.012, 0.09], leather, rough=0.6), [-0.056, 0.006, 0], name="wallet_l")
    place(W, box([0.11, 0.012, 0.09], leather, rough=0.6), [0.056, 0.006, 0], name="wallet_r")
    place(W, box([0.1, 0.002, 0.075], "#3a2414", rough=0.7), [0.056, 0.0125, 0], name="wallet_pocket")
    if with_twenty:
        T = rot(0, 0.25, 0); T[:3, 3] = [0.03, 0.016, 0.005]
        W.add_geometry(bill(), transform=T, node_name="twenty")
    return W


save(wallet(True), "wallet_twenty.glb")
save(wallet(False), "wallet_empty.glb")

P = trimesh.Scene(); add_bill(P, [0, 0.002, 0], 0, 0.35, 0)
save(P, "twenty_table.glb")

P = trimesh.Scene()
g = trimesh.creation.cylinder(radius=0.038, height=0.11, sections=20)
g.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
g.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
    baseColorFactor=[0.75, 0.55, 0.3, 0.55], roughnessFactor=0.1, alphaMode="BLEND"))
place(P, g, [0, 0.055, 0], name="glass")
save(P, "drink.glb")


def part4_props():
    """rear_bench, passenger_seat_tipped, destiny_hand, radio_dial, mop_bucket. Every material is named (lift.tsx
    re-skins each with a Part 4 tiling texture) and kit/texel_uv.py adds the metre UVs afterwards."""
    out4 = os.path.join(HERE, "..", "media", "part4")
    os.makedirs(out4, exist_ok=True)

    def named(m, name, color="#ffffff", rough=0.9, metal=0.0):
        m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            name=name, baseColorFactor=list(np.r_[trimesh.visual.color.hex_to_rgba(color)[:3] / 255, 1.0]),
            roughnessFactor=rough, metallicFactor=metal))
        return m

    def bx(size, pos, name, **k):
        m = named(trimesh.creation.box(extents=size), name, **k)
        m.apply_translation(pos)
        return m

    def cy(r, h, pos, name, sections=16, axis="y", **k):
        m = trimesh.creation.cylinder(radius=r, height=h, sections=sections)
        if axis == "y":
            m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
        named(m, name, **k)
        m.apply_translation(pos)
        return m

    def write(parts, name):
        sc = trimesh.Scene()
        for i, p in enumerate(parts):
            sc.add_geometry(p, node_name=f"{name}_{i}")
        sc.export(os.path.join(out4, name + ".glb"))
        print("part4", name, len(parts), "parts")

    write([bx([1.2, 0.09, 0.40], [0, 0.265, 0], "bench_cloth"),
           bx([1.16, 0.22, 0.36], [0, 0.11, 0], "bench_base"),
           bx([1.2, 0.30, 0.06], [0, 0.46, -0.20], "bench_cloth")], "rear_bench")

    car = trimesh.load(os.path.join(HERE, "..", "media", "part2", "car_cut.glb"))
    piv = np.array([-0.42, 0.28, -0.22])
    R = trimesh.transformations.rotation_matrix(np.radians(30), [1, 0, 0])
    parts = []
    for node in ("car_seat_back_p", "car_headrest_p"):
        M, g = car.graph[node]
        m = car.geometry[g].copy()
        m.apply_transform(M)
        m.apply_translation(-piv)
        m.apply_transform(R)
        parts.append(named(m, "seat_cloth", color="#ffffff"))
    write(parts, "passenger_seat_tipped")

    write([cy(0.013, 0.016, [0, 0, -0.008], "chrome", axis="z", sections=16),
           bx([0.003, 0.011, 0.003], [0, 0.006, -0.017], "dial_mark", color="#ff6a20")], "radio_dial")

    K = np.array([0.11, -0.047, 0.01])
    D = np.array([-0.30, -0.28, -0.91]); D /= np.linalg.norm(D)
    raw = trimesh.load(os.path.join(out4, "destiny_hand_raw.glb"))
    pts = {k: np.array(v) * 0.92 for k, v in __import__("json").load(open(os.path.join(out4, "destiny_hand_raw.json"))).items()}
    grip = (pts["tip"] + pts["thumb"]) / 2
    fore = pts["elbow"] - pts["wrist"]; fore /= np.linalg.norm(fore)
    R = trimesh.geometry.align_vectors(fore, D)
    parts = []
    for node in raw.graph.nodes_geometry:
        M, gname = raw.graph[node]
        m = raw.geometry[gname].copy()
        m.apply_transform(M); m.apply_scale(0.92)
        m.apply_translation(-grip); m.apply_transform(R); m.apply_translation(K + [0.017, 0.035, 0.0])
        parts.append(m)
    write(parts, "destiny_hand")

    bucket = trimesh.creation.cylinder(radius=0.17, height=0.30, sections=20)
    bucket.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
    named(bucket, "mop_plastic"); bucket.apply_translation([0, 0.15 + 0.06, 0])
    write([bucket,
           cy(0.155, 0.01, [0, 0.33, 0], "water"),
           bx([0.30, 0.12, 0.14], [0, 0.40, -0.11], "mop_plastic"),
           *[cy(0.035, 0.04, [x, 0.03, z], "dash_plastic", axis="z") for x, z in ((-0.13, 0.13), (0.13, 0.13), (0, -0.16))],
           cy(0.012, 1.35, [0.04, 0.33 + 0.62, 0.05], "metal_dark", rough=0.5),
           cy(0.07, 0.14, [0.04, 0.30, 0.05], "mop_head")], "mop_bucket")


if PART4:
    part4_props()
