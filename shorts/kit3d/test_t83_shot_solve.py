#!/usr/bin/env python3
"""Unit tests for the t83 base-camera/staging solver (no Blender needed).

    /workspace/venv/bin/python shorts/kit3d/test_t83_shot_solve.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scripts"))

import t83_shot_solve as s  # noqa: E402

K = len(s.KNOBS)


def fake_system(seed=0):
    """d0 and per-tag Jacobians with the signature of a real shot."""
    rng = np.random.default_rng(seed)
    d0 = {t: np.array([0.18, 0.55, 0.40]) + rng.normal(0, 0.02, 3)
          for t in s.TAGS}
    jac = {}
    for tag in s.TAGS:
        j = np.zeros((3, K))
        j[:, 0] = rng.normal(0, 0.012, 3)      # yaw
        j[:, 1] = rng.normal(0, 0.010, 3)      # pitch
        j[:, 2] = rng.normal(0, 0.060, 3)      # rad
        j[:, 3] = rng.normal(0, 0.006, 3)      # lift
        j[:, 4] = rng.normal(0, 0.010, 3)      # blue x
        j[:, 5] = rng.normal(0, 0.010, 3)      # blue y
        j[:, 6] = rng.normal(0, 0.008, 3)      # blue z
        j[:, 7] = rng.normal(0, 0.006, 3)      # red x
        j[:, 8] = rng.normal(0, 0.006, 3)      # red y
        j[:, 9] = rng.normal(0, 0.005, 3)      # red z
        jac[tag] = j
    return d0, jac


def predicted(d0, jac, cam, actors):
    """Descriptor deltas implied by installed keys."""
    def vec(tag):
        v = np.zeros(K)
        for i, (name, _e, kind, axis) in enumerate(s.KNOBS):
            ti = {"start": 0, "mid": 1, "end": 2}[tag]
            v[i] = cam[name][ti] if kind == "cam" else actors[kind][ti][axis]
        return d0[tag] + jac[tag] @ v
    return {t: vec(t) for t in s.TAGS}


def test_solve_reaches_target():
    d0, jac = fake_system()
    # a target that a moderate key set can make
    truth = {
        "start": {"yaw": [3.0, 0, 0], "rad": [0, 0, 0], "pitch": [0, 0, 0],
                  "lift": [0, 0, 0]},
        "mid": {"yaw": [0, -2.0, 0], "rad": [0, 0, 0], "pitch": [0, 0, 0],
                "lift": [0, 0, 0]},
        "end": {"yaw": [0, 0, 1.5], "rad": [0, 0, 0], "pitch": [0, 0, 0],
                "lift": [0, 0, 0]},
    }
    cam0 = {k: [truth[t][k][i] for i, t in enumerate(s.TAGS)]
            for k in s.CAMS}
    actors = {"blue": [[0, 0, 0]] * 3, "red": [[0, 0, 0]] * 3}
    dv = predicted(d0, jac, cam0, actors)
    refd = {"d01": (dv["mid"] - dv["start"]).tolist(),
            "d12": (dv["end"] - dv["mid"]).tolist()}
    cam, act = s.solve_step(d0, jac, refd, ({k: [0, 0, 0] for k in s.CAMS},
                                            {"blue": [[0, 0, 0]] * 3,
                                             "red": [[0, 0, 0]] * 3}))
    dv2 = predicted(d0, jac, cam, act)
    got01 = dv2["mid"] - dv2["start"]
    got12 = dv2["end"] - dv2["mid"]
    for got, want in ((got01, np.array(refd["d01"])),
                      (got12, np.array(refd["d12"]))):
        for k, tol in enumerate(s.pg.TWO_TIME_TOL):
            assert abs(got[k] - want[k]) <= tol, (got, want)


def test_bounds():
    d0, jac = fake_system(1)
    refd = {"d01": [5.0, 5.0, 5.0], "d12": [-5.0, -5.0, -5.0]}
    cam, act = s.solve_step(d0, jac, refd, ({k: [0, 0, 0] for k in s.CAMS},
                                            {"blue": [[0, 0, 0]] * 3,
                                             "red": [[0, 0, 0]] * 3}))
    for i, (name, eps, kind, axis) in enumerate(s.KNOBS):
        lim = s.MAX_UNITS * eps + 1e-9
        vals = cam[name] if kind == "cam" else [p[axis] for p in act[kind]]
        assert max(abs(v) for v in vals) <= lim, (name, vals)


def test_scene_with_keys():
    sc = {"id": "c99", "t0": 0, "t1": 1,
          "camera": {"az": 1.0},
          "actor_states": {"blue": {"at": [0, 0, 1]}}}
    cam = {"yaw": [1, 2, 3], "pitch": [0, 1, 0], "rad": [0, 0, 0],
           "lift": [0, 0, 0]}
    actors = {"blue": [[0.1, 0, 0], [0, 0, 0], [0, 0, 0]],
              "red": [[0, 0, 0], [0.2, 0, 0], [0, 0, 0]]}
    out = s.scene_with(sc, cam, actors, (0.2, 0.5, 0.8))
    assert out["camera"]["keys"]["yaw"] == [1.0, 2.0, 3.0]
    assert out["camera"]["keys"]["u"] == [0.2, 0.5, 0.8]
    assert out["actor_states"]["blue"]["keys"]["move"][0] == [0.1, 0.0, 0.0]
    assert out["actor_states"]["red"]["keys"]["move"][1] == [0.2, 0.0, 0.0]
    # a probe patch adds one epsilon at one anchor only
    p = s.scene_with(sc, cam, actors, (0.2, 0.5, 0.8), (1, "yaw", 9.0))
    assert p["camera"]["keys"]["yaw"] == [1.0, 9.0, 3.0]
    p = s.scene_with(sc, cam, actors, (0.2, 0.5, 0.8), (2, "bz", 0.4))
    assert p["actor_states"]["blue"]["keys"]["move"][2][2] == 0.4
    # the source scene is untouched
    assert "keys" not in sc["camera"]


def test_merge_base():
    job = {"scenes": [{"id": "c01", "camera": {"az": 1.0, "rad": 4.0,
                                               "at": [0, 0, 0]}}]}
    out = s.merge_base(job, {"c01": {"az": 2.0, "at": [0, 1, 2]}})
    assert out["scenes"][0]["camera"]["az"] == 2.0
    assert out["scenes"][0]["camera"]["at"] == [0, 1, 2]
    assert job["scenes"][0]["camera"]["az"] == 1.0


def test_keys_for_roundtrip():
    p = {"shots": {"c01": {"camera": {"yaw": [1, 2, 3]},
                           "actors": {"blue": [[0, 0, 0], [1, 0, 0],
                                               [0, 0, 0]]}}}}
    cam, act = s.keys_for(p, "c01")
    assert cam["yaw"] == [1.0, 2.0, 3.0]
    assert cam["rad"] == [0.0, 0.0, 0.0]
    assert act["blue"][1] == [1.0, 0.0, 0.0]
    assert s.keys_for({}, "c09")[0]["yaw"] == [0.0, 0.0, 0.0]


def main():
    tests = [(k, v) for k, v in sorted(globals().items())
             if k.startswith("test_") and callable(v)]
    for name, fn in tests:
        fn()
        print("ok %s" % name)
    print("PASS %d tests" % len(tests))


if __name__ == "__main__":
    main()
