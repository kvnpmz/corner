"""Budget and garment invariants for Dress Code, evaluated on the live mesh."""

import numpy as np


def frames(play):
    return [
        play.T("shout", 4),
        play.T("hello", 54),
        play.start["hangup"] + 7,
        play.start["drop"] + 11,
        play.cat_in + 9,
        play.cat_in + 25,
        play.start["hours"] - 1,
        play.start["hours"] + 13,
        play.start["hours"] + 52,
        play.start["noon"] + 9,
        play.wake_origin + 30,
        play.wake_origin + 40,
        play.wake_origin + 49,
        play.T("food", -14),
        play.T("yeah", 4),
        play.T("done", -16),
        play.T("done", -4),
        play.T("both", 10),
        play.start["straight"] + 26,
        play.start["double"] + 18,
    ]


def properties(play, st):
    def wedding(frame):
        for actor in "MG":
            mesh = play.Batch()
            play.person(mesh, actor, frame)
            count = sum(index.size // 3 for _, faces, _ in mesh.parts.values() for index in faces)
            if actor == "M":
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

    return {"wardrobe.wedding": (st.integers(play.start["straight"], play.N - 1), wedding)}
