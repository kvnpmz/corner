"""Count actual submitted character triangles, with the mug and snow kept separate."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
import scene
from model import Mesh, np


def audit():
    counts = []
    for f in range(150):
        t = f / 30
        m = Mesh(compact=True)
        scene.character(m, t, scene.action(t))
        parts = m.pack()
        verts = np.concatenate(list(parts.values()))
        a, b, c = verts.reshape(-1, 3, 12)[:, :, :3].transpose(1, 0, 2).astype(float)
        assert np.all(np.isfinite(verts))
        assert np.all(np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-12)
        counts.append(len(a))
    print("Frames", len(counts), "min/max triangles", min(counts), max(counts))
    print("Head and neck", len(parts["skin"]) // 3)
    assert min(counts) == max(counts) == 7500


if __name__ == "__main__":
    audit()
