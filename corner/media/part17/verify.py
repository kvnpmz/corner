"""Re-open the package on disk, measure the posed geometry, and exercise the live renderer."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import art
import coupe
import look
import model
import numpy as np
import presets
import trimesh
from clearance import CLOSED, crossings, triangles
from coupe import HERE, RIG, Controls
from model import A, rx, ry
from PIL import Image
from scipy.spatial import cKDTree

CHECKS = HERE / "checks"
PARTS = RIG["parts"]
ROOT = HERE.parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clear(name, other, controls=CLOSED, tex=None):
    hits = crossings(triangles(name, controls, tex), triangles(other, controls))
    assert not len(hits), (name, other, controls, len(hits), hits[0])


def package():
    for mod in (model, look, art, presets):
        assert Path(mod.__file__).resolve().parent == ROOT / "engine"
    assert not any(key.startswith("characters.") for key in sys.modules)
    source = RIG["source"]
    path = ROOT / source["source"]
    assert digest(path) == source["sha256"]
    original = trimesh.load(path, force="mesh", process=False)
    assert (len(original.vertices), len(original.faces)) == (2500, 5276)
    p = (original.vertices - A(source["origin"]))[:, [2, 1, 0]] * [-1, 1, 1] * source["scale"]
    assert np.allclose([p.min(0), p.max(0)], source["bounds"])
    with np.load(HERE / "maps.npz", allow_pickle=False) as images:
        maps = set(images.files)
        for im in images.values():
            assert im.dtype == np.uint8 and im.ndim == 3 and im.shape[2] == 3
    counts = {}
    for group in ["exterior", "cabin", "cast"]:
        loaded = coupe._load(group)
        assert set(loaded) == {k for k, v in PARTS.items() if v["file"] == group}
        for part, data in loaded.items():
            assert set(data) <= maps
            assert sum(map(len, data.values())) == PARTS[part]["triangles"] * 3
            for v in data.values():
                assert v.dtype == np.float32 and v.ndim == 2 and v.shape[1] == 12 and len(v) % 3 == 0
                assert np.isfinite(v).all()
                assert np.allclose(np.linalg.norm(v[:, 3:6], axis=1), 1.0, atol=1e-5)
                a, b, c = v[:, :3].astype(float).reshape(-1, 3, 3).transpose(1, 0, 2)
                assert (np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10).all()
        counts[group] = sum(v["triangles"] for v in PARTS.values() if v["file"] == group)
    assert all(set(man["bind"].values()) <= maps for man in RIG["actors"].values())
    car = coupe.make()
    assert isinstance(car, model.Mesh)
    v = np.vstack(list(car.pack().values()))
    exterior = np.vstack(list(coupe.make(cabin=False).pack().values()))
    retained = int((cKDTree(exterior[:, :3]).query(p)[0] < 2e-6).sum())
    assert retained >= 1100  # Original positions surviving wheel removal and material splits.
    tags, freq = np.unique(v[:, 11], return_counts=True)
    assert set(tags) == set(map(int, RIG["materials"]))
    paint = v[v[:, 11] == 40, 8:11]
    assert np.allclose(paint, [0.96, 0.571, 0.582], atol=1e-6)
    assert v[v[:, 11] == 46, 2].min() > 1.5 and v[v[:, 11] == 47, 2].max() < -1.8
    # The rim is circular in its own inclined plane. The old flat stripes
    # and black paint masks must not come back on a subsequent bake.
    lens = exterior[exterior[:, 11] == 46]
    edge = lens[np.linalg.norm(lens[:, 6:8] - 0.5, axis=1) > 0.499]
    trim = exterior[exterior[:, 11] == 42, :3]
    assert not np.any((trim[:, 1] > 0.82) & (trim[:, 2] > 1.28) & (trim[:, 2] < 1.64))
    mounts = {}
    for sign, side in ((1, "L"), (-1, "R")):
        ring = np.unique(edge[sign * edge[:, 0] > 0, :3], axis=0).astype(float)
        radius = np.linalg.norm(ring - ring.mean(0), axis=1)
        assert len(ring) == 32 and np.allclose(radius, 0.10948, atol=1e-6)
        # Recover the seat from the inclined lens plane and the 22.08 mm glass offset.
        glass = lens[sign * lens[:, 0] > 0]
        peak = glass[np.linalg.norm(glass[:, 6:8] - 0.5, axis=1) < 1e-6, :3][0]
        axis = model.norm(peak - ring.mean(0))
        seat = ring.mean(0) - 0.02208 * axis
        assert np.allclose(seat, [sign * 0.671, 0.699, 1.936], atol=1e-5)
        assert np.allclose((ring - ring.mean(0)) @ axis, 0, atol=1e-6)
        assert glass[:, 2].max() < 2.025
        mounts[side] = seat.round(5).tolist()
        door_trim = triangles("door_" + side, tags=[42]).reshape(-1, 3)
        # Below the glass and mirror only the handle recess is dark.
        assert np.all(np.abs(door_trim[door_trim[:, 1] < 0.93, 2] + 0.315) < 0.105)
        scoop = (exterior[:, 2] > -0.81) & (exterior[:, 2] < -0.55) & (exterior[:, 0] * sign > 0.83)
        scoop &= (exterior[:, 1] > 0.63) & (exterior[:, 1] < 0.90)
        assert not (exterior[scoop, 11] == 42).any()
        assert (exterior[scoop, 11] == 51).any()
    size = np.ptp(v[:, :3].astype(float), axis=0)[[2, 0, 1]]
    assert np.allclose(np.ptp(p, axis=0)[[2, 0, 1]], size, atol=1e-5)
    assert np.isclose(size[0], 4.65)
    assert abs(v[:, 1].min()) < 1e-6
    glb = trimesh.load(HERE / "pink_coupe.glb", force="scene", process=False)
    assert set(PARTS) - {"G", "M"} <= set(glb.graph.nodes)
    assert np.allclose(glb.bounds, [v[:, :3].min(0), v[:, :3].max(0)], atol=2e-6)
    assert sum(len(m.faces) for m in glb.geometry.values()) == len(v) // 3
    for name, part in PARTS.items():
        if part["file"] != "cast":
            assert np.allclose(glb.graph[name][0][:3, 3], part["pivot"])
    return {
        "source_sha256": source["sha256"],
        "scale": source["scale"],
        "source_positions_in_exterior": retained,
        "triangles": counts,
        "maps": len(maps),
        "paint_rgb": paint.astype(float).mean(0).round(6).tolist(),
        "round_lens_diameter_m": round(2 * float(radius.mean()), 5),
        "headlight_mounts_m": mounts,
        "foremost_glass_z_m": round(float(lens[:, 2].max()), 5),
        "materials": {RIG["materials"][str(int(k))]: int(n // 3) for k, n in zip(tags, freq)},
        "length_width_height": size.round(6).tolist(),
        "old_lwh": RIG["old_lwh"],
        "difference": (size - RIG["old_lwh"]).round(6).tolist(),
        "width_without_mirrors": float(np.ptp(triangles("body")[:, :, 0])),
        "glb_reimport": "all car nodes, triangles, pivots and bounds match",
    }


def overhead(points, ceiling):
    """Minimum vertical gap from hair samples to covering liner triangles."""
    minima = np.full(len(points), np.inf)
    for a, b, c in ceiling:
        basis = np.stack([b - a, c - a]).T
        if abs(np.linalg.det(basis[[0, 2]])) < 1e-8:
            continue
        uv = (points - a)[:, [0, 2]] @ np.linalg.inv(basis[[0, 2]]).T
        hit = (uv.min(1) >= -1e-6) & (uv.sum(1) <= 1.000001)
        dy = a[1] + uv[hit] @ basis[1] - points[hit, 1]
        minima[hit] = np.minimum(minima[hit], dy)
    assert np.isfinite(minima).all()
    return float(minima.min())


def occupants():
    clear("G", "M")
    report = {}
    for key, side, sign, hair in [("G", "L", 1, "Glocks"), ("M", "R", -1, "locks")]:
        meta = RIG["actors"][key]
        root = A(meta["joints"]["root"])
        seat = "seat_" + side
        assert root[0] * sign > 0.3
        pts = triangles(key).reshape(-1, 3)
        assert (sign * pts[:, 0] > 0).all()
        crown = triangles(key, tex=hair).reshape(-1, 3)
        headroom = overhead(crown, triangles("headliner"))
        assert headroom > 0.035
        shoes = triangles(key, tex="elm").reshape(-1, 3)
        for direction in [-1, 1]:
            shoe = shoes[(shoes[:, 0] - root[0]) * direction > 0]
            assert abs(shoe[:, 1].min() - RIG["floor"]) < 1e-6
        # Cushion compression, shoes on carpet and a closed grip are intentional contacts.
        assert len(crossings(triangles(key, tex=key + "weave"), triangles(seat)))
        assert len(crossings(triangles(key, tex=key + "front"), triangles(seat)))
        floor = crossings(triangles(key), triangles("tub"))
        assert np.allclose(floor[:, 1], RIG["floor"], atol=1e-5)
        for part in PARTS:
            if part not in ("G", "M", "tub", seat, "steering"):
                clear(key, part)
        report[meta["name"]] = {
            "hip": root.tolist(),
            "hair_to_liner_m": round(headroom, 5),
            "shoe_y": round(float(shoes[:, 1].min()), 5),
            "seat_contact": True,
            "backrest_contact": True,
        }
    clear("M", "steering")
    grip = crossings(triangles("G", tex="flesh"), triangles("steering"))
    hub = A(PARTS["steering"]["pivot"])
    assert np.isclose(hub[0], RIG["actors"]["G"]["joints"]["root"][0])
    assert (grip[:, 0] < hub[0] - 0.14).any() and (grip[:, 0] > hub[0] + 0.14).any()
    legs = triangles("G", tex="Gweave").reshape(-1, 3)
    local = (legs - hub) @ rx(RIG["steering_tilt"])
    gap = np.hypot(np.linalg.norm(local[:, :2], axis=1) - RIG["steering_radius"], local[:, 2]) - 0.016
    assert gap.min() > 0.01
    report["Gus"].update(both_hands_on_wheel=True, leg_vertices_to_rim_m=round(float(gap.min()), 5))
    return report


def articulation():
    # Compare the runtime transform against separate pivot equations and the parent joints.
    maxima = []
    for i in range(14):
        spin = 31.7 * i
        steer = -24 + i * 48 / 13
        angle = 62 * i / 13
        lift = 48 * i / 13
        c = Controls(spin, steer, angle, angle, lift)
        for s, side in [(1, "L"), (-1, "R")]:
            door = "door_" + side
            for part in [door, "card_" + side, "glass_" + side]:
                pivot = A(PARTS[door]["pivot"])
                expected = (triangles(part) - pivot) @ ry(-s * angle).T + pivot
                assert np.allclose(triangles(part, c), expected)
                if i:
                    for other in (
                        "body",
                        "tub",
                        "dash",
                        "headliner",
                        "glass_fixed",
                        "G",
                        "M",
                        "wheel_front_" + side,
                    ):
                        clear(part, other, c)
            for axle in ("front", "rear"):
                wheel = f"wheel_{axle}_{side}"
                brake = f"brake_{axle}_{side}"
                pivot = A(PARTS[wheel]["pivot"])
                turn = ry(steer if axle == "front" else 0)
                expected = (triangles(wheel) - pivot) @ rx(spin).T @ turn.T + pivot
                assert np.allclose(triangles(wheel, c), expected)
                assert np.allclose(triangles(brake, c), (triangles(brake) - pivot) @ turn.T + pivot)
                assert np.allclose(c.rotation(wheel) @ model.X, turn @ model.X)
                for other in ("body", "tub", brake):
                    clear(wheel, other, c)
        for name in ["boot", "glass_boot"]:
            pivot = A(PARTS["boot"]["pivot"])
            assert np.allclose(triangles(name, c), (triangles(name) - pivot) @ rx(lift).T + pivot)
            if i:
                for other in ("body", "shelf", "tub", "headliner", "G", "M"):
                    clear(name, other, c)
        clear("G", "steering", c, tex="Gweave")
        clear("G", "steering", c, tex="Gfront")
        maxima.append(float(triangles("boot", c)[:, :, 1].max()))
    assert np.all(np.diff(maxima) > 0)
    for side in ("L", "R"):
        single = Controls(door_left=62) if side == "L" else Controls(door_right=62)
        for k in ("L", "R"):
            assert np.allclose(triangles("door_" + k, single), triangles("door_" + k)) == (side != k)
    max_error = 0.0
    for spin in np.arange(0, 361, 5):
        data = coupe.make(Controls(spin, 24 * np.sin(np.radians(spin))), cabin=False).pack()["grain"]
        tyres = data[data[:, 11] == 43, :3]
        for s in (-1, 1):
            for front in (-1, 1):
                patch = tyres[(tyres[:, 0] * s > 0) & (tyres[:, 2] * front > 0)]
                max_error = max(max_error, abs(float(patch[:, 1].min())))
    assert max_error < 1e-6
    return {
        "sweep_samples": 14,
        "door_deg": [0, 62],
        "boot_deg": [0, 48],
        "steer_deg": [-24, 24],
        "spin_deg": [0, 412.1],
        "tyre_contact_samples": 73,
        "max_ground_error_m": max_error,
        "boot_open_height_m": round(maxima[-1], 5),
        "both_doors_open_width_m": float(
            np.ptp(np.vstack(list(coupe.make(Controls(door_left=62, door_right=62)).pack().values()))[:, 0])
        ),
        "method": "Sampled triangle crossings. Shared closed seams excluded. Tyre contacts measured after posing.",
    }


def evidence():
    meta = json.loads((CHECKS / "renders.json").read_text())
    for name, checksum in meta["runtime"].items():
        assert digest(HERE / name) == checksum, name
    assert meta["samples"] == 4 and meta["once"]
    assert set(meta["views"]) == {"exterior", "controls", "wheels", "cabin", "seating", "headlights"}
    for name, shots in meta["views"].items():
        assert len(shots) == 4
        with Image.open(CHECKS / f"{name}_4views.png") as im:
            im.load()
            assert im.size == (1500, 1024)
            for i in range(4):
                x, y = 24 + 732 * (i % 2), 96 + 458 * (i // 2)
                assert np.asarray(im)[y : y + 412, x : x + 720].std() > 12
    movie = CHECKS / "motion.mp4"
    presets.delivery(movie)
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", movie]
        )
    )
    (stream,) = info["streams"]
    assert (stream["width"], stream["height"], stream["r_frame_rate"], stream["nb_read_frames"]) == (
        720,
        1280,
        "30/1",
        "330",
    )
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", movie, "-f", "null", "-"], check=True)
    # Compile and run the standalone hook without the studio, in a translated and rotated shot.
    scope = look.Look(180, episode=coupe.shader(), samplers=coupe.SAMPLERS)
    coupe.upload(scope)
    off = A([3.0, 0.2, -1.0])
    rot = ry(37)
    cam = (off + rot @ [0, 1.72, 3.2], off + rot @ [0, 1.01, 0], 63)
    common = {"mode": 0, "cabin": 0, "time": 0.0}
    a = scope.render(coupe.layers(pos=off, rot=rot), cam, common)
    b = coupe.through_glass(scope, cam, pos=off, rot=rot, common=common)
    assert scope.ctx.error == "GL_NO_ERROR" and np.abs(a.astype(float) - b).mean() > 1.0
    return {
        "renderer": meta["renderer"],
        "engine": "engine/look.py",
        "sheets": len(meta["views"]),
        "samples": 4,
        "movie": "330 decoded frames / 720 x 1280 / 30 fps / silent",
        "standalone_render": True,
    }


def main():
    assert __debug__, "Run without -O"
    report = {"package": package(), "seating": occupants(), "controls": articulation(), "renders": evidence()}
    report["files"] = {
        str(p.relative_to(HERE)): digest(p)
        for p in sorted(HERE.rglob("*"))
        if p.is_file() and p.name != "validation.json" and "__pycache__" not in p.parts
    }
    (CHECKS / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print("PASS Part 17 coupe", report["package"]["triangles"], report["seating"], report["renders"])


if __name__ == "__main__":
    main()
