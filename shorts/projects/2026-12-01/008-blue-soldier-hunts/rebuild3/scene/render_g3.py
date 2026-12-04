#!/usr/bin/env python3
"""Thin g3 render entry: reuse the UNCHANGED rebuild2 still harness with the overlay.

This is not a duplicate chunk driver: it imports `rebuild2/look/render_stills.py`,
patches only two hooks (build_world and make_camera), and delegates main() to it.
No reference frame is loaded; only the t17 audit, frozen g2 cameras/staging and the
PolyFork GLBs are inputs.  Calls `bpy.ops.render.render` only inside the reused g2
harness, and only when invoked by t21's bounded final pass.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
G2_LOOK = PROJECT / "rebuild2/look"
for extra in (HERE, G2_LOOK, PROJECT / "rebuild2/scene", PROJECT / "rebuild2/camera"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

import g3_scene_overlay as overlay  # noqa: E402
import render_stills as harness  # noqa: E402  (byte-identical g2 file)


def load():
    # render_stills.py imports build_real_set lazily inside main(); import it here
    # so the same cached module is patched before the harness builds the world.
    import build_real_set

    original_build = build_real_set.build_world
    original_camera = harness.make_camera
    harness.build_real_set = build_real_set

    def patched_build(bundle, layout, audit):
        import bpy

        world = original_build(bundle, layout, audit)
        result = overlay.apply_to_scene(bpy.context.scene)
        print("G3_OVERLAY_SCENE", json.dumps(result, sort_keys=True), flush=True)
        return world

    def patched_camera(shot, scene):
        cam, dot = original_camera(shot, scene)
        state = overlay.apply_render_state(scene)
        print("G3_OVERLAY_STATE", json.dumps(state, sort_keys=True), flush=True)
        return cam, dot

    build_real_set.build_world = patched_build
    harness.build_world = patched_build
    harness.make_camera = patched_camera
    return original_build, original_camera


def main(argv=None) -> int:
    original_build, original_camera = load()
    harness_sig = hashlib.sha256((G2_LOOK / "render_stills.py").read_bytes()).hexdigest()
    print("G3_ENTRY", json.dumps({
        "harness": str(G2_LOOK / "render_stills.py"), "harness_sha256": harness_sig,
        "overlay_config_sha256": overlay.config_sha256(),
        "overlay_source_sha256": hashlib.sha256(Path(overlay.__file__).read_bytes()).hexdigest(),
        "restored_builder": original_build.__name__, "restored_camera": original_camera.__name__,
    }, sort_keys=True), flush=True)
    return harness.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
