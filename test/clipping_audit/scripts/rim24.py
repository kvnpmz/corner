"""How close Part 24's glass hand comes to the glass rim in the approved film."""
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("mesh_checks", "/workspace/archive/python-corner/corner/engine/mesh_checks.py")
mc = importlib.util.module_from_spec(spec)
sys.modules["mesh_checks"] = mc
spec.loader.exec_module(mc)

import numpy as np

import blocking as b
import play
from model import Mesh, col

RIM = [(.103, .044), (.11, .045), (.111, .041), (.078, .04)]


def rim(f, drop=0.0):
    m = Mesh()
    a, r = b.glass(f)
    with m.at(np.asarray(a) - [0, drop, 0], r):
        m.lathe([0, 0, 0], RIM, list(map(col, ['9c765e', 'fff2c4', 'bfa373', '6b3818'])), 'metal', 12, .28, 42)
    return m


def main():
    play.data()
    play.make_cast(reuse_maps=True)
    rows = []
    for f in range(772, 905):
        if "I" not in play.cut[f]["visible"]:
            continue
        pose, mesh = play.person("I", f)
        hand = mc.hands(mesh, play.cast["I"])
        points = np.vstack([v[:, :3] for v in hand])
        tris, normals = mc._facing(rim(f))
        gap = np.abs(mc._signed(points, tris, normals)).min()
        hit = mc.penetration(hand, rim(f))
        rows.append((f, gap, hit["depth"] if hit else 0.0))
    gaps = np.array([r[1] for r in rows])
    print("frames", rows[0][0], "to", rows[-1][0], "smallest gap", f"{gaps.min() * 1000:.2f} mm at",
          rows[int(gaps.argmin())][0], "crossing frames", sum(r[2] > 0 for r in rows))
    for f, gap, depth in rows[::6] + [r for r in rows if r[0] >= 890]:
        print(f, f"{gap * 1000:.2f} mm", f"{depth * 1000:.2f} mm")


if __name__ == "__main__":
    main()
