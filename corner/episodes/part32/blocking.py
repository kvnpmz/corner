"""The men wait, both with a foot braced. The hat gets the first step."""
from directions import COLUMNS, when

def inputs():
    return ["library/vehicles/pink_coupe/v1/actors.glsl", "library/tex/corrugated.png"]

def ease(x):
    u=max(0,min(1,x))
    return u*u*(3-2*u)

def base(actor,frame,events,speech):
    if actor not in 'AB':
        return
    hat=actor=='B'
    t=frame-when('moment.pop')-(0 if hat else 3)
    if t>40:
        return
    fwd=ease(t/8)
    rise=ease((t-5)/10)
    tilt=26*fwd-20*ease((t-9)/8)-6*ease((t-16)/9)
    forward=.28 if hat else .35
    turn=ease((t-3)/13)
    # Lead with the eyes, followed by the head, shoulders and finally the feet.
    yaw=69*ease(t/8)*(1-ease((t-15-(0 if hat else 2))/7))
    return dict(y=-.406*(1-rise),z=-forward*(1-ease((t-2)/12)),
                bx=tilt,pitch=tilt*.39,yaw=yaw,by=54*turn*(1-ease((t-15-(0 if hat else 2))/7)),
                gazeX=13*ease(t/3)*(1-ease((t-3)/5)),
                ly=-.145*(1-rise)+.24*fwd*(1-ease((t-8)/10)),
                ry=-.145*(1-rise)+.17*fwd*(1-ease((t-8)/10)),
                lz=.04*(1-turn),rz=.04*(1-turn))
