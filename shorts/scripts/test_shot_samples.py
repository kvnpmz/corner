#!/usr/bin/env python3
"""Per-shot keys (t82) and anchor semantics, without a GPU render.

Covers:
  * shot_samples.apply_params merges camera/actor keys and anchors them at the
    gate's own sample times;
  * the injected RENDER_SCRIPT compiles with the t82 helpers;
  * keyed() is exact at its three anchors (start/mid/end), which is what makes
    a sample-time key meaningful, and monotone between them.

  python3 shorts/scripts/test_shot_samples.py
"""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_render as br  # noqa: E402
import shot_samples as ss  # noqa: E402


def helpers():
    """Exec the keyed()/smoothstep()/triple() helpers out of RENDER_SCRIPT."""
    src = br.RENDER_SCRIPT
    parts = []
    for name in ("smoothstep", "triple", "keyed"):
        m = re.search(r"^def %s\(.*?(?=^def |\Z)" % name, src, re.S | re.M)
        assert m, name
        parts.append(m.group(0))
    ns = {}
    exec("import os, math, json\n" + "\n".join(parts), ns)
    return ns["keyed"]


def test_anchors():
    keyed = helpers()
    anchors = (0.05, 0.5, 0.95)
    assert keyed(0.05, 10.0, 0.0, -4.0, anchors) == 10.0
    assert keyed(0.5, 10.0, 0.0, -4.0, anchors) == 0.0
    assert keyed(0.95, 10.0, 0.0, -4.0, anchors) == -4.0
    # outside the anchors it holds the end values (no extrapolation).
    assert keyed(0.0, 10.0, 0.0, -4.0, anchors) == 10.0
    assert keyed(1.0, 10.0, 0.0, -4.0, anchors) == -4.0
    prev = keyed(0.05, 10.0, 0.0, -4.0, anchors)
    for i in range(1, 40):
        u = 0.05 + (0.95 - 0.05) * i / 40.0
        cur = keyed(u, 10.0, 0.0, -4.0, anchors)
        assert cur <= prev + 1e-9, (u, cur, prev)
        prev = cur
    # default anchors keep the t70 boundary behaviour.
    assert keyed(0.0, 7.0, 0.0, 12.0) == 7.0
    assert keyed(1.0, 7.0, 0.0, 12.0) == 12.0


def test_apply_params():
    proj = Path(tempfile.mkdtemp())
    job = {"format": {"width": 720, "height": 1280},
           "scenes": [{"id": "c01", "t0": 0.0, "t1": 4.3,
                       "actor_states": {"blue": {"at": [0, 0, 0]}}}]}
    rows = [{"shot": "c01", "tag": "start", "time": 0.215},
            {"shot": "c01", "tag": "mid", "time": 2.15},
            {"shot": "c01", "tag": "end", "time": 4.085}]
    params = {"shots": {"c01": {"camera": {"yaw": [6.0, 0.0, -4.0]},
                                "actors": {"blue": [[1, 2, 3],
                                                    [0, 0, 0],
                                                    [-1, 0, 0.5]]}}}}
    out = ss.apply_params(job, params, rows)
    sc = out["scenes"][0]
    assert sc["camera"]["keys"]["yaw"] == [6.0, 0.0, -4.0]
    assert sc["camera"]["keys"]["u"] == [0.05, 0.5, 0.95]
    assert sc["actor_states"]["blue"]["keys"]["move"][0] == [1.0, 2.0, 3.0]
    assert sc["actor_states"]["blue"]["keys"]["u"] == [0.05, 0.5, 0.95]
    # the source job is not mutated
    assert "camera" not in job["scenes"][0]
    # without rows the renderer default anchors apply (no "u" key written)
    out2 = ss.apply_params(job, params)
    assert "u" not in out2["scenes"][0]["camera"]["keys"]


def test_script_compiles():
    script = br.RENDER_SCRIPT.replace("@@ACTOR_POSE@@", br._injected())
    compile(script, "<render_script>", "exec")


if __name__ == "__main__":
    test_anchors()
    test_apply_params()
    test_script_compiles()
    print("STEP ok shot samples per-shot keys")
