import json,math,statistics
a=json.load(open('old/part12/animation.json'))
c=json.load(open('old/part12/cameras.json'))['frames']
# From src/render.py::build, src/scene.py::key
eye=(.18,.797,.335)
aim=(0,.14,.15)
def norm(v):return tuple(x/math.hypot(*v) for x in v)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
z=norm(sub(eye,aim));x=norm(cross([0,0,1],z));y=cross(z,x)
def inside(p):
    d=sub(p,eye)
    dep=-dot(z,d)
    return .16<=dep<=4 and max(abs(dot(x,d)),abs(dot(y,d))) <= dep*math.tan(math.radians(56))
def info(points):
    print('samples',len(points),'in fixed lamp frustum',sum(map(inside,points)),'outside window plane',sum(p[2]<-.74 for p in points),'x y z ranges',[(round(min(g),2),round(max(g),2)) for g in zip(*points)])
    print('distance from lamp, nearest median farthest',*[round(func([math.dist(eye,p) for p in points]),3) for func in (min, statistics.median,max)])
full=[a['actors'][w][f][:3] for f,s in enumerate(a['show']) for w in s]
info(full)
info([p[4:7] for p in c])
info([(.0,.531,.049)])
