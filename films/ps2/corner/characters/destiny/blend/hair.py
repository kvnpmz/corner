import bpy, bmesh, numpy as np, sys
from mathutils import Vector
src, out = sys.argv[sys.argv.index("--") + 1:][:2]
d = np.load(src); V, F, H = d["v"], d["f"], d["h"]
bpy.ops.wm.read_factory_settings(use_empty=True)

def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

axh = np.abs(V[:, 0])
tlat = sst(0.40, 0.46, axh) * sst(0.86, 0.78, axh)
tfront = sst(0.02, 0.16, V[:, 2]) * sst(1.30, 1.15, V[:, 2])

yline = 8.06 + 0.30 * sst(0.35, 0.95, V[:, 2])
temple_h = sst(yline - 0.14, yline + 0.14, V[:, 1]) * tlat * tfront
tempext = temple_h
H = np.maximum(H, tempext)
keep = (H[F].mean(1) > 0.5) | (tempext[F].max(1) > 0.5)
used = np.unique(F[keep]); rm = -np.ones(len(V), int); rm[used] = np.arange(len(used))
P, FF = V[used].copy(), rm[F[keep]]
tempextP = tempext[used]

fm = bpy.data.meshes.new("scalp_all"); fm.from_pydata([tuple(q) for q in V], [], [tuple(q) for q in F]); fm.update()
Nfull = np.array([q.normal[:] for q in fm.vertices])
N = Nfull[used]
me = bpy.data.meshes.new("shell"); me.from_pydata([tuple(p) for p in P], [], [tuple(f) for f in FF]); me.update()
C = P[H[used] > 0.5].mean(0); C[1] -= 0.3
top = sst(C[1] + 0.2, C[1] + 1.2, P[:, 1])
front = sst(0.3, 1.1, P[:, 2])
ang = np.arctan2(P[:, 0] - C[0], P[:, 2] - C[2])
groove = np.abs(np.sin(ang * 3 + 1.4 * np.sin(P[:, 1] * 2.1) + 0.7 * np.sin(P[:, 2] * 4)))
side = sst(0.45, 0.75, np.abs(P[:, 0] - C[0])) * (1 - top)
SHORT = __import__('os').environ.get('HSTYLE') == 'short'
thick = 0.07 * side + 0.12 + 0.11 * top + 0.08 * top * front + 0.05 * groove * (0.4 + 0.6 * top)
P2 = P + N * thick[:, None] + np.array([0, 0.6, 0.8]) * (0.12 * top * front)[:, None]

bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
edge = np.array([v.is_boundary for v in bm.verts]); bm.free()
fr = sst(0.6, 1.2, P[:, 2]) * edge
tooth = (0.5 + 0.5 * np.cos(ang * 11)) ** 2
drop = edge * (0.06 + 0.16 * tooth * sst(0.1, 0.8, P[:, 2])) + fr * (0.25 + 0.2 * tooth)

drop = drop * (1 - 0.95 * tempextP)
if SHORT:

    fedge = np.clip((P[:, 2] - 0.25) / 0.35, 0, 1)**2*(3-2*np.clip((P[:, 2] - 0.25) / 0.35, 0, 1)) * (1 - np.clip((top - 0.35) / 0.45, 0, 1))
    tuft = 0.55 + 0.45 * np.sin(P[:, 0] * 22 + 1.3 * np.sin(P[:, 1] * 9))
    lift = fedge * tuft

    ffront = sst(0.80, 1.15, P[:, 2]) * sst(8.55, 8.95, P[:, 1])
    P2 = P + N * ((0.045 + 0.01 * side + 0.15 * top * (1 - 0.70 * ffront) + 0.0 * top * front + 0.014 * groove + 0.05 * lift) * (1 - 0.60 * tempextP))[:, None] + np.array([0, 0.55, 0.25]) * (0.10 * top * front)[:, None] + np.array([0, 0.5, 0.1]) * (0.14 * lift)[:, None]

    fw = np.clip((P[:, 2] - 0.3) / 0.4, 0, 1) * (1 - np.clip((top - 0.2) / 0.5, 0, 1))
    clumps = (0.5 + 0.5 * np.sin(P[:, 0] * 9 + 0.8 * np.sin(P[:, 1] * 5))) ** 3
    fringe = fw * clumps
    P2 = P2 + N * (0.10 * fringe)[:, None] + np.array([0.0, 0.35, 0.9]) * (0.16 * fringe)[:, None]
    drop = edge * (0.012 + 0.045 * tooth * sst(0.1, 0.8, P[:, 2]))
P2[:, 1] -= drop
P2 += N * (fr * 0.05)[:, None]
for i, vv in enumerate(me.vertices): vv.co = P2[i]
shell = bpy.data.objects.new("shell", me); bpy.context.collection.objects.link(shell)
sol = shell.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.08; sol.offset = -1

def lock(root, dirn, length, r0, curl=Vector((0, -1, 0)), seg=6, ring=6, bend=0.45, taper=0.8):
    bm = bmesh.new(); rings = []
    nrm = (Vector(root) - Vector(C)).normalized()
    d = Vector(dirn).normalized(); d = (d - nrm * d.dot(nrm)).normalized()
    for s in range(seg + 1):
        t = s / seg
        c = Vector(root) + d * length * t
        inward = (Vector(C) - c).normalized()
        c = c + inward * (length * bend * t * t) + curl * (length * 0.1 * t * t)
        tang = (d + inward * (0.9 * t)).normalized()
        a = tang.orthogonal().normalized(); b = tang.cross(a)
        r = r0 * (1 - t) ** taper + 0.008 if taper >= 0.5 else r0 * (1 - 0.6 * t * t) + 0.008
        rings.append([bm.verts.new(c + (a * np.cos(k * 2 * np.pi / ring) * 1.6 + b * np.sin(k * 2 * np.pi / ring) * 0.55) * r) for k in range(ring)])
    for s in range(seg):
        for k in range(ring):
            bm.faces.new((rings[s][k], rings[s][(k + 1) % ring], rings[s + 1][(k + 1) % ring], rings[s + 1][k]))
    bm.faces.new(rings[0][::-1])
    mm = bpy.data.meshes.new("lock"); bm.to_mesh(mm); bm.free()
    o = bpy.data.objects.new("lock", mm); bpy.context.collection.objects.link(o); return o

locks = []
if SHORT and __import__('os').environ.get('TUFTS', '1') == '1':

    hem = np.nonzero(edge & (P2[:, 2] > 0.45))[0]
    if len(hem):
        a_h = np.arctan2(P2[hem, 0] - C[0], P2[hem, 2] - C[2])
        order = hem[np.argsort(a_h)]
        picks = order[np.linspace(0, len(order) - 1, 7).astype(int)]
        for idx in picks:
            rx = P2[idx, 0] - C[0]
            rock = np.clip(abs(rx) / 0.8, 0, 1)
            d = Vector((0.28 * np.sign(rx if rx else 1.0), 1.0, -0.95)).normalized()
            locks.append(lock(P2[idx] + N[idx] * 0.05, d, 0.16 + 0.16 * rock, 0.05 + 0.012 * rock))
LONG = __import__('os').environ.get('HSTYLE') == 'long'
if LONG:
    # long hair: a curtain of locks hanging from the back and sides of the shell edge down past the shoulders
    import os as _os
    L0 = float(_os.environ.get('HLEN', '2.3'))
    ring = np.nonzero(edge)[0]
    a_r = np.arctan2(P2[ring, 0] - C[0], P2[ring, 2] - C[2])
    back = ring[np.abs(a_r) > np.radians(float(_os.environ.get('HOPEN', '62')))]
    ab = np.arctan2(P2[back, 0] - C[0], P2[back, 2] - C[2])
    order = back[np.argsort(ab)]
    n_ = int(_os.environ.get('HLOCKS', '34'))
    picks = order[np.linspace(0, len(order) - 1, n_).astype(int)]
    rs = np.random.default_rng(3)
    for idx in picks:
        rx = P2[idx, 0] - C[0]; rz = P2[idx, 2] - C[2]
        out_ = Vector((rx, 0.0, rz)).normalized()
        d = Vector((0, -1, 0)) + out_ * 0.06
        ln = L0 * (0.85 + 0.25 * rs.random()) * (0.8 + 0.2 * min(1.0, abs(rz) / 0.9 + 0.3))
        root = Vector(P2[idx]) + Vector(N[idx]) * 0.02 + Vector((0, 0.25, 0))
        locks.append(lock(root, d, ln, float(_os.environ.get("HR0", "0.17")) + 0.05 * rs.random(), curl=out_ * -0.25 + Vector((0, 0, -0.1)), seg=8, ring=6, bend=-0.02, taper=0.3))
    # crown volume so the locks read as one mass
    P2 = P2 + N * (0.06 * (1 - top))[:, None]
    for i, vv in enumerate(me.vertices): vv.co = P2[i]
for o in [shell] + locks:
    o.modifiers.new("sub", "SUBSURF").levels = 2
    for p in o.data.polygons: p.use_smooth = True
dg = bpy.context.evaluated_depsgraph_get()
Vs, Fs = [], []; off = 0
for o in [shell] + locks:
    e = o.evaluated_get(dg).to_mesh(); e.calc_loop_triangles()
    Vs.append(np.array([v.co[:] for v in e.vertices]))
    Fs.append(np.array([t.vertices[:] for t in e.loop_triangles]) + off); off += len(e.vertices)
np.savez(out, v=np.vstack(Vs), f=np.vstack(Fs))
bpy.ops.wm.save_as_mainfile(filepath=out.replace(".npz", ".blend"))
print("hair verts", off)
