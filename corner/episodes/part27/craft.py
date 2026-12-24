"""Checks specific to Sunday Dinner. Distances are metres."""
from characters import bob

CAST={"B":bob}
HIDDEN={"coupe":"The plate on the back of the pink car.",
        "approach":"Two shadows interrupt the light under the door.",
        "latch":"The brass handle turns."}
PRINCIPAL={"landing":"G","buzz":"G"}
MATCH=[3,12,52,73,107,144,195,230,258,277,300,339,378,407,514,625,672,710,817,
       871,909,959,1054,1080,1146,1278,1299,1325,1418,1453,1471,1529,1551,1582]
POSES={"M":[65,107,230,263,271,297,379,407,673,720,1325,1551],
       "G":[52,144,231,258,338,895,1091,1299],"B":[507,609,1234,1418]}


def prop(k,p):
    from model import Mesh
    from staging import handset
    import marv_pistol
    m=Mesh()
    if k=="phone":
        handset(m,*p[k])
    elif k=="pistol":
        with m.at(*p["gun"]):
            marv_pistol.draw(m,asset=marv_pistol.PROP)
    return m


def crossings(f,people):
    import mesh_checks
    import play
    from model import Mesh
    from staging import glass
    import blocking as b
    heads={}
    for k,(p,m) in people.items():
        maps=play.cast[k].design["maps"]
        heads[k]=m.batches[maps["head"]]+m.batches[maps["hair"]]+m.batches.get("metal",[])
    if "G" in people and "M" in people:
        yield "Marv sleeves",people["M"][1].batches["Mfront"],"Gus sleeves",people["G"][1].batches["Gfront"]
    for k,(p,m) in people.items():
        fingers=mesh_checks.hands(m,play.cast[k])
        # Head mesh includes ears. Include hair, receivers and wires as well.
        for j,head in heads.items():
            yield k+" hands",fingers,j+" head and ears",head
        if "gun" in p:
            gun=prop("pistol",p)
            for j,head in heads.items():
                yield k+" pistol",gun,j+" head and ears",head
            yield k+" pistol",gun,k+" shirt",m.batches[k+"front"]
            index=1 if k=="M" else 0
            active,support=fingers[index],fingers[1-index]
            # Rigid fits are also checked at the wrist throughout in check().
            # Test the actual fingers densely as the supporting hand lets go.
            if f%24==0 or f in MATCH or (k=="M" and b.PEEL<=f<=283):
                yield k+" grip",active,k+" pistol",gun,.008
                if k=="G" or f<=283:
                    yield k+" supporting fingers",support,k+" pistol",gun,.008
                    yield k+" support",support,k+" gripping hand",active,.008
            if k=="M" and f>283:
                yield "free hand",support,"pistol",gun
                yield "left hand",support,"right hand",active
        if "phone" in p:
            phone=prop("phone",p)
            screen=Mesh()
            with screen.at(*p["phone"]):
                glass(screen)
            yield k+" fingers",fingers,k+" screen",screen
            yield k+" phone",phone,k+" head",heads[k]
            yield k+" phone",phone,k+" shirt",m.batches[k+"front"]
            if f%15==0 or f in MATCH or (k=="M" and b.PHONE<=f<=415):
                yield k+" fingers",fingers,k+" phone",phone,.0045
            if "gun" in p:
                yield "phone",phone,"pistol",gun
                yield "phone",phone,"gun hand",active


def check(play):
    import numpy as np
    import re
    import subtitles
    import blocking as b
    lines={e["id"]:e for e in play.events}
    assert set(e["speaker"] for e in play.events)==set("MGB")
    assert lines["news"]["speaker"]=="B" and lines["news"]["text"].endswith("Your son is gay.")
    assert lines["menu"]["text"]=="Find out what his boyfriend likes to eat."
    assert lines["accept"]["text"]=="I won't accept him, Bob."
    assert lines["married"]["text"]=="I thought you would understand you're my husband."
    assert lines["wish"]["text"]=="I know, but I wish I had the ‘thought daughter’ instead."
    assert lines["wish"]["speaker"]=="M" and lines["married"]["speaker"]=="B"
    assert 1500<=play.N==lines["wish"]["end"]+12<=1800
    assert play.shots[-1]["visible"]==["M"] and play.shots[-1]["start"]>lines["married"]["end"]
    captions=subtitles.read((play.HERE/"candidate.srt").read_text())
    for caption in captions:
        assert not re.search(r"[‒–—―]|(?<!\w)-|-(?!\w)",caption["text"]), (
            "No dashes in subtitles. Split the caption at the pause.",caption)
    assert "‘thought daughter’ instead." in " ".join(" ".join(c["text"].split()) for c in captions[-2:])
    assert lines["course"]["end"]<b.TURN<b.TURN+22<lines["accept"]["start"]
    assert lines["quiet"]["end"]<b.BUZZ<b.PEEL<b.PHONE<lines["caller"]["start"]
    for f,shot in enumerate(play.cut):
        for k in shot["visible"]:
            if k=="B":
                continue
            p=play.pose(k,f)
            a,o,R,D=b.raised(p,k,f)
            wrist=p["P"]["wrist.R" if k=="M" else "wrist.L"]
            other=p["P"]["wrist.L" if k=="M" else "wrist.R"]
            gun,rot=p["gun"]
            assert np.linalg.norm(wrist-a["wrist"])<.001,(k,f,wrist)
            assert np.linalg.norm((gun-wrist)@D-b.GRIPS[k])<.0001 and rot[1,0]>.90
            if k=="G" or f<=b.PEEL:
                assert np.linalg.norm(other-o["wrist"])<.001,(k,f,other)
                assert abs(gun[1]-p["H"][1])<.08 and (gun[0]-p["H"][0])*(1 if k=="G" else -1)>.10
            if k=="M" and f>=b.PHONE:
                phone=p["phone"][0]
                assert np.linalg.norm(phone-other)<.11 and np.linalg.norm(phone-gun)>.32
                assert np.linalg.norm(wrist-other)>.28
            else:
                assert "phone" not in p


def check_stems(events,stems):
    import numpy as np
    import blocking as b
    lines={e["id"]:e for e in events}
    def rms(a,z,stem="foley"):
        return np.sqrt(np.mean(stems[stem][a*1600:z*1600]**2))
    for f in (b.BUZZ,b.BUZZ+15,1063):
        assert rms(f,f+8)>.02
    assert rms(1076,1118)<.001 and rms(b.TURN+16,b.TURN+20)>.006
    assert not stems["foley"][lines["accept"]["startSample"]:].any()
    assert rms(0,1584,"music")>.006
    for e in events:
        a,z=e["start"],e["end"]
        assert 0<rms(a,z,"music")<.19*rms(a,z,"dialogue"),e["id"]
