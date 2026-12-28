"""Entrance looking into the warm light, security corridor and forecourt."""
import numpy as np
from model import A, Mesh, ry, rx, rz, mix
from motion import ease, pulse
import lettering,play
from operations import PANEL, CHROME

def gate():
    m=Mesh()
    m.box([0,-.04,-2],[11,.08,13],"73506a","elm")
    m.box([0,3.156,-2.431],[4,.18,6],"efa66f","plaster")
    for s in (-1,1):
        m.box([2.235*s,1.95,.265],[3.21,4,.224],"6d516b","plaster")
        m.box([s*.621,1.19,.393],[.098,2.38,.165],PANEL,"metal")
        m.box([s*.584,1.19,.479],[.042,2.38,.012],"d69386","metal")
        m.box([s*1.359,1.769,-3],[.2,3.65,6.3],"a87960","plaster")
        for z in (-.865,-1.9,-3.1,-4.3):
            m.box([s*1.221,1.64,z],[.124,3.34,.106],"442e40","metal")
            m.box([s*1.142,1.68,z],[.049,1.43,.101],"ffc682",spec=-1)
    m.box([0,2.883,.32],[1.61,1.208,.21],PANEL,"metal")
    lettering.hang(m,"war",1.077,.193,[0,2.424,.439],spec=-1)
    m.box([0,1.443,-4.3],[3,4,.21],"ca8667","plaster")
    for x in (-.64,0,.64):
        m.box([x,1.647,-4.111],[.594,2.74,.026],"f5a564",spec=-1)
        for y in (.433,1.103,1.783,2.447,3.12):
            m.box([x,y,-4.079],[.652,.028,.059],PANEL,"metal")
    m.box([-.814,1.344,.445],[.236,.337,.097],"251e30","metal")
    m.box([-.814,1.344,.492],[.224,.318,.025],"685467","metal")
    m.box([-.814,1.324,.51],[.186,.165,.024],"201d34","metal")
    lettering.hang(m,"badge",.171,.049,[-.814,1.46,.513],spec=-1)
    for j in range(5):m.box([-.893+.04*j,1.216,.509],[.021,.019,.013],"a2868a","metal")
    return m

def latch(m,i,f):
    u=ease(f,928+i*4,933+i*4)
    x=-.813 if not i else -.87
    z=.47-1.31*i
    m.box([x,1.053,z],[.364,.193,.118],PANEL,"metal")
    for y in (.976,1.125):
        m.box([x,y,z+.077],[.351,.047,.054],CHROME,"metal")
    m.box([x+.202-.225*u,1.051,z+.062],[.369,.079,.055],"f4cba1","metal")
    m.box([x+.43,1.05,z+.094],[.141,.202,.043],"55425b","metal")
    for j in [-1,1]:
        m.ball([x+.43,1.052+j*.067,z+.118],.015,"b09f9a","metal",6)
    m.box([x-.141,1.05,z+.105],[.034,.074,.006],"ff3161" if not u else "57ffae",spec=-1)

def gate_move(m,f):
    with m.at([.582,0,.297],ry(104*ease(f,1190,1218))):
        m.box([-.575,1.146,0],[1.15,2.292,.088],"50435f","metal")
        for y in [.51,1.626]:
            m.box([-.574,y,.048],[.99,.807,.018],"6d5368","metal")
            m.box([-.574,y,.059],[.914,.737,.015],"5b445c","metal")
        lettering.hang(m,"war",.734,.136,[-.575,1.636,.071],spec=-1)
        for y in (1.263,1.98):
            m.box([-.575,y,.071],[.847,.012,.007],"e6a168",spec=-1)
        m.box([-.94,1.052,.105],[.075,.144,.088],"ada2a4","metal")
        m.box([-.849,1.071,.153],[.235,.034,.041],"c7b385","metal")
    green=f>=925
    m.box([-.814,1.325,.524],[.156,.135,.005],"42ec87" if green else "f53049",spec=-1)
    m.box([-.814,1.302,.532],[.068,.047,.005],"251b30",spec=-1)
    p=[[-.849+.035-.029*np.cos(t)+(.051 if green else 0),1.327+.041*np.sin(t),.533] for t in np.linspace(0,np.pi,11)]
    m.tube(p,.007,"241b34",sides=6,spec=-1)
    if f<1190:latch(m,0,f)

def hall():
    m=Mesh()
    m.box([0,-.064,-4],[4,.128,13],"6c5666","elm")
    m.box([0,2.9,-4],[4,.121,14],"493450","plaster")
    m.box([0,1.5,-9.33],[4,3,.12],"362942","plaster")
    lettering.hang(m,"exit",1.27,.467,[0,2.3,-9.19],spec=-1)
    for j in range(1,8):
        z=.36-j*1.31
        for s in (-1,1):
            m.box([s*1.43,1.47,z],[1.12,3,.227],"503c55","metal")
            m.box([s*.852,1.45,z],[.121,2.9,.13],"907185","metal")
            m.box([s*.769,1.451,z],[.032,2.814,.068],"ffc48a",spec=-1)
        m.box([0,2.649,z],[1.71,.391,.251],"392943","metal")
        m.box([0,2.468,z+.1],[1.266,.079,.122],"ffd185",spec=-1)
    return m

def street():
    m=Mesh()
    m.box([0,-.061,0],[28,.122,31],"786378","plaster",4)
    rng=np.random.default_rng(75)
    for side in (-1,1):
        m.box([side*3.89,.059,-.44],[2.524,.118,28],"ae826b","plaster")
        for z in range(-10,8):
            m.box([side*2.601,.061,z],[.224,.147,.983],"cda895","plaster")
            m.box([side*2.017,.003,z],[.079,.005,.76],"efd9b8")
        for i in range(4):
            with m.at([side*5.171,0,-8+i*5.232],ry(-90*side)):
                m.box([0,4.12,-.3],[5.23,8.7,.57],["c78965","9c604b","90647a","ca9172"][i],"plaster")
                for y in (.33,2.97,5.78,8.55):
                    m.box([0,y,.05],[5.23,.142,.223],"ebb479","plaster")
                    m.box([0,y-.097,.029],[5.23,.052,.112],"753745","plaster")
                for j in (-1,0,1):
                    x=1.691*j
                    for h in range(3):
                        y=1.654+h*2.809
                        m.box([x,y,.082],[1.147,1.882,.181],"ffc997","plaster")
                        lit=rng.random()<.53
                        m.box([x,y,.173],[.994,1.683,.045],"f6ab69" if lit else "463850","grain",spec=-1 if lit else 0)
                        m.box([x,y,.224],[.05,1.72,.044],"542e3f","elm")
                        for v in [-.84,.228,.83]:
                            m.box([x,y+v,.211],[1.039,.053,.036],"673345","elm")
                        for s in [-1,1]:
                            m.box([x+s*.661,y,.153],[.248,1.69,.132],"46475d","rib")
                        m.box([x,y-.914,.234],[1.234,.115,.49],"eab081","plaster")
                        if h:
                            m.box([x,y-.262,.475],[1.28,.036,.041],"281928","metal")
                            for a in range(-4,5):
                                m.box([x+.146*a,y-.566,.464],[.021,.604,.021],"251c2a","metal")
    m.box([0,2.31,-10],[13,5,.6],"80556a","plaster")
    for i in range(-4,5):
        m.box([i*1.34,1.967,-9.677],[1.02,2.636,.051],"41334b","elm")
        m.box([i*1.34,2.605,-9.64],[.926,.996,.052],"ffba74",spec=-1)
        m.box([i*1.34,2.588,-9.591],[.061,1.075,.041],"583443","elm")
    for i in range(-4,5):
        x=i*1.34
        for y in (.658,2.052,3.183,4.391):
            m.box([x,y,-9.548],[1.34,.087,.282],"c68162","plaster")
        for s in (-1,1):
            m.box([x+s*.563,2.592,-9.542],[.087,1.054,.191],"e7be90","plaster")
            m.box([x+s*.646,1.32,-9.496],[.123,1.853,.15],"7c4852","rib")
        m.box([x,2.543,-9.526],[1.08,.031,.056],"693f46","elm")
        m.box([x,1.36,-9.619],[.378,1.258,.061],"584b58","elm")
        if i%2==0:
            m.box([x,2.211,-9.352],[.811,.133,.332],"9e4447","plaster")
            for j in range(7):
                m.ball([x+(j-3)*.114,2.306+.03*np.sin(j*4),-9.357],.111,"36524f",sides=6)
    for x,z in [(-2.8,-3.4),(2.89,-5.64),(-2.82,1.776)]:
        m.tube([[x,0,z],[x,.355,z],[x,.526,z],[x,2.985,z]],[.135,.133,.066,.045],"211e30","metal",8)
        m.box([x,3.186,z],[.271,.419,.263],"ffd99d",spec=-1)
        m.ball([x,3.432,z],[.279,.085,.251],"281e36","metal",8)
    return m
