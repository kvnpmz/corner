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
    for at in [3.81,a['round']+.38,a['round']+.63,a['bid']+.95,a['breakfast']+.71,a['order']+2.88,t['fitted']-.47,end['once']+.38]:
        knock(at,-43,.58,1809,.34,.12)
        knock(at+.014,-47,.58,2933,.21,.02)
    for at in [a['tip'],a['tip']+.49,a['polite']+.09,a['brake']+.12,a['brake']+.38,a['elastic'],a['peel'],a['nest']+.53,a['nest']+1.6,a['thirds']+.13,a['thirds']+.63,a['thirds']+1.18]:
        cloth(at,.34,-35,.17)
    knock(a['brake']+.22,-31,-.19,87,.31,1.2)
    for u in [1.12,1.32,1.49]:knock(a['brake']+u,-34,.35 if u>1.14 else -.38,127,.24,2)
    for i in range(2):
        at=a['peel']+.34+.14*i
        u=np.arange(9600)/rate
        add(fx,np.sin(2*np.pi*(172*u+6*(1-np.exp(-60*u))))*np.exp(-21*u),at,-28,i-.5,.001)
        knock(at,-34,i-.5,670,.122,7)
    slap=a['cheer']-.19
    knock(slap,-23,0,142,.18,2.1)
    knock(slap+.004,-27,0,877,.11,10)
    for i in range(185):
        at=slap+.13+1.58*rng.random()
        knock(at,rng.uniform(-46,-36),rng.uniform(-.8,.8),rng.uniform(490,1340),.126,6)
    for i in range(23):
        u=np.arange(rng.integers(21500,48000))/rate
        phi=np.cumsum(2*np.pi*(rng.uniform(225,480)+185*np.sin(np.pi*u/u[-1])+12*np.sin(37*u))/rate)
        choir=sum(np.sin(h*phi+rng.random())/(h**.92) for h in range(1,8))
        x=choir*np.maximum(0,np.sin(np.pi*u/u[-1]))**1.5
        add(fx,x,slap+.11+rng.random()*.68,rng.uniform(-43,-36),rng.uniform(-.88,.88))
    for at in [a['return']+.64,t['twice']-.83]:knock(at,-39,-.08,1775,.13,.49)
    fx*=np.interp(np.arange(n)/rate,[t['call']-.16,t['call']-.035,t['specs']+.4],[1,.115,.05])[:,None]
    return fx
