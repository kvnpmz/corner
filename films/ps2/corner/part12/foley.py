"""Small-room clap reflections, parquet, cutlery and a collapse in three weights."""
from sound import *
def effects(n,t,end,a,guard):
    rng=np.random.default_rng(16)
    fx=np.zeros((n,2),'f')
    def knock(at,level,pan,f,d=.17,noise=.38):
        if at>=n/rate:return
        u=np.arange(round(d*rate))/rate
        x=(np.sin(2*np.pi*u*f*(1-.18*u/d))+noise*filt(rng.normal(size=len(u)),[max(45,f*.44),min(12000,f*6)]))*np.exp(-5*u/d)
        add(fx,x,at,level,pan,.001)
    for i in range(260):
        at=guard/rate+rng.random()*2.13
        if at>3:at=round(at*4)/4+rng.normal()*.042
        knock(at,rng.uniform(-54,-44),rng.uniform(-.72,.72),rng.uniform(660,1550),.115,7)
    for i in range(8):
        knock(4+i*.5,-35,.42,1100,.11,8)
    for at in (3.19,3.54,4.31,a['appeal']+.93):
        knock(at,-31,-.23,218,.26,2)
    for at in np.arange(4.5,n/rate,.25):
        if abs(at-t['son'])<1.6:continue
        knock(at+rng.normal()*.02,-39 if rng.random()<.54 else -44,rng.uniform(-.51,.51),rng.uniform(153,393),.106,3)
    for at in (a['down']+.9,a['frames']+.8):
        knock(at,-40,.24,1690,.48,.06)
    for i in range(6):
        knock(a['run']+.16+i*.185,-34+i*.72,-.34+i*.1,152,.125,1.58)
    knock(t['got']+.095,-31,0,96,.31,1.6)
    for dt in [.09,.52]:knock(a['pivot']+dt,-30,.17,174,.22,1.9)
    impact=end['cake']-.12
    for dt,db,f in [(0,-24,83),(.119,-28,166),(.34,-28,132)]:
        knock(impact+dt,db,.19,f,.35,3.8)
    u=np.arange(round(.56*rate))/rate
    add(fx,(np.sin(2*np.pi*1582*u)+.36*np.sin(2*np.pi*3082*u))*np.exp(-8*u),impact+.62,-33,.39,.001)
    assert not np.any(fx[:guard])
    return fx
