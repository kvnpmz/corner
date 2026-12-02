#!/usr/bin/env python3
"""Two frames of one shot must not be the same picture when motion is configured.

The renderer used to read one pose per shot (the per-shot actor_states map), so a
3.27 s descent held a single position for 98 frames.  blender_render now samples
the existing actor `path`/`speed`/`loop` fields at frame time with linear
interpolation.  This test pins that behaviour: a moving actor's pose and its
projected screen position change between two frames, while a static actor's do
not.  It exits non-zero on failure.

  python3 shorts/scripts/test_blender_motion.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_render as br  # noqa: E402


def project(at, cam=(0.0, -6.0, 1.6), fov_deg=39.0, res=(720, 1280)):
    """Pinhole project a world point into screen pixels for a fixed camera."""
    cx, cy = res[0] / 2.0, res[1] / 2.0
    f = (res[0] / 2.0) / math.tan(math.radians(fov_deg) / 2.0)
    dx, dy, dz = at[0] - cam[0], at[1] - cam[1], at[2] - cam[2]
    # camera looks down +y with z up (renderer's look_at convention)
    depth = dy
    if depth <= 1e-6:
        raise AssertionError("point behind camera: %r" % (at,))
    return (cx + f * dx / depth, cy - f * dz / depth)


def main():
    # shot_005 shape: soldier descends the stair run over 3.27 s.
    descent = {
        "id": "soldier", "at": [0.0, 1.2, 6.0], "yaw": 0.0,
        "path": [[0.0, 1.2, 6.0], [0.0, 1.2, 4.2], [1.1, 1.4, 2.6],
                 [1.1, 1.4, 0.0]],
        "speed": 0.31, "t0": 0.0,
    }
    t_a, t_b = 0.4, 3.27
    pa = br.actor_pose(descent, {}, t_a)
    pb = br.actor_pose(descent, {}, t_b)
    assert pa[:3] != pb[:3], "moving actor held one position: %r" % (pa,)
    assert pb[2] < pa[2] - 0.5, "descent did not go down: %.3f -> %.3f" % (pa[2], pb[2])
    sa, sb = project(pa[:3]), project(pb[:3])
    assert sa != sb, "screen position identical: %r" % (sa,)
    print("motion: world %r -> %r | screen %r -> %r"
          % (tuple(round(v, 3) for v in pa[:3]),
             tuple(round(v, 3) for v in pb[:3]),
             tuple(round(v, 1) for v in sa), tuple(round(v, 1) for v in sb)))

    # Strictly linear between waypoints: 2 m over 1 s at speed 0.5 is 1 m.
    ramp = {"path": [[0, 0, 0], [0, 0, 2]], "speed": 0.5, "t0": 0.0}
    mid = br.eval_actor_path(ramp, 1.0)
    assert abs(mid[2] - 1.0) < 1e-9, mid
    assert abs(mid[0]) < 1e-9 and abs(mid[1]) < 1e-9, mid

    # No loop: holds the last waypoint after one pass.
    assert br.eval_actor_path(ramp, 5.0)[2] == 2.0
    # loop set: wraps back to the start.
    looped = dict(ramp, loop=True)
    assert br.eval_actor_path(looped, 2.0)[2] == 0.0

    # Static actor: the same pose and screen pixel on both frames of the shot.
    static = {"id": "soldier", "at": [0.0, 1.2, 2.0], "yaw": 0.4}
    qa = br.actor_pose(static, {}, t_a)
    qb = br.actor_pose(static, {}, t_b)
    assert qa == qb, "static actor moved: %r vs %r" % (qa, qb)
    assert project(qa[:3]) == project(qb[:3])

    # A per-shot `at` is a blocking pose and still wins over a path.
    blocked = br.actor_pose(descent, {"at": [0.0, 1.2, 6.0]}, t_b)
    assert blocked[:3] == (0.0, 1.2, 6.0), blocked

    print("STEP ok blender motion")
    return 0


if __name__ == "__main__":
    sys.exit(main())
