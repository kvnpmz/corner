"""Nine floors down."""
import numpy as np
import business, play, lettering
from model import A, Mesh, ry, rx, rz, col
from motion import ease as e, pulse, mix
from ensemble import men as palette, studio, hands
import blocking as b
import pit, marv_pistol, extras


def towel(m,p,red=False):
    base='fc1827' if red else '1285fa'
    light='fff1c9' if red else '99eaff'
    f=p['frame']
    pull=1 if red else e(f,1481,1504)
    flap=(.035*np.sin(f*.56) if red and f>1620 else .005*np.sin(f*.13))
    with m.at(p['S'],p['C']):
        for s in (1,-1):
            if s>0 and not pull: continue
            x=.132*s
            show=1 if s<0 else pull
            off=-.012*(1-pull) if s<0 else 0
            profile=[(-.453,.07,.024,off+flap,.224),(-.418,.074,.026,off+flap,.221),(-.406,.074,.027,off+flap,.22),
                     (-.391,.073,.027,off+flap,.219),(-.379,.073,.027,off+flap,.218),
                     (-.318,.072,.028,off+.7*flap,.218),(-.158,.073,.028,off+.005,.195),
                     (-.044,.074,.032,off,.168),(.023,.073,.047,off,.124),(.053,.075,.068,off,.046),(.066,.053,.049,off,.003),(.07,0,0,off,.003)]
            def band(a,z,c):
                m.lathe([x,0,0],[(.05+(y-.05)*show,w*show,d,i,j) for y,w,d,i,j in profile[a:z]],c,'cloth',10,.54,62,power=.63)
            band(0,2,base)
            band(1,3,light)
            band(2,4,base)
            band(3,5,light)
            band(4,None,base)
            if s<0:
                # Small stitched flag follows the fall of the near end of the towel.
                with m.at([x+off+.005,-.152,.227],rx(-8)):
                    lettering.hang(m,'RUSSIApatch' if red else 'USApatch',.115,.074,spec=61)
            m.tube([[x+off,.046,.033],[x+off,.016,-.077],[x+off,-.18,-.105],[x+off,-.34,-.099]],.059*show,base,'cloth',8,.65,62)
        if pull:
            m.tube([[-.155,.05,.036],[-.12,.061,-.073],[0,.068,-.108],[.126,.061,-.069],[.159,.05,.038]],.058*pull,base,'cloth',11,.6,62)


def belt(m,p):
    with m.at(p['S'],p['C']):
        # As he straightens up, the strap swings clear of his right hip.
        swing=e(p['frame'],1148,1172)-e(p['frame'],1381,1401)
        with m.at([-.165,0,0],rz(-6+16*swing)):
            m.lathe([0,0,0],[(-.54,.076,.02,0,.216),(-.51,.083,.023,0,.214),(-.34,.086,.022,0,.209),
                (-.12,.092,.021,0,.182),(.002,.092,.032,0,.141),(.037,.092,.071,0,.064),(.054,.074,.057,0,.01),(.06,0,0,0,.01)],'462021','elm',12,.65,62,power=.37)
            m.tube([[0,.025,.102],[0,.023,-.05],[0,-.147,-.112],[0,-.36,-.12]],.068,'39212a','elm',8,.6,62)
            for s in (-1,1):
                m.tube([[s*.076,-.51,.235],[s*.079,-.31,.229],[s*.084,-.131,.202],[s*.086,.006,.161],[s*.08,.049,.105]],.005,'f6be48','metal',6,.5,60)
            with m.at([0,-.209,.215],rx(-9)):
                for size,y,c in [(.142,0,'774223'),(.135,.012,'f0a128'),(.117,.018,'ffda61'),(.107,.023,'9c5623'),(.099,.028,'f5ad2b'),(.072,.035,'2d2425'),(.062,.04,'e49c28')]:
                    with m.at([0,0,y],rx(90)):
                        m.lathe([0,0,0],[(-.012,size*.94),(0,size),(.009,size*.942),(.009,0)],c,'metal',16,.39,60)
                for a in np.arange(14)*np.pi/7:
                    m.ball([.088*np.sin(a),.088*np.cos(a),.04],.008,'fff1a3','metal',6,spec=60)
                lettering.hang(m,'globe',.093,.093,[0,0,.052],spec=60)
            for y,z in [(-.428,.235),(-.036,.179)]:
                m.ball([0,y,z],[.055,.056,.016],'f9bc47','metal',10,spec=60)
                m.ball([0,y,z+.013],[.021,.023,.009],'b12823','metal',8,spec=60)


def pail(m,f,red=False):
    c='c71b29' if red else '1968ba'
    m.lathe([0,0,0],[(0,0),(0,.125),(.026,.127),(.241,.16),(.256,.159),(.259,.15),(.03,.119),(.024,0)],'9ba2ab','metal',20,.62,60)
    for y,r,w,shade in [(.018,.131,.013,'263543'),(.112,.142,.043,c),(.231,.163,.016,'ffffdd'),(.246,.164,.015,'364052')]:
        m.lathe([0,0,0],[(y,r),(y+w,r+.003)],shade,'metal',20,.42,60)
    arc=np.arange(13)*np.pi/12
    m.tube([[-.168*np.cos(a),.202-.16*np.sin(a),.132*np.sin(a)] for a in arc],.004,'403f3e','metal',5,.5,60)
    # A rigid grip above the rim leaves room for the fingers to curl under it.
    for sign in [-1,1]:
        with m.at([0,0,0],ry(9+90*(sign+1))):
            m.tube([[.138,.201,-.064],[.188,.229,-.064],[.190,.285,-.064],
                    [.190,.298,-.052],[.190,.298,.052],[.190,.285,.064],
                    [.188,.229,.064],[.138,.201,.064]],.008,'a0a9ae','metal',8,.56,60)
            m.tube([[.19,.298,-.054],[.19,.298,.054]],.013,c,'grain',10)


def cream(m,f):
    m.lathe([0,0,0],[(0,0),(0,.035),(.008,.04),(.18,.04),(.19,.034),(.203,.018),(.205,0)],'fff0d2','grain',20,.7,61)
    for y,r,h,c in [(.08,.0405,.006,'118564'),(.168,.0405,.006,'118564'),(.20,.021,.027,'fae2c3'),(.227,.021,.003,'917b5b'),(.23,.022,.008,'ffedd3')]:
        m.lathe([0,0,0],[(y,r),(y+h,r),(y+h,0)],c,'grain',20,.54,61)
    with m.at([0,.127,.041],rz(90)):
        lettering.hang(m,'lotion',.082,.029,spec=61)


def maps():
    return dict(**pit.insignia(),level=lettering.sign("B9",272,244,"25394b","f8d48b",border="f8d48b").grain(14),
                round=lettering.sign("ROUND  1",450,106,"231d25","ffdc83",border="f1af53").grain(3),
                lotion=lettering.sign('LOTION',390,132,'fff5dc','073b38').grain(4),
                globe=lettering.sign('1',126,126,'f8b839','3a1921',serif=True).grain(8))


def details(k,m,p):
    if k=='G' or k=='R': towel(m,p,k=='R')
    if k=='M': belt(m,p)


def pose(k,f):
    p=business.pose(k,f)
    return b.move(k,f,p)


def extra(f):
    place=play.cut[f]['set']
    if place=='visitors' and f>=870:
        for a in [[-.744,0,.25],[.723,0,.328],[0,0,0],[-.34,0,.44]]:
            yield studio.shadow(a,(.29,.226),.65)
    if place=='ramp':
        for i,at,phase in extras.positions(f):
            for side in [-1,1]:
                pos=at+[side*.126,0,.074]+extras.step(phase,side)
                yield studio.shadow(pos,(.123,.21),.69)
            yield studio.shadow(at,(.274,.33),.33)
    if place=='door' and f>=1687:
        for side in [-1,1]:
            yield studio.shadow([side*.938,0,.486],(.269,.203),.63)


def holster(m):
    with m.at([-1.15,.699,4.35]):
        m.box([-.065,.176,.06],[.11,.091,.123],'382125','elm')
        m.lathe([0,0,0],[(0,.039,.056),(.04,.061,.09),(.163,.072,.131),(.215,.073,.146),(.22,.06,.128),(.033,.04,.066)],'603330','elm',14,.5,62,power=.52)
        m.lathe([0,0,0],[(.173,.073,.135),(.202,.074,.144)],'9c6040','elm',14,.49,62,power=.52)
        m.ball([.073,.19,-.044],.015,'e4ac51','metal',8,spec=60)


def moving(m,f):
    place=play.cut[f]['set']
    if place in ('door','lane'): pit.vault_motion(m,f)
    if place=='lane':holster(m)
    if place=='row':extras.line(m,f)
    if place=='ramp':extras.chase(m,f)
    if place=='door' and f>=1687:extras.cheer(m,f)
    if place=='visitors' and f>=870:
        extras.exam(m,f)
        with m.at([-.34,0,.44]): pail(m,f,True)

PROPS=dict(bucket=pail,cream=cream,gun=marv_pistol.prop(b.BANG,flash=1.68))
light=dict(studio.LIGHTS['inside'],cool=(.55,.59,.72),warm=(.73,.57,.36),sun=(-.54,.78,.65),
           haze=(.21,.31,.42,.78),far=(3.,13.))
def lights(f):
    return dict(lamp=(e(f,900,908)-e(f,927,942)),hit=float(f==b.BANG),stamp=e(f,526,548),
                pat=e(f,1024,1033)*(1-e(f,1056,1065))*(.27+.61*(pulse(f,1039,3.4)+pulse(f,1052,3.6))))


stage,prepare,draw=studio.scene({k:lambda k=k:pit.garage(k) for k in ('bay','visitors','door','lane','row','ramp')},
                                 light=light,car={'bay':dict(pos=(-.2,0,-1.98),glass=.94)},moving=moving,
                                 maps=maps,extra=extra,values=lights,paint='garage.glsl')
