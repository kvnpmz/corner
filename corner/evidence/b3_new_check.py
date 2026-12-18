def v3_speed():
    """B3: the film's walker travels at the speed his DRAWN feet step, so a planted foot does
    not slide.  Measured on what the film draws: media/cast/carl_Walk0..3 (the exporter's Walk
    clip, four keys at a quarter-cycle each).  Step = feet apart along z at the double-support
    keys (Walk0, Walk2); clip speed = 2 steps per cycle.  Travel = the walker's own speed in
    blocking.json over his Walk frames.  PASS: they agree within 5 %, the pose cadence in the
    blocking is the clip's own quarter-cycle, and the crowd walkers move at the same speed.

    The old row compared animate.WALK (a 22-frame clip the film never draws) against 22 pose
    files, 18 of them stale leftovers of another exporter."""
    import glbmesh
    sys.path.insert(0, os.path.join(ROOT, "scratch"))
    import cast_export_local as CE
    import blocking as BK
    cycle = float(CE.CLIPS["Walk"]["length"])
    keys = CE.POSE_SPECS["Walk"]
    steps = []
    for k in (0, 2):
        P = glbmesh.part_triangles(os.path.join(ROOT, "media", "cast", "carl_Walk%d.glb" % k))
        P = P.reshape(-1, 3)
        z = [float(P[(np.sign(P[:, 0]) == sg) & (P[:, 1] < 0.10), 2].mean()) for sg in (1, -1)]
        steps.append(abs(z[0] - z[1]))
    step = float(np.mean(steps))
    clip_speed = 2.0 * step / cycle
    with open(os.path.join(ROOT, "blocking.json")) as f:
        b = json.load(f)
    W = [i for i, m in enumerate(b["man"]) if m["clip"] == "Walk"]
    d = sum(math.hypot(b["man"][i + 1]["pos"][0] - b["man"][i]["pos"][0],
                       b["man"][i + 1]["pos"][2] - b["man"][i]["pos"][2]) for i in W[:-1])
    travel = d / ((len(W) - 1) / FPS)
    crowd = []
    for nm, seq in b["crowd"].items():
        if b["cast"][nm]["clip"] == "Walk":
            crowd.append(abs(seq[-1]["pos"][2] - seq[0]["pos"][2]) / ((len(seq) - 1) / FPS))
    cadence_ok = (len(keys) == 4 and all(abs(keys[i] - i * cycle / 4) < 1e-6 for i in range(4))
                  and abs(BK.WALK_CYCLE - cycle) < 1e-6)
    ratio = travel / clip_speed
    ok = (abs(ratio - 1.0) <= 0.05 and cadence_ok
          and all(abs(c / clip_speed - 1.0) <= 0.05 for c in crowd))
    return dict(ok=ok, step=round(step, 4), clip_speed=round(clip_speed, 4),
                walker_travel=round(travel, 4), ratio=round(ratio, 3),
                crowd_travel=[round(c, 4) for c in crowd], cadence_ok=cadence_ok)

