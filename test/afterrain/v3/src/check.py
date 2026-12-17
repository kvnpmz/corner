"""Check submitted character triangles, shared joins and all 180 film frames."""

import subprocess
import sys
from collections import Counter

import cv2 as cv
import numpy as np
from tailoring import N

import actor
from model import Mesh, data, root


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


def motion():
    faces = None
    for frame in range(180):
        m = Joins()
        actor.draw(m, frame / 30)
        batches = m.pack()
        vertices = np.concatenate(list(batches.values()))
        assert np.isfinite(vertices).all(), frame
        triangles = vertices[:, :3].reshape(-1, 3, 3).astype(float)
        assert len(triangles) == 7500, (frame, len(triangles))
        a, b, c = triangles.transpose(1, 0, 2)
        assert np.all(np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-12), frame
        ordered = triangles[np.arange(len(triangles))[:, None],
                            np.lexsort(triangles.transpose(2, 0, 1))]
        assert len(np.unique(ordered, axis=0)) == len(triangles), frame
        counts = {k: len(v) // 3 for k, v in batches.items()}
        head, knit, coat = (m.positions[tex] for tex in ("head", "rib", "shell"))
        for a, b in ((head[-N:], knit[:N]), (knit[-N:], coat[:N])):
            assert np.max(np.abs(a - b)) < 1.0e-9, frame
        if faces is None:
            m.check_boundaries("head", [N])
            m.check_boundaries("rib", [N, N])
            m.check_boundaries("shell", [20, 20, N, 60])
            faces = m.faces
            expected = counts
        else:
            assert counts == expected, frame
            assert all(np.array_equal(faces[k], m.faces[k]) for k in faces), frame
    print("180 poses, 7,500 distinct non-degenerate triangles each", counts)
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


def movie(file, width, height):
    assert sound(file) == sound(data / "Harbour.m4a")
    decoder = cv.VideoCapture(str(file))
    assert decoder.get(cv.CAP_PROP_FPS) == 30
    previous = None
    for frame in range(180):
        ok, im = decoder.read()
        assert ok and im.shape[:2] == (height, width), frame
        assert previous is None or not np.array_equal(previous, im), frame
        previous = im
    assert not decoder.read()[0]
    decoder.release()
    print(file.name, width, height, "180 frames at 30 fps, audio intact")


if __name__ == "__main__":
    motion()
    if "--mesh-only" in sys.argv:
        sys.exit(0)
    movie(root.parent / "Stella_v3.mp4", 720, 1280)
    comparison = root.parent / "Stella_v3_comparison.mp4"
    if comparison.exists():
        movie(comparison, 1440, 810)
