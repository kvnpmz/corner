"""Where only Gus's shoes, his hands or Marv's door are meant to be read."""
import blocking as b
from pink_coupe.cabin import FLOOR as CAR_FLOOR

HIDDEN=dict(poised="The spout above the fern, before the interruption.",echo="Phone and knob in profile as Gus turns his head.",
            bell="Both ends of the call in one profile.",busy="Watch the two ends of the call in profile.",
            paris="Side angle pairs Gus and the door.",orders="Wide view of both hands on the approach.",
            speaker="Follow the thumb and screen down into his pocket.",
            ride="Car pulls away into the street behind the windshield.",
            shoe="Only the shoe and the can precede Gus.",
            iron="Insert on the base of the can, just off the fabric.",
            count="Gus counts floorboards with his shoe.",
            draw="Profile of the draw under the pocket.",
            heel="Heel landing on the knot.",
            knock="Only the tin spout and the door are in focus.",
            man="Profile tilts off his face to the holster on the word gun.",
            back="Repeat the long step in the same frame.",
            drink="The spout and fern, through the curtain.",
            lift="Match the pot to the passenger seat.")
SILENCE=[("music","moment.off","moment.on"),("dialogue","line.home.end",None)]
MATCH=[212,620,621,665,854,985,995,1544,1693,1707]

def floor(k,f,xyz):
    return CAR_FLOOR if f>=1724 else 0.

def check(play):
    """Door contact, the three visits to the knot, and the bore track in world space."""
    import numpy as np
    import marv_pistol
    import staging as st
    from ensemble import hands
    from directions import when
    import apartment as apt
    import things
    assert play.N==b.END and play.events[-1]["id"]=="home" and play.events[-1]["speaker"]=="M"
    assert when("line.denial.end")<b.OFF<when("line.there.start")
    assert when("line.home.end")<b.SIGN<b.ON<b.BELT<b.DRIVE
    assert not any("M" in s["visible"] for s in play.shots)
    assert when("line.twice.end")<b.TAPS[0]<b.TAPS[1]<when("line.hang.start")
    # Frame the gap under the can, then make the speaker change on an actual thumb press.
    gap=min(st.can(play.pose("G",f),f)[0][1]-.224-.784 for f in range(192,241))
    assert .024<=gap<=.030, ("ironing board",gap)
    p=play.pose("G",665)
    o,r=st.cell(p,665)
    thumb=(hands.grip(p,"R",(1,))-o)@r
    assert np.linalg.norm(thumb-[0,.008,-.015])<.012, ("speaker",thumb)
    # In the insert the cuff must stay side on, with the palm leading the sleeve.
    for f in range(655,688):
        p=play.pose("G",f)
        wrist=p["P"]["wrist.R"]
        axis=wrist-p["P"]["lowerarm01.R"]
        lens=play.lenses[f][0]-wrist
        axis=axis/np.linalg.norm(axis)
        assert abs(axis@lens)/np.linalg.norm(lens)<.5, ("cuff faces camera",f)
        assert axis@hands.hand_axes(p,"R")[0]>.4, ("folded phone hand",f)
    # His shooting hand must be off the phone before he touches the gun.
    for f in range(700,1286):
        p=play.pose("G",f)
        o,R,w=st.pistol(p,f)
        tip=o+R@marv_pistol.MUZZLE
        assert np.allclose(R[:,0],[0,-1,0],atol=1e-9) and tip[1]>.42, ("bore",f,tip)
        if f>=703:
            assert np.linalg.norm(p["P"]["wrist.R"]-w)<.002,("pistol",f)
        assert np.linalg.norm(st.cell(p,f)[0]-p["P"]["wrist.R"])>.28,("phone",f)
        if 720<=f<=1262:
            for side in "LR":
                center=p["P"]["foot."+side]+p["R"]["foot."+side]@[0.,-.092,.065]
                assert np.linalg.norm((center-tip)[[0,2]])>.113,("sole",side,f)
        if 968<=f<=1004:
            a,r=st.can(p,f)
            depth=(a+r@things.TIP)[2]-apt.DOOR-.0215
            assert depth>=-.0001 and (depth<.001)==(f in b.TAPS),("tap",f,depth)
    for f in [10,32,215,343,520,620,655,688,703,718,740,824,854,895,985,995,1100,1268,1284,1570,1615,1643]:
        p=play.pose("G",f)
        assert np.linalg.norm(hands.grip(p,"L")-st.can(p,f)[0])<.002,("handle",f)
    for first,last in [(332,353),(1555,1578)]:
        foot=[play.pose("G",f)["P"]["foot.R"] for f in range(first,last+1)]
        assert foot[0][2]<.125 and foot[-1][2]>.73
        assert min(v[1] for v in foot if .42<v[2]<.63)>.203
    heel=play.pose("G",b.HEEL)["P"]["foot.L"]
    assert np.linalg.norm((heel-apt.KNOT)[[0,2]])<.025 and abs(heel[1]-.092)<.001
    for f in range(1657,1676):
        p=play.pose("G",f)
        for s,side in hands.SIDES:
            assert np.linalg.norm(hands.grip(p,side)-st.pot(f)-[s*.117,.067,0])<.002,("pot",f,side)
