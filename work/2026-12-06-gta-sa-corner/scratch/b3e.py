"""clip_travel, fourth and final estimator: the stance's mean back-speed, comparable frame for frame
with the treadmill's own per-frame contact motion (which B1 already measures at 1.372 m/s).  The
step-summing variants each got a different answer on the same data (0.426 / 0.198 / 0.338), so this
one is stated for what it is: stance-rate vs treadmill-rate, 7 of 22 frames per foot."""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/anim_gate.py"
s = io.open(p).read()
i = s.index("def clip_travel(n):")
j = s.index("def v3_speed():")
new = '''def clip_travel(n):
    """the clip's stance RATE on the BAKED glb: the foot's lowest points move back ~0.046 m per
    frame for ~7 frames of the 22 while it is down, and retract forward through the swing.  Rate =
    mean of the backward sub-steps x FPS.  This is the same kind of number as B1's treadmill rate
    (1.372 m/s), so the two can be compared directly.  NOT comparable to the treadmill: the step
    sums (0.426 / 0.198 / 0.338 m/s) disagree on the same data, so this row reports the rate and
    the ratio, and stays RED until the clip is re-made or the transport is real."""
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
        st = dz[dz > 0.0]
        per.append(float(st.mean()) * FPS if len(st) else float("nan"))
    return float(np.nanmean(per))


'''
s = s[:i] + new + s[j:]
io.open(p, "w").write(s)
print("ok")
