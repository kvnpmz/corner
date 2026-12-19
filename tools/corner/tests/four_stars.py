"""Opt-in benchmark fixture. Supply episode-local inputs to a fresh disposable fork only."""
import ast
import json
from pathlib import Path
import shutil
import sys
import textwrap

FIX = Path(__file__).resolve().parent / "fixtures"


def populate(root, short=False):
    src = root.parent / "archive/corner/part17"
    ep = root / "next"
    assert root.is_relative_to("/tmp") and root.resolve() == root and src.resolve() == src
    assert not any(p.is_symlink() for p in root.rglob("*"))
    assert not (ep/"staging.py").exists() and not json.loads((ep/"cues.json").read_text())["shots"]
    shutil.copytree(src/"media", ep/"media")
    for file in ("riders.py", "daylight.glsl", "grove.py", "road.py", "test_coupe.py"):
        (ep/file).write_text((src/file).read_text().replace("from characters", "from ensemble"))
    # Retain exact scene geometry, shaders and rig. No board or camera import in staging.
    old = (src/"play.py").read_text()
    stage = (old[:old.index("def data")] + old[old.index("def make_cast"):])
    stage = stage.replace("from acting import camera\nfrom board import compose", "import play")
    stage = stage[:stage.index("def make_cast")] + """
palette=men
details=riders.details
def fit(k,man):
    man.design.update(crown=None,tie=None)
""" + stage[stage.index("def stage"):stage.index("def rows")] + stage[stage.index("def pose"):stage.index("def person")]
    stage += """
def prepare(f,batch_type):
    layers=[]
    for k in cut[f]['visible'] or roster.order:
        p,b=play.person(k,f,batch_type)
        layers.append(riders.layer(k,b,play.cast[k].bind,p))
    return layers
""" + old[old.index("def draw"):old.index("def render")]
    stage = (stage.replace("actors,lens=None):", "actors,lens=None,*,readback=None):")
             .replace("transmission=.945)", "transmission=.945,readback=readback)")
             .replace("scene,lens,common)", "scene,lens,common,readback=readback)"))
    stage = stage.replace("curves[k][f]", "play.row(k,f)").replace("cut[f]", "play.cut[f]").replace("lenses[f]", "play.lenses[f]")
    (ep/"staging.py").write_text(stage.replace("from characters", "from ensemble"))
    # Keep both glass passes. Queue the final pixels in the same buffer after the cabin copy.
    coupe = ep/"media/coupe.py"
    glass = coupe.read_text().replace("common=None, **options):", "common=None, readback=None, **options):")
    glass = glass.replace(", camera, common)", ", camera, common, readback=readback)")
    assert glass.count("readback=readback") == 2
    coupe.write_text(glass)
    (ep/"checks/night").mkdir(parents=True, exist_ok=True)
    adapt_audio(src, ep, short)
    if short:
        shutil.copy2(FIX/"short.json", ep/"cues.json")
        return
    for name in ("preflight.py", "exhaustive.py"):
        (ep/name).write_text((src/name).read_text().replace("from characters", "from ensemble"))
    test = (src/"test_preflight.py").read_text()
    (ep/"test_preflight.py").write_text(test.replace("except AssertionError:pass\nprint",
                                                     "except (ValueError,AssertionError):pass\nprint"))
    marks = ast.literal_eval(ast.parse((src/"board.py").read_text()).body[1].value)
    shots = [dict(id=k, at=f"line.{line}.start{d:+}" if line!="end" else "line.stop.end-3",
                  camera="car", visible=list(who), action=text, set="expressway")
             for k,line,d,who,text in marks]
    actions = json.loads((FIX/"ending.json").read_text())
    scene = dict(version=1, title="Four Stars", end="line.stop.end+44", actors={"M":{}, "G":{}},
                 cameras={"car":"python"}, shots=shots, actions=actions)
    (ep/"cues.json").write_text(json.dumps(scene, indent=1))
    # Retain the lead-in, custom lens, road vibration and breathing. Strip the old ending.
    old = (src/"acting.py").read_text()
    old = old[:old.index("(1542,")] + "]\n" + old[old.index("G=["):]
    old = old[:old.index("(1549,")] + "]\n" + old[old.index("def performance"):]
    old = old.replace(",1550]", "]").replace(",1558]", "]")
    old = old[:old.index("step=1.02")] + "step=0)\n\n" + old[old.index("def camera"):]
    old = old.replace("def performance", "def base")
    old = old.replace("keys(f,M if driver else G)", "lead_in(driver,f,events)")
    old += """
def lead_in(driver,f,events):
    track=M if driver else G
    start=events[-1]['end']-(8 if driver else 0)
    if f<start:
        return keys(f,track[:-1]+[(start,*track[-1][1:])])
    return (0,0,0,0,0,0,0,0 if driver else -12)
"""
    (ep/"blocking.py").write_text(old.replace("from characters", "from ensemble"))


def adapt_audio(src, ep, short):
    """Retain the creative inputs. Derive the equivalent settings from the actual edit."""
    events = json.loads((src/"performance.json").read_text())
    if short:
        events = events[:2]
    options = json.loads((src/"checks/night/options.json").read_text())
    lines = {}
    last = 0
    for i,e in enumerate(events):
        key = e["id"]
        reads = []
        for j, option in enumerate(options):
            r = option[i]
            item = dict(tag=f"p17-{key}-{j}", delivery=r.get("delivery", r["text"]))
            if key == "four" and j:
                item["repair"] = "attack"
            reads.append(item)
        pick = next(j for j,row in enumerate(options) if row[i]["sha256"] == e["sha256"])
        lines[key] = dict(reads=reads, pick=pick, why="Archived Four Stars selection",
                          direction=e["direction"], gap=e["start"]-last)
        last = e["end"]
    (ep/"voices.json").write_text(json.dumps(dict(lines=lines)))
    script = (src/"SCRIPT.md").read_text()
    (ep/"SCRIPT.md").write_text(script.split("**M / stars**")[0] if short else script)
    hooks = """import numpy as np
import sound
def repair(key,name,x):
    ms=np.arange(len(x))/48
    ramp=np.interp(ms,[0,88,107,185,197,208,210],[0,0,1,1,.62,0,0])
    return x+17*ramp*sound.filt(x,1500,'highpass')
"""
    if short:
        (ep/"mix.py").write_text("def design(session): pass\n")
        (ep/"craft.py").write_text(hooks + """
def check(play):
    assert play.pose("M",play.beats["answer"]["peak"])["talk"]>1
    assert play.pose("M",play.beats["swallow"]["peak"])["blink"]>.99
""")
        return
    (ep/"craft.py").write_text(hooks + """
ISOLATED_UNTIL=96000
SILENCE=[("music",1185*1600,1577*1600)]
POSES={"M":[0,157,542,810,1040,1138,1540,1565],"G":[55,450,676,810,1212,1480,1576]}
MATCH=[0,6,12,25,53,59,60,65,66,156,508,542,666,810,874,1000,1007,1118,1205,1464,1473,1532,1540,1556,1576,29,136,137,208,209]
HIDDEN={"rim":"Hands on the steering wheel"}
CONTRAST=["beat","quote","theory"]
BLUE=["alarm","private","count","sidejob","mercy","truth","phone","quote"]
SIGHTS=[("G","M",[70,90,314,406,497,580,629,729,943,1031,1190,1232,1258,1478,1499,1530],15)]

def check(play):
    e=play.events
    assert len(e)==19 and e[0]["text"]=="Four!" and e[0]["speaker"]=="M" and e[0]["startSample"]==0
    assert e[1]["startSample"]>96000 and e[-1]["text"]=="Does this guy ever shut up?"
    assert e[-1]["end"]+44==play.N and 1500<=play.N<=1800
    assert play.shots[0]["id"]=="hook" and play.shots[-1]["id"]=="peace"
    assert all(15<fov<80 for _,_,fov in play.lenses)
    assert play.curves["G"][1472,16]-play.curves["G"][1464,16]>35
    assert np.ptp(play.curves["G"][1464:1473,7])<2

def check_stems(events, stems):
    assert not any(s[:96000].any() for s in (stems["atmosphere"],stems["music"],stems["foley"]))
    assert not stems["mix"][events[0]["samples"]+2048:96000].any()

def review(play,movie,reports):
    from preflight import sight
    angles=[np.degrees(np.arccos(sight(play.pose("M",f))[2])) for f in range(play.N)]
    assert max(angles)<6 and len(reports["performance"]["lines"])==19
    reports["sightlines"]["roadMax"]=float(max(angles))
""")
    mix = (src/"mix.py").read_text()
    helpers = mix[mix.index("rng="):mix.index("for e in events:")]
    music = mix[mix.index("t=axis(n/rate"):mix.index("sound.master")]
    levels = mix[mix.index("db={'four'"):mix.index("    add(voice")].strip()
    reflection = mix[mix.index("    if f:"):mix.index("t=axis(n/rate")]
    (ep/"mix.py").write_text("""import sound
from sound import add,filt,rate
import numpy as np
from scipy import signal
GAIN=.45
""" + helpers + """
def levels(e):
    k,w=e["id"],e["speaker"]
    """ + levels + """
    return dict(db=db,pan=.052 if w=='M' else -.052,fade=.0017)

def reflection(session,e,x):
    f,air=e['start'],session.stems['atmosphere']
""" + reflection + """
def design(session):
    n,times=session.samples,session.times
    voice,air,fx,score=session.stems.values()
""" + textwrap.indent(music, "    "))


if __name__ == "__main__":
    populate(Path.cwd(), sys.argv[1] == "short")
