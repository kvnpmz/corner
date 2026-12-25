"""Frame-by-frame continuity, blocking and sound checks for Intelligence Gathering."""
HIDDEN={
    "folder":"Insert on the red stamp and Marv's hand.",
    "wallet":"Gus's view of the worn pocket inside his wallet.",
    "surrender":"The gun leaving his right hand beside Gus's open left.",
    "keep":"Gus's credit card in Marv's other hand.",
    "away":"Rear view of the departing coupe."
}
PRINCIPAL={"rafters":"G","audit":"G"}
MATCH=[0,10,21,35,80,115,154,223,248,318,414,635,657,677,706,826,878,1099,
       1160,1254,1328,1338,1339,1347,1357,1385,1437,1486,1515,1528,1529,1533,
       1554,1575,1603,1611,1698]
POSES={"M":[10,45,132,432,614,1257,1324,1338,1481,1529,1577],
       "G":[87,275,404,654,681,797,1152,1349,1385,1451]}


# In these two distant side views the sockets overlap. The visible eye spans
# only a few chroma samples in the 4:2:0 file. Measure the colour patch and
# the contrast of that profile. Keep the bilateral test for all singles.
PROFILE={"audit","rafters"}
BLUE={"where","correction","stare","staff","budget","check","charge","close","who","ask","powder","verdict"}


def check_eyes(key,opened):
    import numpy as np
    red,blue,contrast,left,right=np.median(opened,axis=0)
    assert len(opened)>=6 and red>2,(key,len(opened),red)
    if key in PROFILE:
        assert red>8 and contrast>20 and np.percentile(opened[:,0],25)>5,(key,red,contrast)
    else:
        assert min(left,right)>15,(key,left,right)


def review(play,movie,reports):
    import paint,screening
    from ensemble import men
    import numpy as np
    for k in "MG":
        assert np.array_equal(men.PLAIN["eye"+k],np.asarray(paint.eyes(k).convert("RGB"))),k
    for shot in play.shots:
        key=shot["id"]
        if key in PROFILE:
            # Verify the two 80 px sockets really do overlap in profile.
            for f in range(shot["start"],shot["end"]):
                k=PRINCIPAL[key]
                face=screening.landmarks(k,f,play.pose(k,f))
                l,r=screening.sockets(play.lenses[f],face)
                assert abs(l[0]-r[0])<40,(key,f,l,r)


def check(play):
    import numpy as np
    import blocking as b
    from directions import when
    import marv_pistol as mp
    from model import A,Mesh
    lines={e["id"]:e for e in play.events}
    assert len(lines)==22 and set(e["speaker"] for e in play.events)==set("MG")
    assert lines["gia"]["text"]=="The GIA." and lines["cia"]["text"]=="You mean the CIA?"
    assert lines["oath"]["text"].endswith("is officially mine.")
    assert lines["fired"]["text"]=="You're officially unemployed."
    bang,land=when("moment.bang"),when("moment.land")
    assert bang==lines["oath"]["end"]+3 and play.cut[bang]["id"]=="salute"
    assert 1500<=play.N<=1800 and play.shots[-1]["id"]=="away"
    assert play.shots[0]["id"]=="folder"
    gun=Mesh()
    mp.draw(gun,asset=mp.PROP)
    points=np.concatenate(list(gun.pack().values()))[:,:3]
    base,Q=b.file_at(15)
    assert abs(base[1]-b.TOP)<1e-6
    for f in range(bang-29,when("shot.keep.end")):
        p=play.pose("M",f)
        at,R=p["pistol"]
        muzzle=at+R@mp.MUZZLE
        if f==bang:
            assert np.linalg.norm(R[:,0]-[0,1,0])<.0001
            assert np.linalg.norm(b.HOLE-muzzle-R[:,0]*(b.HOLE[1]-muzzle[1]))<.0001
        # Muzzle stays on Marv's side of the desk, even in the unseen reverse.
        assert muzzle[2]<-.12 and abs(R[2,0])<1.e-5,(f,muzzle,R[:,0])
        to_head=play.pose("G",f)["H"]-muzzle
        assert np.linalg.norm(to_head-R[:,0]*max(0.,to_head@R[:,0]))>.68,f
        shape=(points@R.T+at-base)@Q
        if f>=land:
            assert np.max(np.abs(shape[:,[0,2]]),axis=0).tolist()[0]<.195
            assert np.max(np.abs(shape[:,2]))<.1435
            assert abs(shape[:,1].min()-.0121)<1.e-5
            assert np.allclose(at,b.LAND) and np.allclose(R,b.FLAT)
        elif f>=land-22:
            assert shape[:,1].min()>.0121,f
        if play.cut[f]["id"]=="keep":
            assert "card" in p
    for f in range(662,701):
        assert "wallet" in play.pose("G",f)
    for f in (1,17,241,645,678,1142,1325,1373,1492,land):
        assert "card" not in play.pose("M",f)


def check_stems(events,stems):
    import numpy as np
    lines={e["id"]:e for e in events}
    assert not np.any(stems["music"])
    def peak(frame):
        return np.max(np.abs(stems["foley"][1600*frame:1600*(frame+1)]))
    bang=lines["oath"]["end"]+3
    land=lines["fired"]["end"]+64
    assert peak(10)>.055 and peak(bang)>.1 and peak(land)>.1
    assert peak(bang)>max(peak(bang-i) for i in range(1,16))
