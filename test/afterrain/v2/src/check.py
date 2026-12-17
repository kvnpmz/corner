"""Check shared joins and timing at all 180 poses."""

import subprocess
from collections import Counter

import cv2 as cv
import numpy as np
from tailoring import N

import actor
from model import Mesh, data, root


class Joins(Mesh):
    def mesh(self, p, f, uv, c, tex="grain", soft=0, spec=0, n=None):
        if tex in ("head", "rib", "shell"):
            assert np.isfinite(p).all()
            self.batches[tex] = p @ self.rot.T + self.pos
            if tex == "shell":
                self.faces = f

    def check_boundaries(self):
        # The only exposed edges are the neck, the two cuffs and the hem.
        edges = [(i, j) for row in self.faces for i, j in zip(row, np.roll(row, -1))]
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
        assert sorted(loops) == [20, 20, 60, 2 * N]


def motion():
    faces = None
    for frame in range(180):
        m = Joins()
        actor.draw(m, frame / 30)
        head, knit, coat = (m.batches[tex] for tex in ("head", "rib", "shell"))
        for a, b in ((head[-N:], knit[:N]), (knit[-N:], coat[:N])):
            assert np.max(np.abs(a - b)) < 1.0e-9, frame
        if faces is None:
            m.check_boundaries()
            faces = m.faces
        else:
            assert np.array_equal(faces, m.faces), frame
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
    movie(root.parent / "Stella_v2.mp4", 720, 1280)
    comparison = root.parent / "Stella_v2_comparison.mp4"
    if comparison.exists():
        movie(comparison, 1440, 810)
