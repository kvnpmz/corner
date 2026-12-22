"""Independent checks on the filmed poses and the actual Foley file."""
import numpy as np
from scipy.io import wavfile
from functools import lru_cache
import blocking as b
import stalls

def inputs():
    return ['episodes/part21/audio/foley.wav']

def click(base):
    # The bed is panned .18 right, the pawl .08 left. Reject the bed.
    rate,x=wavfile.read(inputs()[0])
    assert rate==48000
    a=(base+566)*1600
    y=x[a:a+6400]@b.A([1.18,-.82])
    return a+int(np.flatnonzero(abs(y)>.036)[0])

def gap(a,b):
    # Separating axis test in plan view, signed distances in metres.
    pa,ra,wa=a
    pb,rb,wb=b
    axes=np.column_stack((ra,rb))
    return np.max(abs((pb-pa)@axes)-wa@abs(ra.T@axes)-wb@abs(rb.T@axes))

def walk(t):
    def box(o,r,centre,width,depth):
        return (o+r@[centre,0,0])[[0,2]],r[::2,::2],np.array([width,depth])
    boots=[]
    for s in (-1,1):
        o,r=stalls.shoe(t,s)
        boots.append(box(o+r@[0,0,.059],r,0,.09,.152))
    outer,inner=stalls.door_angles(t)
    main=box(b.A([.59,0,3.12]),b.ry(outer),.53,.53,.062)
    stall=box(b.A([1.61,0,1.83]),b.ry(inner),-.51,.51,.048)
    objects=[main,stall]
    if t>95:objects.append(box(stalls.case_origin(t),np.eye(3),0,.088,.221))
    return min(gap(*boots),*(gap(boot,obj) for boot in boots for obj in objects))

def constraints(play,c):
    import screening
    from board import compose
    start=play.events[-1]['end']
    @lru_cache(96)
    def gear(f):
        return b.tool(dict(zip(play.columns,play.row('M',f))))
    def bug(f):
        return stalls.attachment(f-start,gear(f)[2])
    def sight(f):
        a=screening.landmarks('G',f,play.pose('G',f))
        return a['centre'],a['ray'],play.pose('B',f)['P']['wrist.R']-[0,.216,0]
    def clearance(f):
        h,el,tip=gear(f)
        # The wide corner of the clip must pass under the divider before it can cross it.
        edge=.522
        return min(edge-el[0]-.011,edge-h[0]-.032,
                   max(edge-tip[0]-.042,.193-tip[1]-.02))
    c.contact('spring',(start+223,start+581),lambda f:(gear(f)[2]+[.025,0,0],
          stalls.case_origin(f-start)+[-.056,.024,.175]),tolerance=.0002,every=True)
    c.ownership('bug',[(0,start+568,'tip'),(start+568,play.N,'foot')],lambda f:bug(f)[1])
    c.foley('click',start+568,lambda:click(start),tolerance_samples=1600)
    c.clearance('divider',(start+129,start+627),clearance,minimum=.002,every=True)
    c.clearance('walk',(start+6,start+1016),lambda f:walk(f-start),minimum=.01,every=True)
    c.continuity('bug',lambda f:bug(f)[0],max_jump=.025)
    c.eyeline('follow',(0,61),sight,degrees=9)
    c.dialogue('retime',compose,duration_frames=(-2,4))

def properties(play,st):
    def hinge(f):
        p=b.sheet(f-play.events[-1]['end'])
        assert np.array_equal(p[0],b.HINGE)
        assert np.max(abs(np.linalg.norm(np.diff(p,axis=0),axis=1)-.0126))<1e-7
        assert max(p[:,0])<.521
    return {'paper.hinge':(st.integers(385,play.N-1),hinge)}

def frames(play):
    return [1,15,29,59,60,64,76,97,304,397,420,453,501,540,582,593,640,822,886,946,947,948,988,1082,1111,1434,1564,1685,1696]
