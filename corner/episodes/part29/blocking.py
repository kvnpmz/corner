"""Two ends of a very short desk."""
from directions import when
from math import sin

def inputs():
    return ['library/vehicles/pink_coupe/v1/actors.glsl']

def e(f,a,b):
    t=min(1.,max(0.,(f-a)/(b-a)))
    return t*t*(3.-2.*t)

def rising(t):
    lean=e(t,0,25)-e(t,32,79)
    up=.48*e(t,22,54)+.53*e(t,32,75)-.01*e(t,75,85)
    return dict(y=.554+.406*up-.008*(e(t,6,18)-e(t,18,32)),
                z=.191*e(t,13,64)+.014*(e(t,18,42)-e(t,42,68)),
                seat=1-up,bx=6+25*lean-7*e(t,43,80),
                pitch=-2+3*e(t,28,77)+11*(e(t,0,18)-e(t,22,60)))

def base(actor,f,events,speech):
    if actor=='M':
        t=f-when('shot.standing.start')
        p=rising(t)
        p['bx']+=5.5*(e(f,248,273)-e(f,299,331))-4*(e(f,322,351)-e(f,390,414))
        p['pitch']-=3.7*(1-e(t,3,30))
        p['pitch']-=2.3*(e(f,552,583)-e(f,722,771))
        p['pitch']-=2.7*(e(t,61,80)-e(t,219,241))
        p['roll']=1.8*sin(.031*f)
        return p
    return dict(bx=4.7*(e(f,1009,1054)-e(f,1086,1119)),
                roll=.65*sin(f*.04),pitch=1.6*(e(f,682,741)-e(f,859,897)))

def camera(f,shot):
    # The doorway frames his approach. Let him close to the lens.
    if shot['id']=='notice':
        u=e(f,3,72)
        return [-.258-.179*u,1.303+.108*u,.034],[-.09,1.303+.16*u,3.24-1.87*u],38.5
    raise ValueError(shot['id'])
