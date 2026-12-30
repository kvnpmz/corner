"""Locate the lowest shoe vertices on chosen frames and the set's floor there."""
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("mesh_checks", "/workspace/archive/python-corner/corner/engine/mesh_checks.py")
mc = importlib.util.module_from_spec(spec)
sys.modules["mesh_checks"] = mc
spec.loader.exec_module(mc)
import numpy as np
import play

play.data()
play.make_cast(reuse_maps=True)
for f in map(int, sys.argv[1:]):
    shot = play.cut[f]
    for k in shot["visible"]:
        pose, mesh = play.person(k, f)
        maps = play.cast[k].design["maps"]
        shoes = np.vstack(mesh.batches[maps["shoes"]][:2 if "coat" in pose else 4])[:, :3]
        low = shoes[shoes[:, 1].argmin()]
        feet = {side: np.round(pose["P"]["foot." + side], 3).tolist() for side in "LR"}
        print(f, shot["id"], shot.get("set"), k, "lowest shoe point", np.round(low, 4).tolist(), "feet", feet,
              "below0", int((shoes[:, 1] < 0).sum()), "of", len(shoes))
