"""Live safety, timing, contacts and coverage. All quantities in metres, frames and samples."""
import numpy as np
from functools import lru_cache
from pathlib import Path
import road,riders,coupe
from cabin import FLOOR,HUB,TILT,RADIUS
from model import A,rx,ry,norm
from board import compose
from scipy.io import wavfile

def inputs():
    return [str(p) for d in ['library/cast','next/media'] for p in Path(d).rglob('*') if p.is_file()]+['next/audio/foley.wav','next/audio/mix.wav','next/candidate.srt','next/daylight.glsl']
def frames(play):
    return [0,6,12,25,53,59,60,65,66,156,508,542,666,810,874,1000,1007,1118,1205,1464,1473,1532,1540,1556,1576]

def check_frame(play,f,image):
    rgb=np.asarray(image.convert('RGB'))
    assert rgb.std()>16 and 25<rgb.mean()<220,(f,rgb.mean(),rgb.std())
    if play.cut[f]['id'] in play.OUTSIDE:
        r,g,b=rgb.astype(float).transpose(2,0,1)
        assert np.mean((r>g+28)&(b>g+3))>.01,(f,'paint')
def properties(play,st):
    def road_test(f):
        d=road.distance(f)
        assert 14<(road.distance(f+1)-d)*30<27 and abs(road.steering(f))<1
        R=road.relative(f)[1]
        assert np.linalg.norm(R.T@R-np.eye(3))<1e-10
        for key in ('wheel_front_L','wheel_rear_R'):
            ctl=coupe.Controls(travel=d,front_steer=road.steering(f))
            assert abs(np.linalg.det(ctl.rotation(key))-1)<1e-7
    return {'travel':(st.integers(0,play.N-1),road_test)}

def sight(p):
    return norm(p['R']['head']@ry(p['gaze'])@rx(-p['look'])@[0,0,1])
def grip(p,f,sign):
    ctl=coupe.Controls(front_steer=road.steering(f))
    center=HUB+RADIUS*ctl.rotation('steering')@rx(TILT)@[sign*np.cos(.22),np.sin(.22),0]
    # The rim tube radius is 16 mm. Match an actual inner hand vertex to the rim surface near the contact.
    hand=p[sign]
    local=(hand-HUB)@rx(TILT)
    unit=local.copy()
    unit[:,2]=0
    circle=HUB+RADIUS*norm(unit)@rx(TILT).T
    dist=np.linalg.norm(hand-circle,axis=1)
    near=np.linalg.norm(circle-center,axis=1)<.037
    i=np.argmin(np.where(near,abs(dist-.016),np.inf))
    assert near[i] and np.min(dist[near])<.0165
    return hand[i],circle[i]+.016*norm(hand[i]-circle[i])
def hand_points(p):
    rig=riders.rig
    mats=rig.matrices(p['R'],p['P'])
    out={}
    for s,side in riders.SIDES:
        q,_=rig.skin(p['R'],p['P'],rig.hands[side+'xyz'],rig.hands[side+'weight'],matrices=mats)
        out[s]=p['P']['wrist.'+side]*.16+.84*q
    return out

def constraints(play,c):
    @lru_cache(120)
    def driver(f):return play.pose('M',f)
    @lru_cache(120)
    def hands(f):return hand_points(driver(f))
    c.dialogue('retime',compose,duration_frames=(-2,4),lines=['car','one','quiet','stop'])
    for side,s in [('left',1),('right',-1)]:
        c.contact(side,(0,play.N),lambda f,s=s:grip(hands(f),f,s),tolerance=.004)
    c.continuity('wheel',lambda f:driver(f)['P']['wrist.L'],max_jump=.003)
    c.continuity('steering',lambda f:(road.steering(f),0.,0.),max_jump=.025)
    def road_look(f):
        p=driver(f)
        return p['H'],sight(p),p['H']+A([0,0,32])
    c.eyeline('road',(0,play.N),road_look,degrees=6.)
    c.clearance('knee',(0,play.N),lambda f:float(np.linalg.norm(driver(f)['P']['lowerleg01.L']-HUB)-RADIUS-.016-.07),minimum=.01)
    _,audio=wavfile.read('next/audio/foley.wav')
    from scipy.signal import butter,sosfilt
    for onset,hz in [(1000,1174),(1007,1568)]:
        seg=audio[(onset-1)*1600:(onset+2)*1600,0]
        wave=sosfilt(butter(2,[hz-80,hz+80],fs=48000,btype='bandpass',output='sos'),seg)
        start=int(np.flatnonzero(abs(wave)>.3*np.max(abs(wave)))[0])+(onset-1)*1600
        c.foley(f'signal{onset}',onset,lambda start=start:start,tolerance_samples=360)
