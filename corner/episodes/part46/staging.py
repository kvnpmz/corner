"""One office. One parking space, seen on three Thursdays."""
from pathlib import Path

import business
from ensemble import men as palette
import look
from model import Mesh
import pink_coupe as coupe
import play

import interview
import hotel
from characters import thursday


def pose(k, f):
    p = business.pose(k, f)
    if k == "D" and play.cut[f]["id"] == "tank":
        return thursday.cradle(p)
    return interview.seated(k, p, f) if k in "MG" else p


def stage(width, samples):
    global scope, sets
    shader = coupe.shader().split("int episode(")[0] + Path(__file__).with_name("paint.glsl").read_text()
    scope = look.Look(width, samples=samples, samplers=coupe.SAMPLERS, episode=shader, once=samples==4)
    coupe.upload(scope)
    palette.upload(scope)
    scope.plain("gas", interview.lettering("O₂", 168, 148, "0d4738", "fff2da", 99))
    scope.plain("rec", interview.lettering("REC", 256, 112, "ffedbc", "253034", 90))
    scope.plain("sign", interview.lettering("RAMADA", 640, 126, "ffdf90", "592033", 103))
    sets = {"office": scope.upload(interview.room().pack()), "hotel": scope.upload(hotel.forecourt().pack())}
    return scope


def prepare(f, batch_type=Mesh):
    layers = []
    for k in play.cut[f]["visible"]:
        p, m = play.person(k, f, batch_type)
        layers.append(dict(mesh=m.pack(), bind=play.cast[k].bind,
                           uniforms=dict(cabin=2, artist="MGP".index(k) if k!="D" else 0, anchor=p["S"], speech=float(p["talk"]))))
    if play.cut[f]["set"] == "office":
        m = batch_type()
        interview.moving(m, f)
        layers.append(dict(mesh=m.pack(), uniforms=dict(cabin=0)))
    return layers


def draw(f, layers, *, readback=None):
    place = play.cut[f]["set"]
    fixed = dict(draws=sets[place], uniforms=dict(cabin=0))
    return scope.render([fixed,*layers], play.lenses[f],
                        dict(time=f/30, coupeTransmission=0., outside=int(place=="hotel"),
                             recording=float(interview.live(f))), readback=readback)
