"""One street, a dark coupe and a moving, partly reflective pane."""
from pathlib import Path
import numpy as np
import business
import look
import play
import pink_coupe as coupe
from ensemble import men as palette, studio
from pink_coupe import fittings
from model import Mesh
from directions import when
from motion import ease
import blocking as b
import props
import street


def pose(k, f):
    p = business.pose(k, f)
    if k == "G":
        return p
    if f < when("moment.radio"):
        return b.unlock(p, f)
    fittings.in_car(p,driver=True)
    return b.driver(p,f)


def raised_glass(triangles, height):
    """Cut the side glass before both the depth and colour passes.

    At four samples the renderer writes depth even where a fragment shader
    would discard a pixel. The opening above the glass needs no triangles.
    Keep each crossing in the same winding order as the original window.
    """
    if height >= 1:
        return triangles
    vertices = []
    for tri in triangles.reshape(-1,3,12):
        distance = .973 + .318*height + .027*tri[:,2] - tri[:,1]
        clip = []
        for j, point in enumerate(tri):
            a, b = distance[j-1], distance[j]
            if (a < 0) != (b < 0):
                clip.append((a*point-b*tri[j-1])/(a-b))
            if b >= 0:
                clip.append(point)
        for j in range(2,len(clip)):
            vertices.extend((clip[0],clip[j-1],clip[j]))
    return np.array(vertices,dtype=np.float32).reshape(-1,12)



def stage(width, samples):
    global scope, street_layer, car, pane
    src = "".join((coupe.HERE/name).read_text() for name in ("coupe.glsl","actors.glsl"))
    src += studio.SHADOWS + Path(__file__).with_name("midnight.glsl").read_text()
    scope = look.Look(width,samples=samples,samplers=coupe.SAMPLERS,episode=src,once=samples==4)
    coupe.upload(scope)
    palette.upload(scope)
    props.textures(scope)
    street_layer = scope.upload(street.lot(scope))
    car = dict(draws=scope.upload(coupe.make(glass=False).pack()),uniforms=dict(cabin=0))
    window = coupe.make(omit=set(coupe.RIG["parts"])-{"glass_L"}).pack()
    window["flat"][:,11] = 60
    pane = window["flat"]
    tex = scope.ctx.texture((scope.w,scope.h), 4, dtype="f2")
    scope.atlas["inside"] = tex
    scope.interior = scope.ctx.framebuffer([tex])
    return scope


def prepare(f,batch_type=Mesh):
    layers,shadows = [],[]
    extra = batch_type()
    props.radio(extra,f)
    if f < 28:
        props.key(extra,f)
    if when("moment.buzz") <= f < when("moment.six+20"):
        with extra.at(*b.phone(f)):
            props.handset(extra,f)
    for k in play.cut[f]["visible"]:
        p,m = play.person(k,f,batch_type)
        if k == "G":
            props.hat(extra,p)
        elif f >= when("moment.lift"):
            props.lotion(extra,f)
        if not p["sit"]:
            shadows.extend(studio.under(p))
        layers.append(dict(mesh=m.pack(),bind=play.cast[k].bind,
                           uniforms=dict(cabin=2,artist="MG".index(k),anchor=p["S"],speech=float(p["talk"]))))
    layers.append(dict(mesh=extra.pack(),uniforms=dict(cabin=0)))
    return [dict(uniforms=dict(cabin=0,**studio.shades(shadows))),*layers]


def draw(f, layers, *, readback=None):
    lens = play.lenses[f]
    scene = [dict(layers[0],draws=street_layer),car,*layers[1:]]
    light = ease(f,"moment.buzz","moment.buzz+9") - ease(f,"moment.six+5","moment.six+22")
    age = (f-when("moment.close"))/30
    common = dict(time=f/30,raised=b.pane(f),glow=light,age=age,coupeTransmission=0.)
    glass = raised_glass(pane,common["raised"]) if common["raised"] > 0 else ()
    sky = (.063,.084,.184)
    if len(glass) and play.cut[f]["id"] not in ("light","miss"):
        scope.render(scene,lens,common,clear=sky)
        scope.ctx.copy_framebuffer(scope.interior, scope.out)
        scene.append(dict(mesh={"flat":glass},bind={"coupeView":"inside"},uniforms={"cabin":0}))
    return scope.render(scene,lens,common,clear=sky,readback=readback)
