"""pose_chars.py - read the Polyfork GLBs' JOINTS/WEIGHTS, compute the arms-down pose
with linear-blend skinning math, and author a glTF "Stand" clip so the engine poses
the mesh (engine-side LBS with our joint rotations).

Also evaluates our own LBS on the posed skeleton to measure: arm angle from vertical,
feet clearance, head-to-height ratio, and the right-hand world position at the
reach key (used to solve the shot-2 entity position so the hand lands on the handle).

Writes media/pilot_stand.glb (pilot + "Stand" clip) and media/driver.glb
(commuter, arms forward, + "Drive" clip, constant).

usage: python3 pose_chars.py
"""
import json, struct
import numpy as np

np.set_printoptions(suppress=True, precision=4)

# ---------------------------------------------------------------- glb io ----
def read_glb(path):
    data = open(path, "rb").read()
    magic, ver, total = struct.unpack("<III", data[0:12])
    assert magic == 0x46546C67, "not a glb"
    jlen, jtype = struct.unpack("<II", data[12:20])
    js = json.loads(data[20:20 + jlen])
    off = 20 + jlen + ((4 - (jlen % 4)) % 4)
    blen, btype = struct.unpack("<II", data[off:off + 8])
    binchunk = bytearray(data[off + 8:off + 8 + blen])
    return js, binchunk

def acc_array(js, binchunk, ai):
    """Decode accessor ai -> numpy (float or uint) array."""
    a = js["accessors"][ai]
    bv = js["bufferViews"][a["bufferView"]]
    bo = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    comp, count, typ = a["componentType"], a["count"], a["type"]
    nc = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[typ]
    dt = {5126: np.float32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[comp]
    stride = bv.get("byteStride") or (nc * np.dtype(dt).itemsize)
    out = np.empty((count, nc), dt)
    for i in range(count):
        o = bo + i * stride
        out[i] = np.frombuffer(binchunk[o:o + nc * np.dtype(dt).itemsize], dt)
    return out

# ------------------------------------------------------- matrix helpers ----
def q_to_m(q):
    x, y, z, w = q
    n = np.sqrt(x*x + y*y + z*z + w*w)
    x, y, z, w = x/n, y/n, z/n, w/n
    return np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w),   2*(x*z+y*w)],
        [2*(x*y+z*w),   1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w),   2*(y*z+x*w),   1-2*(x*x+y*y)]], np.float64)

def m_to_q(m):
    t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1.0) * 2
        w = 0.25 * s
        x = (m[2,1] - m[1,2]) / s
        y = (m[0,2] - m[2,0]) / s
        z = (m[1,0] - m[0,1]) / s
    elif m[0,0] > m[1,1] and m[0,0] > m[2,2]:
        s = np.sqrt(1.0 + m[0,0] - m[1,1] - m[2,2]) * 2
        w = (m[2,1] - m[1,2]) / s; x = 0.25*s
        y = (m[0,1] + m[1,0]) / s; z = (m[0,2] + m[2,0]) / s
    elif m[1,1] > m[2,2]:
        s = np.sqrt(1.0 + m[1,1] - m[0,0] - m[2,2]) * 2
        w = (m[0,2] - m[2,0]) / s; x = (m[0,1] + m[1,0]) / s
        y = 0.25*s; z = (m[1,2] + m[2,1]) / s
    else:
        s = np.sqrt(1.0 + m[2,2] - m[0,0] - m[1,1]) * 2
        w = (m[1,0] - m[0,1]) / s; x = (m[0,2] + m[2,0]) / s
        y = (m[1,2] + m[2,1]) / s; z = 0.25*s
    q = np.array([x, y, z, w])
    return q / np.linalg.norm(q)

def local_matrix(node):
    if "matrix" in node:
        M = np.array(node["matrix"], np.float64).reshape(4, 4).T
        return M
    M = np.eye(4)
    if "scale" in node:
        S = np.diag(node["scale"] + [1.0]); M = M @ S
    if "rotation" in node:
        R = np.eye(4); R[:3,:3] = q_to_m(node["rotation"]); M = M @ R
    if "translation" in node:
        T = np.eye(4); T[:3,3] = node["translation"]; M = M @ T
    return M

def world_matrices(js):
    """World bind matrices for every node (glTF scenes)."""
    W = {}
    def walk(ni, parent):
        node = js["nodes"][ni]
        M = parent @ local_matrix(node)
        W[ni] = M
        for ch in node.get("children", []):
            walk(ch, M)
    for si in js["scenes"][js.get("scene", 0)]["nodes"]:
        walk(si, np.eye(4))
    return W

def rot_about_point(axis, deg, p):
    """4x4: rotate deg about world `axis` through point p."""
    a = np.array(axis, np.float64); a /= np.linalg.norm(a)
    th = np.deg2rad(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    R = np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * (K @ K)
    M = np.eye(4); M[:3,:3] = R; M[:3,3] = p - R @ p
    return M

def compose_world_rot(W_joint, axis, deg):
    """New joint world matrix: rotate the joint (about its own position) by deg about axis."""
    p = W_joint[:3, 3].copy()
    return rot_about_point(axis, deg, p) @ W_joint

# ------------------------------------------------------------- the rigger ----
class Rig:
    def __init__(self, path):
        self.path = path
        self.js, self.bin = read_glb(path)
        self.W = world_matrices(self.js)
        self.skin = self.js["skins"][0]
        self.jnames = [self.js["nodes"][n].get("name", str(n)) for n in self.skin["joints"]]
        self.jidx = {n: i for i, n in enumerate(self.jnames)}
        # glTF MAT4 is column-major: reshape then transpose to row-major
        self.ibm = acc_array(self.js, self.bin, self.skin["inverseBindMatrices"]).reshape(-1, 4, 4)
        self.ibm = np.transpose(self.ibm, (0, 2, 1)).astype(np.float64)
        # sanity: ibm == inv(W)
        for i, ni in enumerate(self.skin["joints"]):
            err = np.abs(np.linalg.inv(self.W[ni]) - self.ibm[i]).max()
            assert err < 1e-3, f"ibm mismatch on {self.jnames[i]}: {err}"
        # parent world of each joint
        self.jparent = {}
        def find_parent(ni, parent):
            for ch in self.js["nodes"][ni].get("children", []):
                self.jparent[ch] = ni
                find_parent(ch, ni)
        for si in self.js["scenes"][self.js.get("scene", 0)]["nodes"]:
            find_parent(si, -1)
        self.mesh_nodes = [n for n in self.js["nodes"] if "mesh" in n]

    def node_of_mesh(self, mi):
        for n in self.js["nodes"]:
            if n.get("mesh") == mi:
                return n
        return {}

    def bind_mesh(self, mi):
        """(V, F, C, J, Wt) of mesh mi in bind pose, world space."""
        m = self.js["meshes"][mi]
        p = m["primitives"][0]
        attrs = p["attributes"]
        V = acc_array(self.js, self.bin, attrs["POSITION"]).astype(np.float64)
        F = acc_array(self.js, self.bin, p["indices"]).astype(np.int64).reshape(-1, 3)
        C = acc_array(self.js, self.bin, attrs["COLOR_0"]).astype(np.float64)
        if C.shape[1] == 4: C = C[:, :3]
        J = acc_array(self.js, self.bin, attrs["JOINTS_0"]).astype(np.int64)
        Wt = acc_array(self.js, self.bin, attrs["WEIGHTS_0"]).astype(np.float64)
        # skinned meshes: vertex positions are already in the mesh NODE's space; the
        # skin's joint matrices map them world-ward.  mesh node has identity local
        # in these files (checked), so world == mesh space here.
        return V, F, C, J, Wt

    def lbs(self, mi, Wj):
        """Skin mesh mi with per-joint world matrices Wj (list aligned to joints)."""
        V, F, C, J, Wt = self.bind_mesh(mi)
        out = np.zeros_like(V)
        for k in range(4):
            jw = Wt[:, k]
            sel = jw > 1e-6
            if not sel.any():
                continue
            # vectorised: joint matrix per vertex
            Mats = np.stack([Wj[j] for j in range(len(self.jnames))])  # (nj,4,4)
            Pm = Mats[J[sel, k]] @ self.ibm[J[sel, k]]                  # (n,4,4)
            hv = np.c_[V[sel], np.ones(int(sel.sum()))]
            tmp = (Pm @ hv[:, :, None])[:, :, 0]
            out[sel] += (jw[sel][:, None] * tmp[:, :3])
        return out, F, C, J, Wt

    def bind_worlds(self):
        return [self.W[ni] for ni in self.skin["joints"]]

    def posed_worlds(self, rots):
        """rots: {jointName: (axis, deg) | [(axis, deg), ...]} world-space rotations about
        each joint's own position (applied in sequence at the joint; children inherit).
        Returns per-joint world mats."""
        Wj = self.bind_worlds()
        # per-joint delta from bind: the explicit rotations, else the bind itself
        delta = {}
        for name, spec in rots.items():
            i = self.jidx[name]
            specs = spec if isinstance(spec, list) else [spec]
            M = Wj[i]
            for axis, deg in specs:
                M = compose_world_rot(M, axis, deg)
            delta[i] = M
        # shallowest first: every parent is finalised before its children need it
        order = sorted(range(len(self.jnames)),
                       key=lambda i: self._depth(self.skin["joints"][i]))
        newW = {}
        for i in order:
            ni = self.skin["joints"][i]
            M = delta.get(i, Wj[i])
            pi = self.jparent.get(ni, -1)
            pj = next((j for j, nj in enumerate(self.skin["joints"]) if nj == pi), None)
            if pj is None or pj not in newW:
                newW[i] = M                       # root chain: delta straight in
            else:
                # re-base the delta on the parent's NEW world
                newW[i] = newW[pj] @ np.linalg.inv(Wj[pj]) @ M
        return [newW[i] for i in range(len(self.jnames))]

    def _depth(self, ni):
        d = 0
        while self.jparent.get(ni, -1) >= 0:
            ni = self.jparent[ni]; d += 1
        return d

    def local_quat_for(self, name, rots):
        """Local rotation quaternion of joint `name` under world rotations `rots`."""
        Wj = self.posed_worlds(rots)
        i = self.jidx[name]
        ni = self.skin["joints"][i]
        pi = self.jparent.get(ni, -1)
        if pi < 0:
            local = Wj[i]
        else:
            # parent's BIND world (parents unrotated in our poses)
            local = np.linalg.inv(self.W[pi]) @ Wj[i]
        return m_to_q(local[:3, :3])

# -------------------------------------------------------- clip authoring ----
def write_clip(path_in, path_out, clip_name, channels, extra_scale=None):
    """channels: list of (jointName, path, keys) where keys = [(t, vec4)].
    Appends accessors to the GLB and adds one animation.  extra_scale: uniform
    model scale applied via a new root node (None = keep)."""
    js, binchunk = read_glb(path_in)
    rig = Rig(path_in)

    # rebuild binary: keep existing buffer, append ours
    binpad = (4 - (len(binchunk) % 4)) % 4
    base = len(binchunk) + binpad
    newblobs = bytearray()
    views = []
    def add_view(arr):
        a = np.ascontiguousarray(arr, np.float32)
        off = base + len(newblobs)
        newblobs.extend(a.tobytes())
        pad = (4 - (len(newblobs) % 4)) % 4
        newblobs.extend(b"\x00" * pad)
        views.append((off, a.nbytes, a.shape[0]))
        return len(js["bufferViews"]) + len(views) - 1

    anim_channels, samplers = [], []
    for jname, cpath, keys in channels:
        times = np.array([k[0] for k in keys], np.float32)
        vals = np.array([k[1] for k in keys], np.float32)
        vi = add_view(times)
        js["accessors"].append({
            "bufferView": vi, "componentType": 5126, "count": len(times), "type": "SCALAR",
            "min": [float(times.min())], "max": [float(times.max())]})
        vo = add_view(vals)
        js["accessors"].append({
            "bufferView": vo, "componentType": 5126, "count": len(vals),
            "type": "VEC4" if cpath == "rotation" else "VEC3"})
        si = len(samplers)
        samplers.append({"input": len(js["accessors"]) - 2, "output": len(js["accessors"]) - 1,
                         "interpolation": "LINEAR"})
        ni = rig.skin["joints"][rig.jidx[jname]]
        anim_channels.append({"sampler": si, "target": {"node": ni, "path": cpath}})

    for off, nbytes, count in views:
        js["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": nbytes})
    js.setdefault("animations", []).append(
        {"name": clip_name, "channels": anim_channels, "samplers": samplers})

    # rebuild the glb
    jsbytes = json.dumps(js, separators=(",", ":")).encode()
    # glTF: the JSON chunk is padded with trailing SPACES (0x20), not NULs
    jsbytes += b" " * ((4 - (len(jsbytes) % 4)) % 4)
    bin2 = bytes(binchunk) + b"\x00" * binpad + bytes(newblobs)
    total = 12 + 8 + len(jsbytes) + 8 + len(bin2)
    out = struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(jsbytes), 0x4E4F534A) + jsbytes
    out += struct.pack("<II", len(bin2), 0x004E4942) + bin2
    open(path_out, "wb").write(out)
    return js

# --------------------------------------------------------------- measures ----
def measure(rig, rots, label, log):
    Wj = rig.posed_worlds(rots)
    allv = []
    for mi in range(len(rig.js["meshes"])):
        V, F, C, J, Wt = rig.lbs(mi, Wj)
        allv.append(V)
    V = np.vstack(allv)
    ymin, ymax = V[:, 1].min(), V[:, 1].max()
    # shoulder -> hand vectors (upper arm direction from vertical)
    def joint_pos(name):
        i = rig.jidx[name]
        return Wj[i][:3, 3]
    res = {"label": label, "miny": ymin, "maxy": ymax, "height": ymax - ymin}
    for side in ("Left", "Right"):
        sh, ha = joint_pos(side + "Arm"), joint_pos(side + "Hand")
        d = ha - sh
        ang = np.degrees(np.arctan2(np.hypot(d[0], d[2]), -d[1]))
        res[side.lower() + "_arm_deg_from_vertical"] = float(ang)
    res["right_hand_pos"] = joint_pos("RightHand").tolist()
    res["head_pos"] = joint_pos("Head").tolist()
    # head extent: vertices whose dominant joint is Head or Face_*
    # (hat/hood attach meshes excluded: headwear is not the head)
    headj = {rig.jidx[n] for n in rig.jnames if n.startswith("Face_") or n == "Head"}
    hv, hat_top = [], -9e9
    for mi in range(len(rig.js["meshes"])):
        nname = rig.node_of_mesh(mi).get("name", "")
        V, F, C, J, Wt = rig.bind_mesh(mi)
        Vp, _, _, _, _ = rig.lbs(mi, Wj)
        if "hat" in nname or "hood" in nname:
            hat_top = max(hat_top, float(Vp[:, 1].max()))
            continue
        dom = J[np.arange(len(J)), np.argmax(Wt, axis=1)]
        m = np.isin(dom, list(headj))
        if m.any():
            hv.append(Vp[m])
    hv = np.vstack(hv)
    res["head_top"] = float(hv[:, 1].max())
    res["head_bottom"] = float(hv[:, 1].min())
    res["hat_top"] = hat_top
    hh = res["head_top"] - res["head_bottom"]
    res["head_height"] = hh
    res["anatomical_height"] = res["head_top"] - ymin   # crown skin (no headwear) to sole
    log.append(f"## {label}")
    log.append(f"- bounds: y {ymin:.4f} .. {ymax:.4f}  height {ymax-ymin:.4f} m"
               f"  (headwear top {res['hat_top']:.4f}, anatomical top {res['head_top']:.4f})")
    log.append(f"- left arm from vertical:  {res['left_arm_deg_from_vertical']:.1f} deg")
    log.append(f"- right arm from vertical: {res['right_arm_deg_from_vertical']:.1f} deg")
    log.append(f"- head (chin..crown skin): {res['head_bottom']:.4f} .. {res['head_top']:.4f}"
               f"  head height {hh:.4f} m")
    log.append(f"- head/height: 1/{(ymax-ymin)/hh:.2f} with headwear on;"
               f" anatomical 1/{res['anatomical_height']/hh:.2f}")
    log.append(f"- right hand at {res['right_hand_pos']}")
    log.append("")
    return res

# ------------------------------------------------------------------- main ----
if __name__ == "__main__":
    log = ["# char.md - character pose measurements (own LBS on the authored clip poses)",
           ""]
    allm = {}

    # ---- pilot: the waiting man ----
    rig = Rig("pilot.glb")
    # bind pose check: is it a T-pose (arms along +-X)?
    la = rig.W[rig.skin["joints"][rig.jidx["LeftArm"]]][:3, 3]
    lh = rig.W[rig.skin["joints"][rig.jidx["LeftHand"]]][:3, 3]
    log.append(f"# pilot bind: LeftArm at {la.tolist()}, LeftHand at {lh.tolist()} "
               f"(arm along {(lh-la).tolist()} => T-pose if +-X)")
    log.append("")

    MAN_POS = (-3.62, 0.16, -77.90)   # world position from src/scene.ts MAN.end
    CAR_FLANK_X = -3.20               # the car's near flank in world x

    DOWN = 75.0   # rotate upper-arm bones down 75 deg (spec: 70-80)
    L_DOWN = ([0, 0, 1], -DOWN)      # left arm: +X swung to -Y, slightly out
    R_DOWN = ([0, 0, 1], +DOWN)      # right arm: -X swung to -Y, slightly out
    pose_down = {"LeftArm": L_DOWN, "RightArm": R_DOWN}
    m = measure(rig, pose_down, "pilot arms down 75 deg (t=0)", log)
    allm["pilot_down"] = m

    # head turn 15 deg about +Y (down-street glance), on top of arms down
    pose_turn = dict(pose_down); pose_turn["Head"] = ([0, 1, 0], 15.0)
    m = measure(rig, pose_turn, "pilot arms down + head yaw 15 deg (t=3.4 s)", log)
    allm["pilot_turn"] = m

    # RIGHT ARM, reaching for the door handle.
    # The forearm lies along X in the T-pose, so its bend axis is Z (the arm's swing plane),
    # and the upper arm swings about X.  What the hand can reach is fixed by the rig: the
    # shoulder is at model y 1.343 and the hand 0.48 m below it hanging straight, so a hand
    # at the door's belt line (world y 1.15 = model y 0.935) is already near full extension
    # and cannot bend much.  A straight arm at 32 deg from vertical read, correctly, as
    # "hanging down" at 2.4 m.  So the hand is placed HIGHER - at the window line, world
    # y 1.30 - which leaves room for a 35 deg elbow bend, and the arm reads as a reach:
    #   world y = 1.080 * 1.0604 + 0.16 = 1.305 m   (window sill of car_body y 1.10..1.43)
    #   world x = -3.62 + 0.398 * 1.0604 = -3.20 m  (the car's near flank, exactly)
    swing, bend = -55.0, 35.0
    R_REACH = [R_DOWN, ([1, 0, 0], swing)]
    R_ELBOW = [([0, 0, 1], bend)]
    Wj_r = rig.posed_worlds({"LeftArm": L_DOWN, "RightArm": R_REACH, "RightForeArm": R_ELBOW})
    ha = Wj_r[rig.jidx["RightHand"]][:3, 3]
    hand_world = [ha[0] * 1.0604 + MAN_POS[0], ha[1] * 1.0604 + MAN_POS[1], ha[2] * 1.0604 + MAN_POS[2]]
    log.append(f"# reach: swing {swing:.0f} deg, elbow bend {bend:.0f} deg -> hand model {ha.round(3).tolist()}")
    log.append(f"#        hand world {[round(v,3) for v in hand_world]}  "
               f"(car near flank x {CAR_FLANK_X}, body y 0.36..1.43)")
    m = measure(rig, {"LeftArm": L_DOWN, "RightArm": R_REACH, "RightForeArm": R_ELBOW},
               "pilot reach pose (t=19.7 s)", log)
    allm["pilot_reach"] = m
    allm["pilot_reach_hand"] = ha.tolist()   # model-space, unscaled

    # step pose (mid-stride, right leg out) - legs only, arms down
    pose_step = dict(pose_down)
    pose_step["RightUpLeg"] = ([1, 0, 0], -32.0)
    pose_step["RightLeg"] = ([1, 0, 0], 28.0)
    pose_step["RightFoot"] = ([1, 0, 0], 6.0)
    pose_step["LeftUpLeg"] = ([1, 0, 0], 8.0)
    m = measure(rig, pose_step, "pilot step pose (t=14.7 s)", log)
    allm["pilot_step"] = m

    # ---- commuter: the driver, arms forward and a little down ----
    rig2 = Rig("commuter.glb")
    FWD = 62.0
    pose_fwd = {"LeftArm": [([0, 1, 0], -FWD), ([1, 0, 0], -12.0)],
                "RightArm": [([0, 1, 0], +FWD), ([1, 0, 0], -12.0)]}
    m = measure(rig2, pose_fwd, "commuter arms forward 62 deg, hands to the wheel", log)
    allm["driver_fwd"] = m

    # ---------------------------------------------------------- clip authoring
    def q(jname, rots):
        return rig.local_quat_for(jname, rots)

    ID_S = q("Spine", {})
    ROLL = q("Spine", {"Spine": ([0, 0, 1], 3.5)})            # weight shift, held
    LEAN = q("Spine", {"Spine": [([0, 0, 1], 3.5), ([1, 0, 0], 6.0)]})  # + reach lean
    ID_H = q("Head", {})
    YAW15 = q("Head", {"Head": ([0, 1, 0], 15.0)})
    ID_RUA = q("RightUpLeg", {}); THIGH_F = q("RightUpLeg", {"RightUpLeg": ([1, 0, 0], -32.0)})
    ID_RL = q("RightLeg", {});    KNEE_B = q("RightLeg", {"RightLeg": ([1, 0, 0], 28.0)})
    ID_RF = q("RightFoot", {});   FOOT_C = q("RightFoot", {"RightFoot": ([1, 0, 0], 6.0)})
    ID_LUA = q("LeftUpLeg", {});  THIGH_L = q("LeftUpLeg", {"LeftUpLeg": ([1, 0, 0], -14.0)})
    ID_RA = q("RightArm", {});    REACH = q("RightArm", {"RightArm": R_REACH})
    ID_RFA = q("RightForeArm", {}); ELBOW = q("RightForeArm", {"RightForeArm": R_ELBOW})
    QL = q("LeftArm", {"LeftArm": L_DOWN})
    QR = q("RightArm", {"RightArm": R_DOWN})

    channels = [
        ("LeftArm", "rotation", [(0.0, QL), (30.0, QL)]),
        ("RightArm", "rotation",
         [(0.0, QR), (19.0, QR), (19.7, REACH), (30.0, REACH)]),
        ("RightForeArm", "rotation",
         [(0.0, ID_RFA), (19.0, ID_RFA), (19.7, ELBOW), (30.0, ELBOW)]),
        ("Spine", "rotation",
         [(0.0, ID_S), (1.2, ID_S), (2.0, ROLL), (18.9, ROLL), (19.7, LEAN), (30.0, LEAN)]),
        ("Head", "rotation",
         [(0.0, ID_H), (2.5, ID_H), (3.0, YAW15), (7.5, YAW15), (8.0, ID_H), (30.0, ID_H)]),
        ("RightUpLeg", "rotation",
         [(0.0, ID_RUA), (14.2, ID_RUA), (14.7, THIGH_F), (15.2, ID_RUA), (30.0, ID_RUA)]),
        ("RightLeg", "rotation",
         [(0.0, ID_RL), (14.2, ID_RL), (14.7, KNEE_B), (15.2, ID_RL), (30.0, ID_RL)]),
        ("RightFoot", "rotation",
         [(0.0, ID_RF), (14.2, ID_RF), (14.7, FOOT_C), (15.2, ID_RF), (30.0, ID_RF)]),
        ("LeftUpLeg", "rotation",
         [(0.0, ID_LUA), (14.7, ID_LUA), (15.4, THIGH_L), (15.9, ID_LUA), (30.0, ID_LUA)]),
    ]
    js = write_clip("pilot.glb", "media/pilot_stand.glb", "Stand", channels)
    print("pilot_stand.glb: animations",
          [a["name"] for a in js["animations"]], "channels",
          sum(len(a["channels"]) for a in js["animations"]))

    # ---- "Step" - shot 2's clip, keyed in SHOT-LOCAL seconds (0..10 s) ----------------
    # raea samples a model's clip at the sequence's own frame, so a shot that starts at
    # global frame 330 needs its keys at 0..10 s, not 0..30 s.  Shot 2 runs 11.0-21.0 s
    # globally, so every key below is (global second - 11.0):
    #   step   14.4-15.2 s -> 3.4-4.2 s      reach   19.5 s -> 8.5 s
    #   head   12.5-18.0 s -> 1.5-7.0 s      (already settled by the cut at 11.0 s)
    roll_l = q("Spine", {"Spine": ([0, 0, 1], 3.5)})
    lean_l = q("Spine", {"Spine": [([0, 0, 1], 3.5), ([1, 0, 0], 6.0)]})
    step_channels = [
        ("LeftArm", "rotation", [(0.0, QL), (10.0, QL)]),
        ("RightArm", "rotation", [(0.0, QR), (8.2, QR), (8.7, REACH), (10.0, REACH)]),
        ("RightForeArm", "rotation", [(0.0, ID_RFA), (8.2, ID_RFA), (8.7, ELBOW), (10.0, ELBOW)]),
        ("Spine", "rotation", [(0.0, roll_l), (8.0, roll_l), (8.7, lean_l), (10.0, lean_l)]),
        ("RightUpLeg", "rotation", [(0.0, ID_RUA), (3.2, ID_RUA), (3.6, THIGH_F), (4.0, ID_RUA), (10.0, ID_RUA)]),
        ("RightLeg", "rotation", [(0.0, ID_RL), (3.2, ID_RL), (3.6, KNEE_B), (4.0, ID_RL), (10.0, ID_RL)]),
        ("RightFoot", "rotation", [(0.0, ID_RF), (3.2, ID_RF), (3.6, FOOT_C), (4.0, ID_RF), (10.0, ID_RF)]),
        ("LeftUpLeg", "rotation", [(0.0, ID_LUA), (3.6, ID_LUA), (4.1, THIGH_L), (4.5, ID_LUA), (10.0, ID_LUA)]),
    ]
    js2 = write_clip("media/pilot_stand.glb", "media/pilot_step.glb", "Step", step_channels)
    print("pilot_step.glb: animations", [a["name"] for a in js2["animations"]])

    # driver: arms to the wheel, held
    def q2(jname, rots):
        return rig2.local_quat_for(jname, rots)
    QL2 = q2("LeftArm", {"LeftArm": pose_fwd["LeftArm"]})
    QR2 = q2("RightArm", {"RightArm": pose_fwd["RightArm"]})
    dchannels = [
        ("LeftArm", "rotation", [(0.0, QL2), (30.0, QL2)]),
        ("RightArm", "rotation", [(0.0, QR2), (30.0, QR2)]),
    ]
    js = write_clip("commuter.glb", "media/driver.glb", "Drive", dchannels)
    print("driver.glb: animations", [a["name"] for a in js["animations"]])

    # face direction check: foremost vertex at head height
    Wj = rig.bind_worlds()
    Vs = []
    for mi in range(len(rig.js["meshes"])):
        V, F, C, J, Wt = rig.lbs(mi, Wj)
        Vs.append(V)
    V = np.vstack(Vs)
    headband = V[(V[:, 1] > 1.45) & (V[:, 1] < 1.66)]
    log.append(f"# face direction: max z at head height {headband[:,2].max():.3f}, "
               f"min z {headband[:,2].min():.3f}  (faces +z if max > 0)")
    log.append("")

    open("evidence/char-poses.txt", "w").write("\n".join(log))
    print("\n".join(log))

    json.dump(allm, open("evidence/char-poses.json", "w"), indent=1)
