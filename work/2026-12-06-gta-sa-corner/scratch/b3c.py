"""clip_travel, corrected: the stance step is the contact's backward motion between two adjacent
frames while the foot is down (sub-steps of -0.03..-0.05 m); the swing is forward and is NOT part
of a stance step.  (The first version took min..max of the lowest-vertex mean, which spans the
swing arc: 0.496 m, and the x0.63 gave a false 0.426 m/s.)"""
import io

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/anim_gate.py"
s = io.open(p).read()
i = s.index("def clip_travel(n):")
j = s.index("def v3_speed():")
new = '''def clip_travel(n):
    """the walker's own travel per cycle on the BAKED glb: each stance's contact moves back at the
    treadmill rate, each swing carries it forward again.  The step is the STANCE's back-travel
    (consecutive frames whose lowest vertices move backwards by 1-6 cm), and the cycle's travel is
    one step per stance (two a stride); the mean over both feet, in m/s."""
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
        per.append(-float(dz[(dz > -0.06) & (dz < -0.01)].sum()) / 2.0)
    return float(np.mean(per)) / (n / float(FPS))


'''
s = s[:i] + new + s[j:]
io.open(p, "w").write(s)
print("ok")
