"""Four Stars. All coordinates rendered relative to the moving driver and passenger."""
from pathlib import Path
import json
from PIL import Image
import numpy as np
import roster,registry,model,look,coupe,riders,road,grove
from characters import men,perform
from acting import camera
from board import compose
from model import Mesh
HERE=roster.HERE
ENGINE=roster.ENGINE
for module in (look,model,registry):
    assert Path(module.__file__).resolve().parent==ENGINE
washScale=.85
GLASS={'hook','offer','decoy','peace'}
OUTSIDE={'fly','apex','rush'}
def data():
    global B,N,shots,curves,cut,lenses,events
    events=json.loads((HERE/'performance.json').read_text())
    B=compose(events)
    N,shots=B['frames'],B['shots']
    cut=[s for s in shots for _ in range(s['duration'])]
    lenses=[camera(f,s) for f,s in enumerate(cut)]
    curves={k:np.array(v) for k,v in json.loads((HERE/'animation.json').read_text())['actors'].items()}

def make_cast():
    global cast
    cast={}
    for k in roster.order:
        module=registry.lookup(k)
        man=module.cast(k,module.paint(k))
        man.design.update(crown=None,tie=None)
        cast[k]=man

def setup(width=720,samples=4):
    make_cast()
    return stage(width,samples)
def stage(width,samples):
    global scope,sky
    src='\n'.join((HERE/f).read_text() for f in ('media/coupe.glsl','media/actors.glsl','daylight.glsl'))
    # The opaque-only early stencil path cannot write coverage for alpha-tested leaves.
    scope=look.Look(width,samples=samples,episode=src,samplers=coupe.SAMPLERS,once=False)
    if scope.first:
        scope.first.release()
        scope.first=None  # regular 4x depth test, transparent pixels never win stencil
    coupe.upload(scope)
    men.upload(scope)
    grove.upload(scope)
    m=Mesh()
    m.lathe([0,0,0],[(100*np.sin(a),100*np.cos(a)) for a in np.linspace(-1.555,1.555,17)],'ffffff','plaster',sides=32,spec=-19,tile=(12,6))
    sky=dict(draws=scope.upload(m.pack()))
    return scope

def rows(f):
    return {k:curves[k][f] for k in roster.order}
def pose(k,f):
    return riders.pose(k,f,road.steering(f),**dict(zip(perform.COLUMNS,curves[k][f])))
def person(k,f):
    p=pose(k,f)
    b=Mesh()
    module=registry.lookup(k)
    module.build(b,cast[k],p)
    module.dress(b,cast[k],p)
    riders.details(k,b,p)
    return p,b
def prepare(f,only=None):
    layers=[]
    for k in only or cut[f]['visible'] or roster.order:
        p,b=person(k,f)
        layers.append(riders.layer(k,b,cast[k].bind,p))
    return layers
def draw(f,actors,lens=None):
    key=cut[f]['id']
    lens=lens or lenses[f]
    common=dict(washScale=washScale,time=f/30,travel=float(road.distance(f)),cabin=0,mode=0)
    controls=coupe.Controls(travel=common['travel'],front_steer=road.steering(f))
    scene=[dict(mesh=road.scene(f),uniforms=dict(cabin=0)),sky]
    if key in GLASS:
        return coupe.through_glass(scope,lens,controls,cast='',scene=scene+actors,common=common,transmission=.945)
    car=coupe.layers(controls,cast='',glass=key in OUTSIDE)
    return scope.render(actors+car+scene,lens,common)
def render(f):
    return Image.fromarray(draw(f,prepare(f)))
