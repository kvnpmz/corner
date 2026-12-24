"""Review targets for When I Nod. Distances are metres."""
from characters import bob

CAST = {"B": bob}
HIDDEN = {
    "rush": "The coupe's plate between the men's legs.",
    "draw": "The pistol coming out of the holster, at belt level.",
    "knee": "Gus lifts his knee.",
    "brake": "The gap between the shoe and the door.",
    "approach": "Two shadows cross the light beneath the door.",
    "grab": "His fingers closing on Marv’s sleeve.",
    "latch": "The brass lever turns."
}
PRINCIPAL = {"landing":"G","signal":"G","catch":"G","slip":"G"}
SIGHTS = [(a,b,range(702,729,3),10.) for a,b in ("MG","GM")]
MATCH = [12,23,144,173,195,230,258,277,514,694,717,729,737,750,765,778,795,817,832,833,919,
         1059,1080,1097,1146,1278,1293,1453,1470,1471,1494]
POSES = {"M":[35,168,184,256,737,779,796,1101,1141,1157],
         "G":[21,231,708,735,753,773,792,817,833,1096,1141],"B":[507,1234,1480]}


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
    # Sample grips and check each frame of the moving props.
    for k in ("M","B"):
        if k not in people:
            continue
        p,m = people[k]
        man = play.cast[k]
        if "phone" in p:
            from staging import glass
            screen=Mesh()
            with screen.at(*p["phone"]):
                glass(screen)
            yield k+" fingers",mesh_checks.hands(m,man),k+" screen",screen
        if "phone" in p and (241<=f<=275 or 720<=f<=815 or f%6==0 or f==1495):
            phone=prop("phone",p)
            yield k+" phone",phone,k+" head",m.batches[man.design["maps"]["head"]]
            yield k+" grip",mesh_checks.hands(m,man),k+" phone",phone,.0045
        if "gun" in p and (165<=f<=209 or f%15==0):
            gun=prop("pistol",p)
            yield "right hand",mesh_checks.hands(m,man),"grip",gun,.008
            yield "pistol",gun,"black shirt",m.batches["Mfront"]
            if 165<=f<=184:
                from staging import holster
                leather=Mesh()
                holster(leather)
                yield "leather",leather,"slide",gun,.002
    if "G" in people:
        p,m=people["G"]
        if 740<=f<=844:
            door=Mesh()
            door.box([1.12,1.08,0],[.14,2.16,1.16],"543924")
            yield "Gus shoes",m.batches["elm"],"door and trim",door
        if "M" in people and 1083<=f<=1166:
            sleeve=people["M"][1].batches["Mfront"]
            yield "fingers",mesh_checks.hands(m,play.cast["G"]),"black sleeve",sleeve,.008


def check(play):
    import numpy as np
    import marv_pistol
    import subtitles
    import blocking as b
    lines = {e["id"]:e for e in play.events}
    assert lines["signal"]["speaker"]=="G"
    assert lines["answer"]["speaker"]=="B"
    assert lines["answer"]["text"]=="Marv, I'm your husband."
    assert play.N==lines["answer"]["end"]<=1800
    assert all("husband" not in e["text"].lower() for e in play.events[:-1])
    assert play.shots[-1]["visible"]==["B"] and play.shots[-1]["start"]>lines["people"]["end"]
    captions = subtitles.read((play.HERE/"candidate.srt").read_text())
    assert captions[-2]["text"]=="Marv," and captions[-1]["text"]=="I'm your husband."
    assert captions[-1]["start"]>lines["answer"]["start"]+10
    assert captions[-1]["end"]==play.N
    # Heads before leg, not a cut across the signal.
    assert all(play.cut[f]["id"]=="signal" for f in range(680,745))
    pitch=play.curves["M"][:,play.columns.index("pitch")]
    yaw=play.curves["M"][:,play.columns.index("yaw")]
    assert pitch[737]-pitch[729]>22 and pitch[737]-pitch[744]>21
    assert yaw[776]-max(yaw[770],yaw[782])>35
    assert lines["sunday"]["end"]<737<lines["yes"]["start"]
    # Read the foot from the continuous action even when the cut is on Marv.
    foot = {f:play.pose("G",f) for f in range(729,845)}
    for f,p in foot.items():
        ankle=p["P"]["foot.L"]
        front=ankle+p["R"]["foot.L"]@[0,-.055,.209]
        assert front[0]<.965 and ankle[1]>=.0919,(f,front,ankle)
        assert np.linalg.norm(p["P"]["foot.R"]-[.213,.092,.114])<.001
    assert foot[737]["P"]["foot.L"][1]<.095
    assert foot[765]["P"]["foot.L"][1]>.50 and foot[795]["P"]["foot.L"][1]>.58
    assert abs(foot[b.PLANT]["P"]["foot.L"][1]-.092)<.001
    # Barrel always down, clear of the other agent and in the opposite hand from the call.
    for f in range(165,play.shots[-1]["start"],4):
        p=play.pose("M",f)
        origin,R=p["gun"]
        end=origin+R@marv_pistol.MUZZLE
        assert end[0]<-.47 and end[1]<1.18 and R[1,0]<-.39 and R[0,0]<.01
        if f>=273:
            assert np.linalg.norm(p["phone"][0]-p["P"]["wrist.L"])<.11
    assert b.TURN>lines["course"]["end"] and b.TURN+22<lines["accept"]["start"]


def check_stems(events,stems):
    import numpy as np
    import blocking as b
    lines={e["id"]:e for e in events}
    def rms(a,z):
        window=stems["foley"][a*1600:z*1600]
        return np.sqrt(np.mean(window**2))
    assert rms(203,211)>.023 and rms(218,226)>.023
    assert rms(b.PLANT,b.PLANT+6)>.033
    assert rms(1079,1086)>.021 and rms(1104,1136)<.001
    assert rms(b.TURN+16,b.TURN+20)>.006
    assert not stems["foley"][lines["accept"]["startSample"]:].any()
    assert not stems["music"].any()
