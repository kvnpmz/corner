"""Feel the Burn. Workers pose and dress the cast and the props; stage and draw own the graphics.

Sets: "bed" is Marv's bedroom and the hall beyond its door, "street" the stakeout outside the
client's house, "car" the same street seen from inside or through the coupe's windscreen.
"""
from pathlib import Path
import numpy as np
from model import Mesh, A, X, Y, Z, rx, ry, rz, norm, mix
import look
import marv_pistol
import pink_coupe as coupe
import street_life
from pink_coupe import fittings
from ensemble import men, tux, hands
import blocking as b
import props
import room

palette = men
HERE = Path(__file__).parent
INNER = ("agent", "move")          # Marv's inner voice: lips still
SPEECH = ("jaw", "fric", "round", "wide")
SCREEN_COOL = A([0.42, 0.62, 1.0])
SCREEN_WARM = A([0.95, 0.55, 0.72])


def _play():
    import play
    return play


# ---------------------------------------------------------------- the cast
def fit(k, man):
    if k == "G":
        man.design.update(crown=None, tie=None)


def silent_row(row, f, events):
    """Zero the mouth channels while Marv's inner voice plays; the recording stays in play.curves."""
    row = np.array(row, dtype=float)
    for ev in events:
        if ev["id"] in INNER and ev["start"] <= f < ev["end"]:
            for name in SPEECH:
                row[b.COLUMNS.index(name)] = 0.0
    return row


def grit(row):
    """Teeth bared: stretch the lips wide and part them a little."""
    c = dict(zip(b.COLUMNS, row))
    g = c["grit"]
    if g > 0:
        row = row.copy()
        row[b.COLUMNS.index("wide")] = max(c["wide"], 0.9 * g)
        row[b.COLUMNS.index("jaw")] = max(c["jaw"], 0.11 * g)
    return row


def place_of(f, events):
    return "bed" if f < b.marks(events)["street"] else "car"


def pose_row(k, f, row, events):
    row = silent_row(row, f, events) if k == "M" else np.array(row, dtype=float)
    c = dict(zip(b.COLUMNS, row))
    if k in ("T", "C"):
        import window
        return window.pose(k, row, f)
    if c["phase"] > 1.5:
        import stakeout
        return stakeout.pose(k, row, f, events)
    if k == "M":
        return b.solve(grit(row), f, events)
    return gus_pose(row, f, events)


def gus_pose(row, f, events):
    from ensemble import gus
    c = dict(zip(b.COLUMNS, row))
    p = gus.pose(row, f)
    C, S = p["C"], p["S"]
    # Both hands under the cake at his chest; then the cake on the left palm and the phone up.
    cake_l = hands.spec(S + C @ [0.085, -0.215, 0.24], C @ [0.7, -1, -0.4], C @ [-0.45, 0.1, 0.9], C @ [0.1, 1, 0.05], "cup")
    cake_r = hands.spec(S + C @ [-0.085, -0.215, 0.24], C @ [-0.7, -1, -0.4], C @ [0.45, 0.1, 0.9], C @ [-0.1, 1, 0.05], "cup")
    one = hands.spec(S + C @ [0.02, -0.2, 0.27], C @ [0.7, -1, -0.4], C @ [-0.2, 0.1, 1.0], C @ [0, 1, 0.05], "cup")
    pocket = hands.spec(p["P"]["root"] + C @ [-0.2, -0.06, 0.03], C @ [-0.6, -1, -0.5], C @ [0.1, -1, 0.15], C @ [1, 0, 0], "loose")
    up = hands.spec(S + C @ [-0.27, -0.02, 0.31], C @ [-0.9, -0.7, -0.3], C @ norm(A([0.15, 1, 0.2])), C @ A([0.25, -0.1, 1]), "hold")
    ph = c["phone"]
    reach = min(1.0, ph * 2) * (1 - min(1.0, max(0.0, ph * 2 - 1)))
    left = hands.blend(cake_l, (ph, one, [0.02, 0.02, 0.03]))
    # After "never" the phone comes down to his side, screen still toward Marv.
    low = hands.spec(S + C @ [-0.25, -0.4, 0.2], C @ [-0.8, -1, -0.2], C @ norm(A([0.1, 0.5, 1])),
                     C @ A([0.3, -0.2, 1]), "hold")
    lift = max(0.0, ph * 2 - 1)
    right = hands.blend(cake_r, (reach, pocket), (lift * (1 - c["hold"]), up, [0.0, 0.05, 0.05]),
                        (lift * c["hold"], low, [0.0, 0.03, 0.04]))
    hands.repose(p, {"L": left, "R": right})
    p["c"] = c
    return p


def cake_frame(p):
    """The cake's base and turn: on both palms, then on the left palm alone."""
    c = p["c"]
    C = p["C"]
    centre = mix(p["S"] + C @ [0.0, -0.2, 0.245], hands.grip(p, "L") + C @ [-0.01, 0.028, 0.0], c["phone"])
    return centre, C


def phone_frame(p):
    """Gus's phone: in his trouser pocket until he holds it up toward Marv, screen first."""
    c = p["c"]
    if c["phone"] < 0.5:
        return None
    fwd, palm = hands.hand_axes(p, "R")
    at = hands.grip(p, "R") + 0.012 * palm + 0.02 * fwd
    toward = norm(-p["C"][:, 2] * -1)
    R = np.column_stack((norm(np.cross(Y, toward)), Y, toward))
    return at, R


def details(k, m, p):
    f = p["frame"]
    c = p.get("c", {})
    if k == "M":
        tux.earpiece(m, p)
        if c.get("phase", 0) > 1.5:
            import stakeout
            stakeout.marv_details(m, p)
    if k == "G" and c.get("phase", 0) > 1.5:
        import stakeout
        stakeout.gus_details(m, p)


def retag(pack):
    for v in pack.values():
        tag = v[:, 11]
        tag[(tag >= 0) & (tag < 10)] += 20
    return pack


# ---------------------------------------------------------------- bedroom props per frame
def bottle_frame(p, f, m):
    """The one lotion bottle: right trouser pocket, right fist, then upright on the carpet."""
    c = p["c"]
    if f < m["out"] - 4:
        return None
    if f >= m["place"] + 14:
        return b.BOTTLE_DOWN + A([0, 0.055, 0]), np.eye(3), c["cap"]
    fwd, palm = hands.hand_axes(p, "R")
    up = norm(np.cross(fwd, palm))
    at = hands.grip(p, "R") + 0.012 * palm - 0.012 * up
    z = norm(palm - (palm @ up) * up)
    R = np.column_stack((np.cross(up, z), up, z))
    return at, R, c["cap"]


def bedroom_props(mesh, f, events, poses):
    m = b.marks(events)
    lid = b.lid_angle(f, m)
    props.laptop(mesh, lid, screen=lid > 2)
    room.door(mesh, b.door_angle(f, m))
    pm = poses.get("M")
    if pm is not None and pm["c"]["phase"] > 0.5:
        state = bottle_frame(pm, f, m)
        if state:
            at, R, cap = state
            props.bottle(mesh, at, R, cap)
            if f >= m["squirt"] and f < m["squirt"] + 3:
                nozzle = at + R @ A([0, -0.06, 0])
                fwd, palm = hands.hand_axes(pm, "L")
                props.splutter(mesh, nozzle, hands.grip(pm, "L") + 0.02 * palm, (f - m["squirt"] + 1) / 3)
        if f >= m["squirt"] + 2:
            fwd, palm = hands.hand_axes(pm, "L")
            centre = (pm["P"]["wrist.L"] + hands.grip(pm, "L")) / 2 + 0.018 * palm
            props.dollop(mesh, centre, palm, 1.0)
    pg = poses.get("G")
    if pg is not None:
        at, R = cake_frame(pg)
        flame = props.cake(mesh, at, R @ rz(0), pg["c"]["flame"], True, f / 30)
        ph = phone_frame(pg)
        if ph:
            props.phone(mesh, *ph)
    return mesh


def candle_point(f, events):
    """Where the flame is, for the light; Gus's pose is solved again on the main process."""
    pg = pose_row("G", f, rows(f, events)["G"], events)
    at, R = cake_frame(pg)
    return at + R @ A([0, 0.15, 0])


def rows(f, events):
    play = _play()
    return {k: play.row(k, f) for k in play.curves}


# ---------------------------------------------------------------- hooks for the player
def pose(k, f):
    play = _play()
    return pose_row(k, f, play.row(k, f), play.events)


def prepare(f, batch_type):
    play = _play()
    shot = play.cut[f]
    return layers_for(f, shot, play.events, batch_type, lambda k: play.person(k, f, batch_type))


def layers_for(f, shot, events, batch_type, person):
    layers, poses = [], {}
    for k in shot["visible"]:
        p, m = person(k)
        poses[k] = p
        if k in ("T", "C"):
            # Seen only as shadows on the client's curtain.
            import stakeout
            layers.append(dict(mesh=stakeout.shadow(m.pack(), "TC".index(k)), uniforms=dict(cabin=0, artist=-1)))
            continue
        layers.append(dict(mesh=retag(m.pack()), bind=cast_bind(k),
                           uniforms=dict(cabin=2, anchor=tuple(p["S"]), speech=float(p["talk"]),
                                         artist="MGTC".index(k))))
    extra = batch_type()
    if shot["set"] == "bed":
        bedroom_props(extra, f, events, poses)
    else:
        import stakeout
        stakeout.props(extra, f, events, poses, shot)
    if extra.batches:
        layers.append(dict(mesh=retag(extra.pack()), uniforms=dict(cabin=0, artist=-1)))
    return layers


def cast_bind(k):
    play = _play()
    return play.cast[k].bind


# ---------------------------------------------------------------- graphics
def shader_source():
    parts = [coupe.HERE / "coupe.glsl", coupe.HERE / "actors.glsl", HERE / "scene.glsl"]
    return "\n".join(path.read_text() for path in parts)


def stage(width, samples):
    global scope, fixed
    scope = look.Look(width, samples=samples, episode=shader_source(), samplers=coupe.SAMPLERS, once=samples == 4)
    coupe.upload(scope)
    men.upload(scope)
    marv_pistol.upload(scope)
    street_life.upload(scope)
    fixed = {}
    m = Mesh()
    bed = room.bedroom()
    hall = room.hall()
    fixed["bed"] = scope.upload(bed.pack()) + scope.upload(hall.pack())
    import photo
    photo.render(scope, _cast())
    import stakeout
    stakeout.stage(scope, fixed)
    return scope


def _cast():
    return _play().cast


def lights(f, shot, events, poses=None):
    m = b.marks(events)
    if shot["set"] == "bed":
        lid = b.lid_angle(f, m)
        t = np.radians(lid)
        up = A([0, np.sin(t), -np.cos(t)])
        out = A([0, np.cos(t), np.sin(t)])
        centre = b.HINGE + up * (b.LID / 2)
        a, z = b.times(events)
        warm = np.clip((f - (z["layers"] + 4)) / 10, 0, 1) * (1 - np.clip((f - m["shut"]) / 2, 0, 1))
        tint = mix(SCREEN_COOL, SCREEN_WARM, 0.55 * warm)
        n = f
        flick = 0.82 + 0.1 * np.sin(n * 0.9) + 0.07 * np.sin(n * 2.3 + 1) + 0.12 * (np.sin(n * 0.37) > 0.6)
        flick *= 1.0 if lid > 25 else max(0.0, (lid - 2) / 23)
        values = dict(place=1, flicker=float(flick), screenTint=tuple(tint), screenPos=tuple(centre - out * 0.01),
                      screenDir=tuple(-out), lampPos=tuple(room.LAMP + [0, 0.05, 0]),
                      hallOpen=float(min(1.0, b.door_angle(f, m) / 60)), hallPos=tuple(room.HALL_LIGHT),
                      candleOn=0.0, candle=(0.0, -5.0, 0.0), windowGlow=0.0, windowPos=(0.0, -9.0, 0.0),
                      carPos=(0.0, 0.0, 0.0), carInv=tuple(np.eye(3).ravel()), stock=0.0, travel=0.0,
                      coupeTransmission=0.0)
        values.update(contact_shadows(poses or {}))
        return values
    import stakeout
    return stakeout.lights(f, shot, events)


def contact_shadows(poses):
    far = (50.0, 50.0, 0.01)
    out = {f"shade{i}": far for i in range(6)}
    out["body0"] = (50.0, 50.0, 0.1, 0.1)
    pm = poses.get("M")
    if pm is not None and "contacts" in pm:
        spots = []
        con = pm["contacts"]
        for h in con.get("hands", []):
            spots.append((h[0], h[2], 0.075))
        for t in con.get("toes", []):
            spots.append((t[0], t[2] + 0.02, 0.06 if t[1] < 0.06 else 0.03))
        if "knee" in con:
            k = con["knee"]
            spots.append((k[0], k[2], 0.08 if k[1] < 0.15 else 0.03))
        for i, s in enumerate(spots[:5]):
            out[f"shade{i}"] = tuple(float(x) for x in s)
        S = pm["S"]
        root = pm["P"]["root"]
        mid = (S + root) / 2
        span = abs(S[2] - root[2]) + 0.2
        height = mid[1]
        if height < 0.8:
            out["body0"] = (float(mid[0]), float(mid[2]), 0.22, float(max(0.25, span)))
    pg = poses.get("G")
    if pg is not None:
        r = pg["P"]["root"]
        out["shade5"] = (float(r[0]), float(r[2]), 0.25)
    return out


def draw(f, layers, *, readback=None):
    play = _play()
    shot = play.cut[f]
    return frame(f, shot, play.events, layers, play.lenses[f], readback=readback)


def frame(f, shot, events, layers, lens, *, readback=None, poses=None):
    if shot["set"] == "bed":
        if poses is None:
            play = _play()
            poses = {k: play.pose(k, f) for k in ("M", "G") if k in play.curves}
        values = lights(f, shot, events, poses)
        if "G" in poses and b.door_angle(f, b.marks(events)) > 1:
            at, R = cake_frame(poses["G"])
            values.update(candleOn=1.0, candle=tuple(at + R @ A([0, 0.15, 0])))
        scene = [dict(draws=fixed["bed"], uniforms=dict(cabin=0))] + list(layers)
        return scope.render(scene, lens, values, clear=(0.02, 0.02, 0.03), readback=readback)
    import stakeout
    return stakeout.draw(scope, fixed, f, shot, events, layers, lens, readback=readback)
