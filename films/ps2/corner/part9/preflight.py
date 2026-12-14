"""Wedding-specific probes, run by the workspace video checker."""

import numpy as np
from functools import lru_cache
import json, hashlib
from pathlib import Path


def frames(p):
    return [
        p.start[k] + d
        for k, d in [
            ("arrival", 1),
            ("arrival", 36),
            ("stride", 19),
            ("guest", 24),
            ("sisters", 32),
            ("notice", 16),
            ("eat", 21),
            ("seat", 28),
            ("find", 32),
            ("heart", 47),
            ("give", 13),
            ("give", 17),
            ("give", 26),
            ("weight", 16),
            ("axis", 22),
            ("meet", 22),
            ("meet", 30),
            ("lift", 3),
            ("lift", 10),
        ]
    ] + [p.N - 8, p.N - 6]


def eye_masks():
    y, x = (np.mgrid[:384, :384] - 192) / 192
    r = np.hypot(x, y)
    catch = ((x + 0.115) ** 2 + (y + 0.14) ** 2 < 0.062**2) | ((x - 0.152) ** 2 + (y - 0.081) ** 2 < 0.024**2)
    return r >= 0.35, (r >= 0.193) & (r < 0.35) & ~catch


@lru_cache(None)
def contract():
    import runpy
    import paint

    # Resolve pinned paint against the same local Part 7 control, including after restore.
    ref = runpy.run_path("part9/reference/paint_approved.py")
    assert ref["SCLERA_RETURN"] == 0.28
    return np.asarray(ref["eyes"]("M")), json.load(open("part9/reference/irises.json"))


def eye_colour(rgb, w):
    import paint

    assert rgb.shape == (384, 384, 3)
    assert rgb[192, 192].max() < 30, "lost pupil"
    assert rgb[165, 170].min() >= 190 and rgb[208, 221, 0] > 133, "lost catchlight"
    shell, iris = eye_masks()
    ref, scheme = contract()
    assert list(paint.IRIS[w]) == scheme[w]
    assert np.array_equal(rgb[shell], ref[shell]), "changed or pale sclera"
    assert np.array_equal(rgb[~(shell | iris)], ref[~(shell | iris)]), "pupil or reflections"
    assert np.array_equal(rgb[iris], np.asarray(paint.eyes(w))[iris]), "wrong iris"
    assert np.array_equal(rgb[iris], ref[iris]) if w == "M" else not np.array_equal(rgb[iris], ref[iris])
    r, g, b = rgb[iris].mean(0)
    assert g / r > 0.53 and b / r > 0.28, "red iris"
    if w == "D":
        assert g > r > b
    if w == "G":
        assert b > g > r
    if w == "M":
        assert r > g > b


def cast_eyes(w):
    from stage import textures

    pair = []
    for k in ("2", "3"):
        t = textures[w + k]
        pixels = np.frombuffer(t.read(), dtype=np.uint8).reshape(384, 384, 4)[:, :, :3]
        eye_colour(pixels, w)
        pair.append(pixels)
    assert np.array_equal(*pair), "unequal eye textures"
    return pair[0]


def contacts(p, w, f, arms):
    parcel, bag, double, bouquet = p.positions(f, p.rows_at(f))
    assert np.isfinite(arms).all()
    assert np.linalg.norm(arms[:, 2] - arms[:, 0], axis=1).max() < 0.645, (w, f, arms)
    assert np.max(np.linalg.norm(np.diff(arms, axis=1), axis=2)) < 0.34
    if w == "M":
        np.testing.assert_allclose(arms[1, 2], bag + [0.118, -0.041, -0.049], atol=0.0002)
    if w == "G":
        np.testing.assert_allclose(arms[0, 2], double + [-0.091, -0.094, -0.011], atol=0.0002)
    if w == "D":
        np.testing.assert_allclose(arms[0, 2], bouquet + [0.052, -0.041, -0.049], atol=0.0002)
    if w in "MD" and w in p.owners(f)["single"]:
        sign = 1 if w == "M" else -1
        wrist = arms[0 if sign == 1 else 1, 2]
        assert np.linalg.norm(wrist - (parcel + [sign * 0.099, -0.041, -0.049])) < 0.017, (
            w,
            f,
            wrist,
            parcel,
        )


def sight(p, f):
    def dir(w, i):
        r = p.curves[w][i]
        g = r[16:18] + [1.3, 7]
        v = p.rot(*r[6:9]) @ p.rot(-g[1], g[0], 0)[:, 2]
        return p.eye(r), v

    a, va = dir("G", f)
    b, vb = dir("X", f)
    assert np.linalg.norm(b - a) > 4
    assert p.unit(b - a) @ va > 0.99999 and p.unit(a - b) @ vb > 0.99999
    last_x = p.start["lift"] - 1
    prev, look = dir("X", last_x)
    # The ex is looking up to within one degree of Gus on the outgoing frame.
    assert p.unit(dir("G", last_x)[0] - prev) @ look > np.cos(np.deg2rad(1))
    assert p.cut[last_x]["visible"] == ["X"] and p.cut[f]["visible"] == ["G"]
    for sign, i, v in [(1, p.start["held"] + 30, dir("G", p.start["held"] + 30)[1]),
                       (-1, last_x, look), (1, f, va)]:
        pos, aim, l = p.lenses[i]
        assert sign * (p.unit(np.cross(aim - pos, [0, 1, 0])) @ v) > 0.09


def lift(p, f):
    assert p.start["lift"] - p.start["meet"] == 47 and p.N - p.start["lift"] == 15
    assert p.cut[f]["id"] == "lift" and not p.cut[f]["lines"]
    pose = p.heart_pose(f)
    assert pose is not None and np.isfinite(pose).all() and 0.002 < pose[3] < 0.016
    assert p.heart_pose(p.start["lift"] - 1) is None
    if f > p.start["lift"]:
        assert pose[1] > p.heart_pose(f - 1)[1]
    if f == p.N - 1:
        assert p.curves["G"][f, 13] - p.curves["G"][p.start["lift"], 13] > 0.42
    mesh = p.Batch()
    p.heart_mesh(mesh, pose)
    v = np.concatenate(mesh.parts["", 7][0])[:, :3]
    # Closed bevel. Each edge joins exactly two facets.
    tri = v.reshape(-1, 3, 3)
    from collections import Counter
    edges = Counter(tuple(sorted((tuple(a), tuple(b)))) for face in tri
                    for a, b in zip(face, np.roll(face, 1, axis=0)))
    assert set(edges.values()) == {2}
    pos, aim, lens = p.lenses[f]
    z = p.unit(aim - pos)
    x = p.unit(np.cross(z, [0, 1, 0]))
    y = np.cross(x, z)
    d = v - pos
    xy = np.c_[d @ x, -d @ y] / ((d @ z)[:, None] * np.tan(np.deg2rad(lens / 2)))
    uv = .5 + xy * [8 / 9, .5]
    assert .035 < uv[:, 0].min() and uv[:, 0].max() < .35
    assert .4 < uv[:, 1].min() and uv[:, 1].max() < .91
    return uv


def blocking(p, f):
    s = p.cut[f]
    assert s["start"] <= f < s["end"]
    rows = p.rows_at(f)
    inv = p.owners(f)
    assert inv["bagSingles"] == 2 and inv["bag"] == "M" and inv["double"] == "G"
    assert inv["single"] == ("M" if f < p.start["give"] + 14 else "MD" if f < p.start["give"] + 27 else "D")
    assert inv["receipt"] == "M" and inv["ring"] == "trunk" and inv["bouquet"] == "D"
    parcel, bag, double, posy = p.positions(f, rows)
    assert min(np.linalg.norm(parcel - bag), np.linalg.norm(parcel - double)) > 0.154, (
        f,
        parcel,
        bag,
        double,
    )
    if f:
        diff = p.positions(f - 1, p.rows_at(f - 1))
        assert max(np.linalg.norm(np.subtract([parcel, bag, double, posy], diff), axis=1)) < 0.063, f
    for w in "MG":
        root, feet = p.step(w, f)
        assert min(feet[:, 1]) < 0.0001 and feet[:, 1].min() >= 0
        if f:
            prior = p.step(w, f - 1)[1]
            assert abs(feet - prior).max() < 0.136
            grounded = (prior[:, 1] + feet[:, 1]) < 0.0002
            assert np.allclose(feet[grounded], prior[grounded], atol=0.0007), f
        assert -0.42 <= root[2] <= 5.01
        if f > 200:
            assert 4.8 < root[2] < 5.01
    shown = p.drawlist(f, p.lenses[f])
    assert set(s["visible"]) <= set(shown)
    assert set(s["speakers"]) - set(s["offscreen"]) <= set(s["visible"])
    if s["id"] == "arrival":
        assert len(shown) >= 9
        assert {("register", 10), ("welcome", 10), ("sprig", 27), ("tile", 26)} <= (
            set(p.world.parts) | {(t, m) for t, m, *_ in p.world.gpu}
        )
        assert p.lenses[f][0][2] < -6
    if s["id"] == "guest":
        assert {"C", "J"} <= set(shown) and rows["M"][2] < rows["C"][2]
    if s["id"] == "sisters":
        assert rows["B"][0] < rows["D"][0] < rows["M"][0] and rows["M"][2] > 3.31
    if s["id"] == "axis":
        assert {"X", "G", "S"} <= set(shown)
        # The passing guest walks into the shot from the right, then clears the second camera.
        if f >= s["start"] + 18:
            assert "L" in shown
        if f == s["start"]:
            assert "L" not in shown
    if s["id"] == "find" and f == s["end"] - 1:
        assert "L" not in shown
    if s["id"] == "find":
        assert 0.35 < np.linalg.norm(rows["S"][:3] - rows["X"][:3]) < 0.98
    if f == p.start["give"] + 20:
        assert np.linalg.norm(posy - parcel) > 0.27
        packages = p.Batch()
        p.single(packages, parcel)
        p.burger(packages, double, True, True, .44)
        # Both graphics live on the wrapper UVs. Reject detached label planes.
        assert {("doublePaper", 0), ("singlePaper", 0)} <= set(packages.parts)
        assert not any(t in ("logo", "special") for t, m in packages.parts)
    if f >= p.start["lift"]:
        lift(p, f)
    if f >= p.N - 7:
        sight(p, f)


def costume(p, w, f):
    b = p.Batch()
    arms = p.person(b, w, f)
    contacts(p, w, f, arms)
    count = sum(i.size // 3 for _, indices, _ in b.parts.values() for i in indices)
    assert 5900 < count < 8300, (w, f, count)
    assert not any(t.endswith("print") for t, m in b.parts)
    for k in "23":
        a = np.concatenate(b.parts[w + k, 2][0])
        assert np.isfinite(a).all() and a[:, 8].min() >= 0.99
    if w in "MG":
        blade = np.concatenate(b.parts["letters", 0][0])
        r = p.curves[w][f]
        local = (blade[:, :3] - r[:3]) @ p.rot(*r[3:6])
        assert blade.shape == (60, 11)
        uv = blade[:, 6:8]
        assert np.allclose(uv[:, 0].reshape(12, 5), np.linspace(0, 1, 5), atol=1e-6)
        assert np.allclose(uv[:, 1], (-local[:, 1] - 0.108) / 0.328, atol=3e-6)
        # The tie tapers. Each individual row must agree with the blade profile.
        xx = local[:, 0].reshape(12, 5)
        widths = np.array(
            [0.016, 0.023, 0.033, 0.041, 0.047, 0.058, 0.061, 0.063, 0.064, 0.064, 0.064, 0.064]
        )
        assert np.allclose((xx[:, 4] - xx[:, 0]) / 2, widths, atol=3e-6)
        assert all(np.corrcoef(x, np.arange(5))[0, 1] > 0.999 for x in xx)
        assert local[:, 2].min() > 0.085
        assert np.linalg.norm(p.footprints(w, f, r) - r[:3], axis=1).max() < 1.77
    if w in p.women:
        dress = np.concatenate(b.parts["silk", 23][0])
        assert dress[:, 1].min() > 0.002 and dress[:, 1].min() < 0.12, (w, f, dress[:, 1].min())


def properties(p, st):
    @lru_cache(None)
    def maps():
        hashes = set()
        for w in p.cast:
            a = cast_eyes(w)
            hashes.add(hashlib.sha256(a.tobytes()).digest())
        assert len(hashes) == len(p.cast)

    def wedding(f):
        maps()
        for w in "MG":
            costume(p, w, f)

    def others(pair):
        costume(p, *pair)

    def floating_heart(f):
        lift(p, f)

    return {
        "wardrobe.wedding": (st.integers(0, p.N - 1), wedding),
        "wedding.cast": (st.tuples(st.sampled_from(list(p.cast)[2:]), st.integers(0, p.N - 1)), others),
        "garden.blocking": (st.integers(0, p.N - 1), lambda f: blocking(p, f)),
        "single.transfer": (
            st.integers(p.start["give"], p.start["give"] + 52),
            lambda f: [costume(p, w, f) for w in "MD"] and None,
        ),
        "final.lift": (st.integers(p.start["lift"], p.N - 1), floating_heart),
        "final.recognition": (st.integers(p.N - 7, p.N - 1), lambda f: sight(p, f)),
    }


def check_frame(p, f, image):
    blocking(p, f)
    assert np.std(np.asarray(image.convert("L"))) > 13
    if p.cut[f]["id"] == "arrival":
        a = np.asarray(image, dtype=float)
        assert ((a[:, :, 0] - a[:, :, 1] > 39) & (a[:, :, 2] > 88)).sum() > 60
    if f >= p.start["lift"] + 2:
        uv = lift(p, f)
        x, y = np.floor(uv.min(axis=0) * image.size).astype(int)
        r, b = np.ceil(uv.max(axis=0) * image.size).astype(int)
        pixels = np.asarray(image.crop((x, y, r, b)), float)
        assert np.mean((pixels[:, :, 0] > 164) & (pixels[:, :, 1] < 99)) > 0.36, "lost heart"
