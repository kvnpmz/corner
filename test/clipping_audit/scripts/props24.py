"""Split Part 24's hand and prop findings by prop and by hand, at the frames the sweep flagged."""
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("mesh_checks", "/workspace/archive/python-corner/corner/engine/mesh_checks.py")
mc = importlib.util.module_from_spec(spec)
sys.modules["mesh_checks"] = mc
spec.loader.exec_module(mc)

import numpy as np

import blocking as b
import play
import velvet
from model import Mesh, col


def card(f):
    m = Mesh()
    if f < 853:
        a, r = b.card(f)
        with m.at(a, r):
            m.box([0, 0, 0], [.108, .0017, .069], 'f8f3db', 'grain', 3, -15)
    return m


def glass(f):
    m = Mesh()
    a, r = b.glass(f)
    with m.at(a, r):
        m.lathe([0, 0, 0], [(0, .04), (.006, .043), (.016, .043), (.022, .041), (.075, .043), (.103, .044),
                            (.11, .045), (.111, .041), (.078, .04), (.077, 0)],
                list(map(col, ['625251', 'e8ce97', 'a49181', '6a2f14', 'b65a16', '9c765e', 'fff2c4', 'bfa373',
                               '6b3818', 'dd843a'])), 'metal', 12, .28, 42)
    return m


def wallet(f):
    m = Mesh()
    if b.wallet_visible(f):
        full = Mesh()
        velvet.props(full, f)
        for name in ("elm", "grain"):
            if name in full.batches:
                m.batches[name] = full.batches[name]
    return m


def main():
    play.data()
    play.make_cast(reuse_maps=True)
    frames = [int(x) for x in sys.argv[1:]] or [780, 800, 813, 830, 860, 876, 894, 1260, 1280, 1453, 1527]
    for f in frames:
        visible = play.cut[f]["visible"]
        for k in visible:
            if k == "D":
                continue
            pose, mesh = play.person(k, f)
            try:
                both = mc.hands(mesh, play.cast[k])
            except ValueError:
                continue
            for side, hand in zip("ab", both):
                for name, prop in (("card", card(f)), ("glass", glass(f)), ("wallet", wallet(f))):
                    if not len(mc.triangles(prop)):
                        continue
                    hit = mc.penetration([hand], prop)
                    if hit:
                        centre = hand[:, :3].mean(0)
                        print(f"frame {f} shot {play.cut[f].get('id')} {k} hand {side} centre "
                              f"{np.round(centre, 3).tolist()} x {name}: {mc.crossing_text(hit)}")


if __name__ == "__main__":
    main()
