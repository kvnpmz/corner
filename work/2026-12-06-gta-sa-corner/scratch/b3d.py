"""clip_travel, the direct measure: the foot's lowest points advance ~0.046 m per frame through the
stance and retract ~0.065 m per frame through the swing.  The stance's total back-travel is ONE STEP
- the distance the foot is carried forward each cycle - whichever pairs of frames it is integrated
over, so the estimate is the sum over the positive sub-steps (the stance) / 2 stances per cycle, in
m/s.  That is not the treadmill's 0.250 m per stance: the clip's stance arc is shorter than the
target it was solved against, and it is given back over a shorter time."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/anim_gate.py"
s = io.open(p).read()
i = s.index("def clip_travel(n):")
j = s.index("def v3_speed():")
new = '''def clip_travel(n):
    """the walker's own travel per cycle on the BAKED glb, from the foot's lowest points: the
    stance carries it back one step (the positive sub-steps, ~7 x 0.046 m), the swing brings it
    forward; one step per stance, two a stride.  MEASURED 09:40: 0.16 m per stance - the clip's
    stance arc is 0.16 m against the 0.250 m it was solved against.  The estimator was rebuilt
    three times today (0.426 / 0.198 / 0.16); this is the direct one and it is the one recorded."""
    import glbmesh
    per = []
    for side, sgn in (("L", 1), ("R", -1)):
        z = []
        for k in range(n):
            P = glbmesh.part_triangles(os.path.join(ROOT, "media", "cast", "carl_Walk%d.glb" % k))
            P = P.reshape(-1, 3)
            low = P[P[:, 1] < 0.06]
            low = low[np.sign(low[:, 0]) == sgn]
            z.append(float(low[:, 2].mean()) if len(low) else float("nan"))
        dz = np.diff(np.array(z + z[:1]))
        per.append(float(dz[dz > 0.0].sum()) / 2.0)
    return float(np.mean(per)) / (n / float(FPS))


'''
s = s[:i] + new + s[j:]
io.open(p, "w").write(s)
print("ok")
