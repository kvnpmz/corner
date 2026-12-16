"""Check submitted character triangles, shared joins and both finished films."""

import subprocess
import sys
from collections import Counter

import cv2 as cv
import numpy as np

import actor
import motion as rigging
from model import Mesh, data, root
from tailoring import N


class Joins(Mesh):
    def __init__(self):
        super().__init__()
        self.positions = {}
        self.faces = {}

    def mesh(self, p, f, uv, c, tex="grain", soft=0, spec=0, n=None):
        if tex in ("head", "rib", "shell"):
            self.positions[tex] = p @ self.rot.T + self.pos
            self.faces[tex] = f
        super().mesh(p, f, uv, c, tex, soft, spec, n)

    def check_boundaries(self, part, expected):
        edges = [(i, j) for row in self.faces[part] for i, j in zip(row, np.roll(row, -1))]
        assert len(edges) == len(set(edges))
        counts = Counter(tuple(sorted(edge)) for edge in edges)
        assert max(counts.values()) == 2
        rim = {i: j for i, j in edges if counts[tuple(sorted((i, j)))] == 1}
        loops = []
        while rim:
            start = next(iter(rim))
            k, length = start, 0
            while k in rim:
                k = rim.pop(k)
                length += 1
            assert k == start
            loops.append(length)
        assert sorted(loops) == expected, (part, loops)


def motion(studio):
    faces = None
    length = 375 if studio else 180
    max_join = 0.0
    max_drift = 0.0
    for frame in range(length):
        m = Joins()
        pose = actor.draw(m, frame / 30, studio)
        assert pose["P"].keys() == pose["R"].keys() == rigging.rig.bones.keys()
        if studio and frame < 96:
            for _, side in rigging.SIDES:
                target, _ = rigging.stride(frame / 30, side)
                drift = np.linalg.norm(pose["P"]["foot." + side] - target)
                max_drift = max(max_drift, drift)
                assert drift < 1e-6, (frame, side, drift)
        batches = m.pack()
        vertices = np.concatenate(list(batches.values()))
        assert np.isfinite(vertices).all(), frame
        triangles = vertices[:, :3].reshape(-1, 3, 3).astype(float)
        assert len(triangles) == 7500, (frame, len(triangles))
        a, b, c = triangles.transpose(1, 0, 2)
        assert np.all(np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-12), frame
        ordered = triangles[
            np.arange(len(triangles))[:, None], np.lexsort(triangles.transpose(2, 0, 1))
        ]
        assert len(np.unique(ordered, axis=0)) == len(triangles), frame
        counts = {k: len(v) // 3 for k, v in batches.items()}
        if studio:
            assert abs(float(batches["elm"][:, 1].min())) < 1e-6, frame
            if frame >= 96:
                for part in ("flesh", "shell"):
                    verts = batches[part][:, :3]
                    top = verts[
                        (verts[:, 0] > 0.288) & (verts[:, 2] > -0.296) & (verts[:, 2] < 0.548)
                    ]
                    assert not len(top) or top[:, 1].min() >= 0.76599, (frame, part)
            if 280 <= frame <= 306:
                center = rigging.mug(frame / 30)
                tips = batches["flesh"][:, :3]
                q = tips[(tips[:, 1] < 0.881) & (tips[:, 1] > 0.766)]
                distance = np.linalg.norm(q[:, [0, 2]] - center[[0, 2]], axis=1).min()
                assert abs(distance - 0.049) < 0.002, (frame, distance)
        head, knit, coat = (m.positions[tex] for tex in ("head", "rib", "shell"))
        for a, b in ((head[-N:], knit[:N]), (knit[-N:], coat[:N])):
            max_join = max(max_join, float(np.max(np.abs(a - b))))
            assert max_join < 1e-9, frame
        if faces is None:
            m.check_boundaries("head", [N])
            m.check_boundaries("rib", [N, N])
            m.check_boundaries("shell", [20, 20, N, 60])
            faces = m.faces
            expected = counts
        else:
            assert counts == expected, frame
            assert all(np.array_equal(faces[k], m.faces[k]) for k in faces), frame
    print(length, "poses, 7,500 distinct non-degenerate triangles each", counts)
    print("Maximum join error, metres", max_join, "maximum walking IK error, metres", max_drift)
    print(
        "All poses keep the knitted band attached at both edges and the coat closed across the shoulders."
    )


def sound(file):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(file),
            "-map",
            "0:a",
            "-c",
            "copy",
            "-f",
            "hash",
            "-hash",
            "sha256",
            "-",
        ]
    )


def movie(file, width, height, length=180, track="Harbour.m4a"):
    assert sound(file) == sound(data / track)
    decoder = cv.VideoCapture(str(file))
    assert decoder.get(cv.CAP_PROP_FPS) == 30
    previous = None
    for frame in range(length):
        ok, im = decoder.read()
        assert ok and im.shape[:2] == (height, width), frame
        assert previous is None or not np.array_equal(previous, im), frame
        previous = im
    assert not decoder.read()[0]
    decoder.release()
    print(file.name, width, height, length, "frames at 30 fps, audio intact")


if __name__ == "__main__":
    motion(False)
    motion(True)
    if "--mesh-only" in sys.argv:
        sys.exit(0)
    movie(root / "proof/Stella_v4.mp4", 720, 1280)
    movie(root / "Stella_v4_comparison.mp4", 1440, 1344)
    movie(root / "Stella_v4_test.mp4", 720, 1280, 375, "Cabin.m4a")
