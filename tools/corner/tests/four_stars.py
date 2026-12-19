"""Opt-in benchmark fixture. Supply episode-local inputs to a fresh disposable fork only."""
import ast
import json
from pathlib import Path
import shutil
import sys

FIX = Path(__file__).resolve().parent / "fixtures"


def populate(root, short=False):
    src = root.parent / "archive/corner/part17"
    ep = root / "next"
    assert root.is_relative_to("/tmp") and root.resolve() == root and src.resolve() == src
    assert not any(p.is_symlink() for p in root.rglob("*"))
    assert not (ep/"staging.py").exists() and not json.loads((ep/"cues.json").read_text())["shots"]
    for d in ("media", "characters"):
        shutil.copytree(src/d, ep/d)
    for file in ("roster.py", "riders.py", "daylight.glsl", "grove.py", "road.py", "proof.py",
                 "captions_check.py", "test_coupe.py"):
        shutil.copy2(src/file, ep/file)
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
    (ep/"staging.py").write_text(stage)
    # Keep both glass passes. Queue the final pixels in the same buffer after the cabin copy.
    coupe = ep/"media/coupe.py"
    glass = coupe.read_text().replace("common=None, **options):", "common=None, readback=None, **options):")
    glass = glass.replace(", camera, common)", ", camera, common, readback=readback)")
    assert glass.count("readback=readback") == 2
    coupe.write_text(glass)
    (ep/"checks/night").mkdir(parents=True, exist_ok=True)
    if short:
        shutil.copy2(FIX/"short.json", ep/"cues.json")
        events = json.loads((src/"performance.json").read_text())[:2]
        lock = {e["id"]: [e["take"], e["path"], e["sha256"]] for e in events}
        (ep/"approved.json").write_text(json.dumps(lock))
        (ep/"readings.py").write_text('from pathlib import Path\nimport sound\nHERE=OUT=Path("next")\n'
                                     'V=HERE/"checks/night"\ndef conform():\n    return ' + repr(events) + '\n')
        (ep/"mix.py").write_text("""from readings import *
from board import compose
import numpy as np
from scipy.io import wavfile
x=np.zeros((compose(conform())['frames']*1600,2),'f')
for e in conform():
    x[e['startSample']:e['endSample']]=sound.wav(e['path'])[:,None]
wavfile.write(HERE/'audio/mix.wav',48000,x)
""")
        (ep/"gates.py").write_text("""import play
from scipy.io import wavfile
play.data()
rate,x=wavfile.read("next/audio/mix.wav")
assert rate==48000 and x.shape==(play.N*1600,2)
assert play.pose("M",play.beats["answer"]["peak"])["talk"]>1
assert play.pose("M",play.beats["swallow"]["peak"])["blink"]>.99
print("PASS clocks and silent reply")
""")
        return
    for file in ("SCRIPT.md", "approved.json", "checks/night/options.json", "readings.py", "mix.py",
                 "smoke.py", "exhaustive.py", "preflight.py", "boundary.py", "opening.py", "listen.py",
                 "performance_review.py", "eye_review.py", "sightlines.py"):
        shutil.copy2(src/file, ep/file)
    gates = (src/"gates.py").read_text().replace("art,actors=tracks(e,play.N)",
        'art,animation=tracks(e,play.N)\n    actors=animation["actors"]\n    assert animation["columns"]==COLUMNS')
    (ep/"gates.py").write_text(gates.replace("==dict(actors=actors,columns=COLUMNS)", "==animation"))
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
def inputs():
    # The first selected take also uses the original recording to key its attack repair.
    import readings
    raw = readings.sound.takepath(readings.BANK["M"][1], readings.ALT[0], "p17-four-1")
    return ['next/checks/night/options.json', raw]

def lead_in(driver,f,events):
    track=M if driver else G
    start=events[-1]['end']-(8 if driver else 0)
    if f<start:
        return keys(f,track[:-1]+[(start,*track[-1][1:])])
    return (0,0,0,0,0,0,0,0 if driver else -12)
"""
    (ep/"blocking.py").write_text(old)


if __name__ == "__main__":
    populate(Path.cwd(), sys.argv[1] == "short")
