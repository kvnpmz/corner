"""Above and Beyond. Daylight in the parked coupe, blue hour on the stakeout."""
from pathlib import Path
import look
import marv_pistol
import pink_coupe as coupe
from pink_coupe import fittings
from ensemble import men as palette
from directions import when
from model import Mesh
import play
import citation
import riders
import scooter
import town


def pose(k, f):
    return riders.rider(k, f, dict(zip(play.columns, play.row(k,f))), play.cut[f]["id"])


def stage(width, samples):
    global scope, fixed
    shader = coupe.shader().split("int episode(")[0] + Path(__file__).with_name("paint.glsl").read_text()
    scope = look.Look(width, samples=samples, samplers=coupe.SAMPLERS, episode=shader, once=samples==4)
    coupe.upload(scope)
    palette.upload(scope)
    marv_pistol.upload(scope)
    scope.plain("seal", citation.stationery())
    cabin = coupe.make(glass=False)
    citation.console(cabin)
    fittings.wipers(cabin,False)
    # The insert camera takes the mirror's place for dashboard close-ups.
    inside, mirror = {}, {}
    for name, data in cabin.pack().items():
        triangles = data.reshape(-1,3,12)
        x,y,z = triangles[:,:,:3].mean(1).T
        mask = (abs(x)<.139) & (y>1.173) & (y<1.329) & (z>.18) & (z<.27)
        if mask.any():
            mirror[name] = triangles[mask].reshape(-1,12)
        if (~mask).any():
            inside[name] = triangles[~mask].reshape(-1,12)
    fixed = dict(car=scope.upload(inside), mirror=scope.upload(mirror))
    for city in ("hall","street"):
        fixed[city] = scope.upload(town.street(city=="hall").pack())
    return scope


def prepare(f, batch_type=Mesh):
    shot = play.cut[f]
    layers = []
    for k in shot["visible"]:
        p, m = play.person(k, f, batch_type)
        layers.append(dict(mesh=m.pack(), bind=play.cast[k].bind,
                           uniforms=dict(cabin=2, artist="MG".index(k), anchor=p["S"], speech=float(p["talk"]))))
    extra = batch_type()
    if shot["id"] in ("pink","first","more","fan","empty","hand"):
        town.tickets(extra, f, shot["id"])
    if "G" in shot["visible"]:
        citation.citation(extra, f)
    if shot["id"] == "hand":
        with extra.at(*riders.pistol(f)):
            marv_pistol.draw(extra, 0, marv_pistol.PROP)
            with extra.at(marv_pistol.MUZZLE):
                marv_pistol.draw(extra, f-when("moment.report"), marv_pistol.FLASH)
    if shot["id"] in ("empty","flat","tip"):
        scooter.machine(extra, f)
    if extra.batches:
        layers.append(dict(mesh=extra.pack(), uniforms=dict(cabin=0)))
    return layers


def draw(f, layers, *, readback=None):
    shot = play.cut[f]
    dusk = {"pink":.7, "first":.16, "more":1., "fan":.44}.get(shot["id"], float(shot["set"]=="street"))
    full = shot["set"]=="street" or shot["id"] in ("post","salute","pad","lift")
    draws = fixed[shot["set"]] + fixed["car"] + (fixed["mirror"] if full else [])
    scene = [dict(draws=draws, uniforms=dict(cabin=0)), *layers]
    topple = scooter.tilt(f-when("moment.report"))/71 if shot["id"]=="tip" else 0.
    return scope.render(scene, play.lenses[f], dict(time=f/30, coupeTransmission=0., dusk=dusk, topple=topple),
                        clear=(.25,.32,.55),readback=readback)
