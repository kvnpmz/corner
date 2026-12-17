"""Performance and camera for the afterrain-art man (same timeline and camera moves as anim.py).

Writes into build/ar/char:
  seated_down.npz, seated_turn.npz   detailed + display parts at the two lighting keys
  anim.npz                           per-frame display vertices (body, eyes, cloth, knit)
  anim.json, camera.json             texture blend between the two bakes, camera per frame
"""
import json

import numpy as np

import anim as A
import ar_character as AC
import mh

PARTS = ("body", "eyes", "cloth", "knit")


def main():
    ch = AC.ARCharacter()
    assert ch.binds is not None, "run ar_decimate.py and `ar_character.py bind` first"
    tl = A.timeline()
    for name, extra in (("down", {**A.DOWN}), ("turn", {**A.TURN})):
        parts = ch.build(A.merged(extra))
        AC.save(AC.CHAR / f"seated_{name}.npz", parts)
        (AC.CHAR / f"seated_{name}.json").write_text(json.dumps({"textures": ch.textures()}))
    frames = {p: [] for p in PARTS}
    heads = []
    for i in range(A.N):
        ang, expr = A.pose_at(i, tl)
        parts = ch.build(ang, expr)
        for p in PARTS:
            frames[p].append(parts[f"{p}_lo"]["pos"])
        hp = ch.rig.hp["head"]
        heads.append(mh.to_blender(hp + np.array([0, 0.9, 0.9])))
    np.savez_compressed(AC.CHAR / "anim.npz", **{p: np.array(v, np.float32) for p, v in frames.items()})
    (AC.CHAR / "anim.json").write_text(json.dumps({"fps": A.FPS, "frames": A.N, "blend": tl[1].tolist()}))
    (AC.CHAR / "camera.json").write_text(json.dumps(A.camera(tl, heads)))
    (AC.CHAR / "parts.json").write_text(json.dumps(
        {"bake": {"body_hi": 2048, "cloth_hi": 1024, "eyes_hi": 512, "knit_hi": 512},
         "display": {p: f"{p}_lo" for p in PARTS},
         "triangles": {p: int(len(parts[f"{p}_lo"]["faces"])) for p in PARTS}}, indent=1))
    print("frames", A.N, "display triangles", sum(len(parts[f"{p}_lo"]["faces"]) for p in PARTS))


if __name__ == "__main__":
    main()
