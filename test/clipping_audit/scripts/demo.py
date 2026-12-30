"""Run the new shared clearance sweep on an archived episode, before and after known issues.

Launch through the frozen tree's episode runner. The new mesh_checks module is loaded from the
live engine without touching the frozen copy, so the direction receipt still matches.
"""
from functools import partial
import importlib.util
import json
import os
import sys
import time

spec = importlib.util.spec_from_file_location("mesh_checks", "/workspace/archive/python-corner/corner/engine/mesh_checks.py")
mc = importlib.util.module_from_spec(spec)
sys.modules["mesh_checks"] = mc
spec.loader.exec_module(mc)

import numpy as np

import play
from model import Mesh

N = int(os.environ["CORNER_SLOT"].rsplit("part", 1)[1])
OUT = "/workspace/test/clipping_audit/results"


def report(name, result, shown=8):
    lines = mc.findings(result)
    print(f"--- Part {N} {name}: {len(lines)} findings")
    print("    " + mc.headline(result))
    for line in lines[:shown]:
        print("    FAIL", line)
    if len(lines) > shown:
        print(f"    ... {len(lines) - shown} more")
    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/part{N}-{name}.json", "w") as handle:
        json.dump(mc.summary(result), handle, indent=1)
    return lines


def hooks():
    import blocking as b

    if N == 22:
        import house
        import tabby

        bowl = mc.triangles(house.room("kitchen"))
        bowl = bowl[(bowl[:, :, 1].min(1) >= -0.00001) & (bowl[:, :, 1].max(1) < 0.072) & (bowl[:, :, 0].min(1) > 0.18)]

        def crossings(f, people):
            shot = play.cut[f]
            if shot["set"] != "kitchen" or "M" not in people:
                return
            pose, mesh = people["M"]
            tin = Mesh()
            house.supper(tin, pose["c"])
            yield "M", mesh, "tin", tin
            t = int(round(pose["c"]["clock"]))
            if shot["id"] == "lane" and t >= 0:
                cat = Mesh()
                tabby.cat(cat, t, tabby.s(t, 171, 177))
                yield "cat", cat, "tin", tin
                yield "cat", cat, "bowl", bowl
                yield "cat", cat, "M", mesh

        return 0.0, crossings
    if N == 23:
        import furniture
        import landing

        room = mc.triangles(landing.room())
        low, high = room.min(1), room.max(1)
        doorway = room[(np.abs(low[:, 0]) >= 0.46) & (np.abs(high[:, 0]) <= 0.70) & (np.abs(low[:, 2]) <= 0.13)
                       & (np.abs(high[:, 2]) <= 0.13) & (high[:, 1] <= 2.5)]

        def crossings(f, people):
            sofa = furniture.sofa(b.action(f))
            yield "sofa", sofa, "door jamb", doorway
            if f >= b.edit(530):
                for k, (pose, mesh) in people.items():
                    yield k, mesh, "sofa", sofa

        return (lambda k, f, v: b.floor(v[:, 2])), crossings
    if N == 24:
        import velvet
        from model import col

        held = {"glass": ("I", 0.040), "card": ("G", 0.005), "wallet": ("M", 0.012)}

        def glass(f, offset, profile, colours):
            m = Mesh()
            a, r = b.glass(f)
            with m.at(np.asarray(a) + offset, r):
                m.lathe([0, 0, 0], profile, list(map(col, colours)), 'metal', 12, .28, 42)
            return m

        def props(f, offset):
            card, wallet, full = Mesh(), Mesh(), Mesh()
            if f < 853:
                a, r = b.card(f)
                with card.at(a, r):
                    card.box([0, 0, 0], [.108, .0017, .069], 'f8f3db', 'grain', 3, -15)
            if b.wallet_visible(f):
                velvet.props(full, f)
                wallet.batches.update({k: full.batches[k] for k in ("elm", "grain") if k in full.batches})
            cup = glass(f, offset, [(0, .04), (.006, .043), (.016, .043), (.022, .041), (.075, .043), (.103, .044),
                                   (.11, .045), (.111, .041), (.078, .04), (.077, 0)],
                        ['625251', 'e8ce97', 'a49181', '6a2f14', 'b65a16', '9c765e', 'fff2c4', 'bfa373', '6b3818',
                         'dd843a'])
            rim = glass(f, offset, [(.103, .044), (.11, .045), (.111, .041), (.078, .04)],
                        ['9c765e', 'fff2c4', 'bfa373', '6b3818'])
            return dict(glass=cup, card=card, wallet=wallet), rim

        def crossings(f, people, offset=(0.0, 0.0, 0.0)):
            found, rim = props(f, np.asarray(offset))
            for k, (pose, mesh) in people.items():
                if k == "D":
                    continue
                both = mc.hands(mesh, play.cast[k])
                for name, prop in found.items():
                    if not len(mc.triangles(prop)):
                        continue
                    holder, allow = held[name]
                    yield (f"{k} hands", both, name, prop, allow) if k == holder else (f"{k} hands", both, name, prop)
                if k == "I":
                    yield "I hands", both, "glass rim", rim

        crossings.props = props
        return (lambda k, f, v: b.DECK if k == "D" else 0.0), crossings
    raise SystemExit(f"no hooks for Part {N}")


def known_issue(floor, crossings):
    """Recreate each part's recorded near-miss as a measured offset."""
    import blocking as b

    if N == 22:
        def shifted(f, people):
            for first, left, second, right in crossings(f, people):
                if first == "M" and second == "tin" and f >= 1344:
                    c = people["M"][0]["c"]
                    inward = b.metal(c)[4][:, 1] * 0.00075
                    hands = [v.copy() for v in mc.hands(left, play.cast["M"])]
                    for v in hands:
                        v[:, :3] += inward
                    yield "M hands moved 0.75 mm to the ring", hands, second, right
                else:
                    yield first, left, second, right

        return "ring-0.75mm", floor, shifted
    if N == 23:
        def shifted(f, people):
            for first, left, second, right in crossings(f, people):
                if first == "sofa" and second == "door jamb":
                    moved = {k: v.copy() for k, v in left.items()}
                    for v in moved.values():
                        v[:, 0] += 0.0254
                    yield "sofa moved an inch to the jamb", moved, second, right
                else:
                    yield first, left, second, right

        return "jamb-inch", floor, shifted
    if N == 24:
        def shifted(f, people):
            offset = np.zeros(3)
            if 807 <= f <= 834 and "I" in people:
                rim = crossings.props(f, offset)[1]
                points = np.vstack([v[:, :3] for v in mc.hands(people["I"][1], play.cast["I"])])
                tris, normals = mc._facing(rim)
                gap = np.abs(mc._signed(points, tris, normals))
                p = points[gap.argmin()]
                near = mc._closest(np.repeat(p[None], len(tris), 0), tris)
                q = near[np.linalg.norm(near - p, axis=1).argmin()]
                offset = (p - q) / np.linalg.norm(p - q) * (gap.min() + 0.003)
            yield from crossings(f, people, offset)

        return "rim-3mm-into-hand", floor, shifted


def main():
    only = set(os.environ.get("DEMO_ONLY", "automatic declared known sunk").split())
    play.data()
    started = time.monotonic()
    play.make_cast(reuse_maps=True)
    print(f"Part {N}: {play.N} frames, cast {sorted(play.cast)}, cast built in {time.monotonic() - started:.1f} s")
    if "automatic" in only:
        report("automatic", mc.sweep(play))
    floor, crossings = hooks()
    if "declared" in only:
        report("declared", mc.sweep(play, floor=floor, crossings=crossings))
    name, floor, shifted = known_issue(floor, crossings)
    if "known" in only:
        report(name, mc.sweep(play, floor=floor, crossings=shifted))
    if "sunk" not in only:
        return
    sink = play.cut[300]["visible"][0]
    original = play.person

    def lowered(k, f, batch_type=Mesh):
        pose, mesh = original(k, f, batch_type)
        if k == sink and 300 <= f < 310:
            level = partial(floor, k, f) if callable(floor) else floor
            drop = mc.examine(pose, mesh, play.cast[k].design["maps"], floor=level)["sole"] + 0.004
            for batch in mesh.batches.values():
                for v in batch:
                    v[:, 1] -= drop
        return pose, mesh

    play.person = lowered
    try:
        report("sunk-4mm", mc.sweep(play, frames=range(280, 330), floor=floor, crossings=crossings))
    finally:
        play.person = original


if __name__ == "__main__":
    main()
