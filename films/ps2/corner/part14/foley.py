from sound import *
def effects(n,t,end,a,guard):
    rng=np.random.default_rng(135)
    fx=np.zeros((n,2),'f')
    def knock(at,level,pan,f,d=.17,noise=.38):
        u=np.arange(round(d*rate))/rate
        x=(np.sin(2*np.pi*u*f*(1-.18*u/d))+noise*filt(rng.normal(size=len(u)),[max(45,f*.44),min(12000,f*6)]))*np.exp(-5*u/d)
        add(fx,x,at,level,pan,.001)
    def cloth(at,d,level,pan):
        u=np.arange(round(d*rate))/rate
        x=filt(rng.normal(size=len(u)),[335,3450])*np.sin(np.pi*u/d)**2
        add(fx,x,at,level,pan)
    def snap(at):
        for j in (0,7/30):
            knock(at+j,-28,.04,1270,.112,5)
            knock(at+j+.004,-34,.05,3180,.186,.16)
            knock(at+j+.007,-37,-.05,5080,.146,.25)
    for at in [a['snap']+.2,a['wince']-9/30,a['again']-8/30]:snap(at)
    for at in [3.53,a['exit']+.2,a['catch']-.04,a['one']+.05,a['give']+1.6,a['two']+.08,a['keep']+.88]:cloth(at,.39,-35,.12)
    for offset,pan in [(14,-.23),(14.55,.23),(29,.19),(44,-.23),(44.55,.23),(59,.21)]:
        knock(a['enter']+offset/30,-33,pan,125,.23,1.5)
    for at in [a['snap']-.22,a['bite']-13/30,a['son']-.15,a['offer']+.37,a['signal']+8/30,a['look']+.61]:
        knock(at,-38,.21,1802,.281,.31)
        knock(at+.024,-42,.17,2766,.203,.1)
    for j in range(7):knock(a['wave']+.18*j,-38+j*.7,.3-j*.035,93,.175,2.1)
    for at in (a['gold'],a['again']):
        cloth(at+.21,.25,-33,.1)
        knock(at+14/30,-31,.075,244,.154,3)
    for k in ('wave','encore'):
        for i in range(6 if k=='wave' else 4):
            for j in range(2):
                at=a[k]+((13 if k=='wave' else 5)+26.49*i+j*7)/30
                for r in range(11):
                    knock(at+rng.normal()*.024,-37-i*1.9+rng.uniform(-2,2),rng.uniform(-.84,.84),rng.uniform(520,1860),rng.uniform(.105,.209),7)
        for i in range(20):
            u=np.arange(rng.integers(23200,72000))/rate
            phi=np.cumsum(2*np.pi*(rng.uniform(187,407)+126*np.sin(np.pi*u/u[-1])+8*np.sin(31*u))/rate)
            choir=sum(np.sin(h*phi+rng.random())/(h**1.2) for h in range(1,7))
            x=choir*np.sin(np.pi*u/u[-1])**2
            add(fx,x,a[k]+rng.random()*.79,rng.uniform(-45,-39),rng.uniform(-.88,.88))
    for at in [a['feed']-7/30,a['keep']-8/30]:
        knock(at,-24,.015,433,.12,4)
        knock(at+.081,-30,.08,937,.118,5)
        u=np.arange(35040)/rate
        x=np.sin(2*np.pi*318*u+1.3*np.sin(153*u))+.52*filt(rng.normal(size=len(u)),[1200,4300])
        add(fx,x*(.63+.37*np.sin(79*u)),at+.234,-33,.24,.038)
    cloth(a['keep']+1.34,.31,-31,.13)
    knock(a['keep']+51/30,-32,-.2,298,.083,1.7)
    assert not fx[:guard].any()
    return fx
