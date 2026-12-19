"""Frame-exhaustive story and safety tests run by corner verify. No render or media writes."""
import numpy as np
from scipy.io import wavfile

import acting
import bus
import cabin
import gun
import layout
import look
import marv_pistol
import mix
import play
import props
import sound
import staging
import story
import street
from model import norm


def points(batch):
    return np.concatenate(list(batch.pack().values()))


def ray_gap(at, d, x):
    delta = x - at
    return np.linalg.norm(delta - max(0, delta@d)*d)


def separation(at, d, xyz):
    # A separating plane bounds entire triangles, including their interiors.
    # Point its normal from the closest vertex toward the muzzle.
    v = at - xyz
    axis = norm(v[np.argmin(np.sum(v*v, axis=1))])
    if d @ axis < 0:
        axis = norm(axis - d * (d @ axis))
    return float(np.min(v @ axis))


def check_insert(k):
    s = k.shot["insert"]
    seen = [f for f, shot in enumerate(play.cut) if shot["id"] in staging.OPEN_SKY]
    assert seen == list(range(s["start"], s["end"])) and not s["visible"]
    assert k.pistol + marv_pistol.PEAK == k.flash and s["start"] < k.flash < s["end"]
    assert np.linalg.norm(props.flight(staging.release_point(k), gun.apex(), 1) - gun.apex()) < 1e-6
    assert story.eggs(k, k.flash-1)["last"][0] == "air"
    assert story.eggs(k, k.flash)["last"][0] == "burst"
    assert ray_gap(*gun.ray(marv_pistol.PEAK), gun.apex()) < .001
    assert ray_gap(np.zeros(3), np.array([0.,1.,0.]), np.array([0.,3.,0.])) == 0
    assert separation(np.zeros(3), np.array([0.,1.,0.]), np.array([[.2,2.,0.]])) < 1
    # The street, stop and bus must all fall below the ray in an x/y section.
    road = street.scene(layout.CURB_SHIFT, layout.CURB_ROAD, reach=3)
    stop = street.stop(bus.REAR-1.2, layout.COUPE_AT[2]+3.93, tuple(layout.POLE+[0,layout.KERB,0]))
    road_xyz = np.concatenate([v[:,:3] for v in road.values()] +
                              [v[:,:3]+layout.CURB_ROAD for v in stop.values()])
    mins = {a: np.inf for a in ["M","G","E","cab","lens","height"]}
    for f in seen:
        at, d = gun.ray(f-k.pistol)
        assert d[1] > .8 and d[0] > 0 and abs(np.linalg.norm(d)-1) < 1e-6
        for a in "MGE":
            p, b = play.person(a, f)
            xyz = points(b)[:,:3]
            mins[a] = min(mins[a], separation(at, d, xyz))
            mins["height"] = min(mins["height"], gun.apex()[1] - xyz[:,1].max())
        mins["lens"] = min(mins["lens"], ray_gap(at, d, play.lenses[f][0]))
        # Driver's compartment is entirely ahead of the partition.
        low = layout.BUS_AT + [-bus.SKIN, -bus.FLOOR, bus.PARTITION]
        high = layout.BUS_AT + [bus.SKIN, bus.ROOF, bus.NOSE]
        assert d[2] < .15
        mins["cab"] = min(mins["cab"], separation(at, d, np.array(np.meshgrid(*zip(low,high))).reshape(3,-1).T))
        assert at[1] > high[1] and at[1] > layout.COUPE_AT[1]+2.
        # A ray must miss each triangle by a separating plane, or stay higher than
        # the whole triangle at all positive distances. Includes foliage cards.
        delta = road_xyz - at
        below = delta[:,1].reshape(-1,3).max(1) < 0
        side = (delta[:,0]*d[1]-delta[:,1]*d[0]).reshape(-1,3)
        along = (delta[:,2]*d[1]-delta[:,1]*d[2]).reshape(-1,3)
        assert np.all(below | (side.min(1)>0) | (side.max(1)<0) | (along.min(1)>0) | (along.max(1)<0)), f
        layers = play.prepare(f)
        assert any(m.startswith(marv_pistol.PREFIX) for l in layers for m in l["mesh"]), f
    assert min(mins.values()) >= 1, mins
    print("PASS insert", len(seen), "frames, open sky, minimum metres", {a:round(float(x),3) for a,x in mins.items()})


def inventory(k):
    for f in range(k.n):
        e = story.eggs(k, f)
        assert set(e) == {"first","gift","last"}
        assert e["first"] == (("stranger hand","peeled" if f < k.bite else "bitten")
                              if f < k.bus_end else ("eaten",None))
        assert e["gift"][1] == ("shell" if f < k.crack else "cracked")
        assert e["last"][1] == ("peeled" if f < k.flash else None)
        assert story.in_bag(k,f) == int(f < k.take) + int(f < k.dip)
        assert "D" not in play.cut[f]["visible"]
    assert k.bite < k.take < k.tucked < k.bus_end < k.dip < k.release < k.flash < k.fetch < k.crack
    for key,f,dip in (("G",k.take,.009),("E",k.dip,.009)):
        assert np.linalg.norm(acting.grip(play.pose(key,f),"R")-acting.bag_mouth(*play.pose("E",f)["bag"], dip)) < .004
    for f in (k.tucked, k.fetch):
        p = play.pose("G",f)
        assert np.linalg.norm(acting.grip(p,"R")-p["pocket"]) < .003
    assert np.linalg.norm(staging.hand_egg("E",k.bite)-acting.mouth(play.pose("E",k.bite))) < .028
    assert play.pose("E",k.bite-2)["talk"] > .8
    assert max(play.pose("E",f)["talk"] for f in range(k.bite+8,k.bite+30)) > .25
    # The last egg cannot vanish at the bottom of the wind-up or jump down to a resting hand.
    rise = np.array([staging.hand_egg("E", f) for f in range(k.dip, k.beats["admire"]["peak"]+1)])
    assert np.diff(rise[:,1]).min() > -.002 and np.diff(rise[:,1]).max() < .15
    toss = k.shot["throw"]
    for f in range(toss["start"], toss["end"]):
        p = staging.hand_egg("E",f)
        if f >= k.release:
            progress = (f-k.release+1) / (k.flash-k.release+1)
            p = props.flight(staging.release_point(k), gun.apex(), progress)
        x, y, _, w = look.view(*play.lenses[f], 9/16)[0] @ np.r_[p,1.]
        assert w > 0 and max(abs(x),abs(y)) < .85*w, (f, p)
    hold = k.shot["hold"]
    assert hold["duration"] > max(s["duration"] for s in play.shots if s["id"] != "hold")
    assert min(play.pose("E",f)["talk"] for f in range(hold["start"], k.beats["close"]["peak"])) > 1.5
    assert play.pose("E",hold["end"]-1)["talk"] == 0
    print("PASS three eggs, bite, jaw, handoff, tuck, fetch and hold")


def screen_sides(k):
    tested = 0
    for f,s in enumerate(play.cut):
        if not set("MG") <= set(s["visible"]):
            continue
        vp = look.view(*play.lenses[f], 9/16)[0]
        x = []
        for a in "GM":
            xx,_,_,w = vp @ np.r_[play.pose(a,f)["H"], 1.]
            assert w > 0
            x.append(xx/w)
        assert x[0] < x[1], (f, x)
        tested += 1
    print("PASS screen direction", tested, "paired frames")


def receiver(k):
    """Check each drawn finger pad against the two convex parts of the earpiece."""
    from model import Mesh
    from scipy.spatial import ConvexHull

    m = Mesh()
    props.earpiece(m, {"H":np.zeros(3), "R":{"head":np.eye(3)}})
    planes = [ConvexHull(part[:,:3]).equations for part in m.batches["metal"][:2]]
    rig = acting.rig
    hand = rig.hands
    measured = []
    for f in [*range(60), *range(k.beats["earUp"]["peak"], k.n)]:
        p = play.pose("M", f)
        q,_ = rig.skin(p["R"], p["P"], hand["Rxyz"], hand["Rweight"])
        q = acting.drawn(p,"R",q)
        for finger in (2,3):
            tip = acting.grip(p,"R",(finger,))
            pad = q[np.linalg.norm(q-tip,axis=1) < .010]
            local = (pad-p["H"]) @ p["R"]["head"]
            depth = min((local@eq[:,:3].T + eq[:,3]).max(axis=1).min() for eq in planes)
            assert -.001 < depth <= 0, (f, finger, depth)
            measured.append(-depth*1000)
    print("PASS receiver", len(measured), "pad contacts, depth mm", np.round([min(measured),max(measured)],3))


def seats(k):
    down = k.beats["earDown"]["peak"]
    for f in range(down-9, down+10):
        gus = play.pose("G", f)["P"]["lowerarm01.L"]
        marv = play.pose("M", f)["P"]["lowerarm01.R"]
        assert np.linalg.norm(marv-gus) > .095, (f, "crossed elbows")
    for f in (0, k.bite, k.take, k.tucked, k.brake, k.stop-14, k.stop):
        for key in "MGE":
            p,b = play.person(key,f)
            xyz = points(b)[:,:3]
            assert abs(xyz[:,1].min()) < .005 and xyz[:,1].max() < bus.CEIL-.1
            assert abs(p["origin"][0] - layout.SEATS[key]) < .01
            assert .09 < p["origin"][1] - bus.CUSHION < .12
            assert xyz[:,2].max() < bus.ROWS[5] - .24
    for f in range(k.pull,k.n):
        for key,side in (("G",-1),("M",1)):
            p,b = play.person(key,f)
            assert p["sit"] and p["origin"][0] == side*.37
            strap = p["strap"]
            assert np.isfinite(strap).all() and np.allclose(strap[0], [side*.174,.42,-.07])
            assert np.allclose(strap[-1],[side*.805,1.067,-.52]) and np.ptp(strap[:,1]) > .6
            if key == "M":
                assert np.linalg.norm(acting.grip(p,"L")-cabin.HUB) < cabin.RADIUS+.04
                assert np.linalg.norm(acting.grip(p,"L")-cabin.HUB) > cabin.RADIUS-.04
            else:
                assert "egg" in p
                if f == k.crack:
                    verts = points(b)
                    shell = verts[verts[:,11]==props.PROP,:3]
                    assert abs(shell[:,1].min()-.931) < .002 and (verts[:,11]==props.SPECK).any()
    print("PASS bus seats, knees, feet and headroom, belts and left grip", k.n-k.pull, "coupe frames")


def sounds(k):
    assert play.events[0]["text"] == "Control!" and play.events[-1]["text"] == "Control."
    assert all(e["startSample"] > 96000 for e in play.events[1:])
    gas = play.curves["E"][:,play.columns.index("gas")]
    edges = np.diff(np.r_[0, gas, 0])
    spans = list(zip(np.flatnonzero(edges>0).tolist(), np.flatnonzero(edges<0).tolist(), strict=True))
    assert spans == mix.gas_spans(k) and len(spans)==2 and 60 < spans[0][0] < spans[1][1] == k.click < k.line["off"]["start"]
    assert [b["peak"] for b in play.beats.values() if "gas" in b["controls"]] == list(k.gas)
    assert all(k.place[a:b].tolist()==["bus"]*(b-a) for a,b in spans)
    _,foley = wavfile.read("next/audio/foley.wav")
    _,src = wavfile.read(marv_pistol.SOUND)
    n = k.pistol*1600
    ref = np.zeros_like(src,dtype="f")
    sound.add(ref,src.astype(float)/32768,0,-23.7,0,1/48000)
    # The toss, hazards and burst share this stem. Null-test the clear passages,
    # including both leading handling noise and the full flash frame.
    for a, b in ((2, 17), (19, 32), (39, 55)):
        assert np.array_equal(foley[n+a*1600:n+b*1600],ref[a*1600:b*1600])
    assert abs(foley).argmax()//3200 == k.flash
    print("PASS gas",spans,"pistol source at sample",n,"flash",k.flash)


if __name__ == "__main__":
    play.data()
    k = staging.plan()
    sounds(k)
    receiver(k)
    inventory(k)
    play.make_cast()
    check_insert(k)
    seats(k)
    screen_sides(k)
