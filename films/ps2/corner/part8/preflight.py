"""Inspect the posed wedding meshes and drive-through contacts."""

import numpy as np


def frames(play):
    return [
        play.T(k, o)
        for k, o in [
            ("wait", 6),
            ("what", -8),
            ("double", 52),
            ("buns", 1),
            ("he", 2),
            ("receipt", -37),
            ("frame", 19),
            ("grandma", 2),
            ("suit", -5),
            ("cab", 12),
        ]
    ] + [
        play.T("back", t - 33 if t < -77 else t)
        for t in (-288, -240, -217, -180, -173, -157, -138, -119, -109, -91, -60, -46, -26, -20, 71)
    ]


def blocking(p, f):
    t = p.service(f)
    sh = p.cut[f]
    assert sh["start"] <= f < sh["end"]
    x, a = p.travel(f)
    if f <= p.T("receipt", -66):
        assert np.allclose(x, [-1.36, 0, 0])
    if p.T("receipt", 2) <= f and t <= -287:
        assert abs(x[2] - 4.85) < 1e-6
    if t >= -240:
        assert np.allclose(x, [0, 0, p.Z]) and abs(a) < 1e-7
    assert p.lead(f) - x[2] > 4.1
    if f:
        delta = x - p.travel(f - 1)[0]
        assert 0 <= delta[2] < 0.16
    inv = p.owners(t)
    assert inv["singles"] == 3 and inv["double"] and inv["bag"]
    if -198 <= t <= -46:
        assert p.opening(f) == 1
        P = p.bagpos(t)
        if P[0] > 0.7:
            assert P[1] - 0.129 > 0.861 and abs(P[2]) < 0.42
    if -40 <= t < -10:
        assert p.opening(f) == 1 and p.meal(t)[1] - 0.053 > 0.82
    if t >= -46:
        row = p.curves["M"][f]
        H, R = np.array(row[:3]), p.rot(*row[3:6])
        assert np.allclose((p.ticket(t, H, R) - H) @ R, [-0.106, -0.313, 0.047])
    if -198 < t <= -113:
        assert np.linalg.norm(p.bagpos(t) - p.bagpos(t - 1)) < 0.076
    if -40 < t < 0:
        assert np.linalg.norm(p.meal(t) - p.meal(t - 1)) < 0.067


def contacts(p, w, f, arms):
    t = p.service(f)
    for s, (S, E, W) in zip([-1, 1], arms):
        assert 0.09 < np.linalg.norm(S - E) < 0.43 and 0.09 < np.linalg.norm(E - W) < 0.43, (
            f,
            w,
            s,
            S,
            E,
            W,
        )
        if w == "G" and t < (-242 if s == 1 else -171):
            assert np.allclose(W, p.wheelwrist(s, p.steer(f)), atol=1e-6)
        if w == "G" and s == 1 and -180 <= t <= -158:
            assert np.allclose(W, p.bagpos(t) + [-0.122, -0.073, -0.049])
        if w == "G" and s == 1 and t >= -26:
            assert np.allclose(W, p.meal(t) + [-0.091, -0.094, -0.011])
        if w == "G" and s == -1 and -158 <= t <= -138:
            assert np.allclose(W, p.bagpos(t) + [-0.091, -0.17, -0.011])
        if w == "M" and -135 <= t < -118:
            assert np.allclose(W, p.bagpos(t) + [0.125 * s, -0.084, -0.049])
        if w == "M" and s == 1 and -52 <= t <= -46:
            assert W[2] > p.curves[w][f][2] + 0.065
        if w == "M" and s == 1 and -109 <= t <= -53:
            row = p.curves[w][f]
            pos = p.ticket(t, np.array(row[:3]), p.rot(*row[3:6]))
            assert np.allclose(W, pos + [0.145, -0.015, 0])


def eye_masks():
    """Sclera and iris sampling masks for the 384-pixel eye texture, without pupil or catchlights."""
    y, x = (np.mgrid[:384, :384] - 192) / 192
    r = np.hypot(x, y)
    catch = ((x + 0.115) ** 2 + (y + 0.14) ** 2 < 0.062**2) | (
        (x - 0.152) ** 2 + (y - 0.081) ** 2 < 0.024**2
    )
    return r >= 0.38, (r >= 0.22) & (r < 0.33) & ~catch


def eye_colour(rgb, w):
    """Check the shared red sclera and this character's normal iris, with usable pupils and reflections."""
    assert rgb.shape == (384, 384, 3) and w in "MGD"
    assert rgb[192, 192].max() < 30, "lost pupil"
    assert rgb[165, 170].min() >= 190, "lost catchlight"
    sclera_mask, iris_mask = eye_masks()
    sclera = rgb[sclera_mask].astype(float).mean(axis=0)
    assert sclera[0] > 175 and sclera[1] < 80 and sclera[2] < 80, "pale sclera"
    assert sclera[0] - max(sclera[1:]) > 90, "pale sclera"
    iris = rgb[iris_mask].astype(float).mean(axis=0)
    red, green, blue = iris
    if w == "M":
        assert 0.60 <= green / red <= 0.90 and 0.35 <= blue / red <= 0.60, "red iris"
    elif w == "G":
        assert blue > green > red and 1.30 <= green / red <= 1.70 and 1.55 <= blue / red <= 1.95, "red iris"
    else:
        assert green > red and green > blue and 1.35 <= green / red <= 1.80 and 0.75 <= blue / red <= 1.05, "red iris"


def cast_eyes(w):
    from stage import textures
    pair = []
    for k in ("2","3"):
        t = textures[w+k]
        pixels = np.frombuffer(t.read(), dtype=np.uint8).reshape(384,384,4)[:,:,:3]
        eye_colour(pixels, w)
        pair.append(pixels)
    assert np.array_equal(*pair), "unequal eye textures"
    return pair[0]


def properties(play, st):
    from functools import lru_cache

    @lru_cache(maxsize=1)
    def eyes():
        sclera, iris = eye_masks()
        marv, gus = cast_eyes("M"), cast_eyes("G")
        assert np.array_equal(marv[sclera], gus[sclera]), "different cast sclera"
        assert not np.array_equal(marv[iris], gus[iris]), "shared iris"

    def wedding(frame):
        eyes()
        for actor in "MG":
            mesh = play.Batch()
            arms = play.person(mesh, actor, frame)
            contacts(play, actor, frame, arms)
            for k in ("2", "3"):
                eye = np.concatenate(mesh.parts[actor+k, 2][0])
                assert np.isfinite(eye).all() and eye[:,8].min() >= 0.99, "red channel suppressed"
            x = -0.42 if actor == "M" else 0.42
            for i, side in enumerate([-1, 1]):
                leg = play.Batch()
                play.trouser(leg, actor, x, side)
                geo = np.concatenate([part for v, _, _ in leg.parts.values() for part in v])[:, :3]
                assert 0.269 <= geo[:, 1].min() <= 0.272 and 0.565 < geo[:, 1].max() < 0.606
                assert abs(geo[:, 0] - x).max() < 0.23 and geo[:, 2].max() < 0.49
                assert np.linalg.norm(geo - play.curves[actor][frame][:3], axis=1).min() < 0.56

            count = sum(index.size // 3 for _, faces, _ in mesh.parts.values() for index in faces)
            if actor in "MG":
                assert 7000 <= count <= 8500, (frame, actor, count)
            assert all(not t.endswith("print") for t, _ in mesh.parts), (frame, actor, "casual print")
            vertices = np.concatenate(mesh.parts["letters", 0][0])
            xyz, uv = vertices[:, :3], vertices[:, 6:8]
            assert np.isfinite(vertices).all()
            assert np.ptp(uv, axis=0).min() > 0.98, (actor, frame, "cropped tie")
            # The 12 rings run from knot to tip, with five vertices across
            # each row. Only the bottom row slopes up toward both corners.
            # A range or correlation alone misses translation and wrapping.
            assert uv.shape == (60, 2), (actor, frame, "blade topology")
            assert uv.min() >= -1e-6 and uv.max() <= 1 + 1e-6, (actor, frame, "shifted tie")
            grid = uv.reshape(12, 5, 2)
            assert np.allclose(grid[:, :, 0], np.linspace(0, 1, 5), atol=1e-6, rtol=0), (
                actor,
                frame,
                "horizontal registration",
            )
            assert np.corrcoef(-xyz[:, 1], uv[:, 1])[0, 1] > 0.99, (actor, frame, "upside down tie")
            # Recover depth down the moving shirt in torso space. Its set
            # distance from the collar is independent of the transverse sway.
            row = play.curves[actor][frame]
            local = (xyz - np.asarray(row[:3])) @ play.rot(*row[3:6])
            expected_v = (-local[:, 1] - 0.108) / 0.328
            assert np.allclose(uv[:, 1], expected_v, atol=2e-6, rtol=0), (
                actor,
                frame,
                "vertical registration",
            )
            # Left-to-right across the visible silk must preserve the texture orientation.
            assert np.corrcoef(xyz[:, 0], uv[:, 0])[0, 1] > 0.86, (actor, frame, "mirrored or twisted")

    return {
        "wardrobe.wedding": (st.integers(0, play.N - 1), wedding),
        "lane.service": (st.integers(0, play.N - 1), lambda f: blocking(play, f)),
    }
