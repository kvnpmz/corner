"""The two officers and the visitor. The same rig, with three new wardrobes."""
import numpy as np
from ensemble import men, marv, women, suit, formal
from ensemble.men import build, pose
from model import A, mix, rx, ry, rz

DESIGN=women.DESIGN
men.SEED.update(A=3301,B=3302,W=3303)

def paint(key):
    if key=="W":
        data=women.paint(key)
        # Two clear green irises inside the same painted outline, with the old catch lights.
        eye=men.PLAIN['eyeW']
        y,x=(np.mgrid[:384,:384]-192)/192
        r=np.hypot(x,y)
        sel=(r<.369)&(r>.157)&((x+.115)**2+(y+.14)**2>.062**2)
        q=(.67+.4*np.clip(y/.29,-1,1)+.27*np.cos(81*np.arctan2(y,x))+.15*np.sin(60*r))
        rgb=q[:,:,None]*[64,212,125]+[2,46,4]
        eye[sel]=np.clip(rgb[sel],0,255)
        return data
    men.shared()
    men.wear(key,dict(formal.DUTY,cloth='283749',stripe='344558',collar='202736',shirt='25303c'))
    return dict(eye=men.series_eye('D'),bind=dict(portrait='paint',cloth=key+'weave',skin='flesh',key=key+'key'))

def cast(key,materials):
    if key=='W':
        person=women.cast(key,materials)
        person.design.update(fit=women.shape,hand='302330')
        color='762834'
    else:
        maps=dict(marv.DESIGN['maps'],coat=key+'front',legs=key+'weave')
        person=men.cut(key,materials,dict(marv.DESIGN,maps=maps),marv.CROWN,1)
        person.design.update(hand='262739')
        color='192539'
    person.hair=lambda m,t:None
    person.design.update(crown=None,tie=None,ring=False,cuffs=suit.cuffs(color),
                         band=dict(person.design['band'],colour=color))
    return person

def shell(m,rows,col,tag,tex='cloth',count=32):
    a=np.linspace(0,np.pi*2,count,endpoint=False)
    m.rings(A([np.stack((w*np.sin(a),0*a+h,d*np.cos(a)+z),1) for w,h,d,z in rows])*.001,
            col,tex,.63,tag,(2.3,1.1))

def helmet(m,k):
    shell(m,[(118,4,133,-5),(119,40,137,-6),(105,98,120,-9),(75,133,89,-14),
             (33,147,48,-14),(2,149,2,-14)],'374753',61,'metal',20)
    shell(m,[(121,1,141,-2),(123,9,145,-1),(122,16,143,-2)],'161d2b',61,'rib',20)
    shell(m,[(118,39,138,-6),(116,47,137,-6)],'d2a456',61,'cloth',20)
    # A chin strap, the rubber cheek pieces and the intercom.
    for s in [-1,1]:
        m.tube([[.105*s,.035,0],[.09*s,-.068,.02],[.047*s,-.114,.054],[0,-.121,.074]],
               .011,'151e28','rib',7,.5,61)
        m.ball([.106*s,-.017,0],[.027,.053,.042],'17212a','metal',10,.5,61)
        m.box([.127*s,-.02,.002],[.016,.039,.04],'6b7264','metal',3,61)
    m.box([0,.055,.132],[.053,.061,.02],'101927','metal',4,61)
    m.box([0,.056,.145],[.038,.031,.01],'58605e','metal',4,61)
    m.tube([[-.126,-.014,.016],[-.116,-.058,.086],[-.063,-.075,.121]],.003,'201e24','metal',6,spec=61)
    m.ball([-.061,-.074,.121],[.016,.009,.01],'242431','cloth',8,spec=61)
    if k=='B':
        for s in [-1,1]:
            m.ball([.031*s,-.013,.097],[.057,.028,.022],'131e29','metal',10,.58,61)
            m.ball([.031*s,-.012,.1],[.05,.021,.024],'8c6957','metal',9,.32,62)

def wool(m):
    # The long balaclava has a ribbed turned edge all the way around the eye opening.
    # Two lips sharing a row of stitches at the sides. A real hole is
    # important here, because the full render draws depth before colour.
    t=np.arange(48)*np.pi/24
    def row(w,h,d,z):
        return np.stack((w*np.sin(t),0*t+h,d*np.cos(t)+z),1)*.001
    a=row(108,1,118,-1)
    opening=np.maximum(0,1-(a[:,0]/.074)**2)**.32*(a[:,2]>0)
    trim=a.copy()
    trim[:,1]-=.024*opening
    top=a.copy()
    top[:,1]+=.024*opening
    bottom=[row(*r) for r in [(91,-189,85,-38),(99,-151,96,-20),(93,-119,116,-6),
                                (99,-82,123,-2),(105,-43,126,1)]]+[trim]
    crown=[top]+[row(*r) for r in [(102,68,115,-5),(88,102,99,-7),
                                    (57,127,68,-9),(22,137,35,-10),(1,139,1,-10)]]
    for cloth in [bottom,crown]:
        m.rings(A(cloth),'1f2132','rib',.62,63,(2.3,.8))
    for turn in [top,trim]:
        seam=[turn[i] for i in range(-6,7)]
        m.tube(seam,.0037,'594552','rib',6,.5,61)
    # A raised seam at the crown.
    for s in [-1,1]:
        m.tube([[s*.045,.03,.107],[s*.043,.072,.098],[s*.037,.111,.077],
                [s*.022,.136,.028],[s*.016,.139,-.02],[s*.037,.108,-.08]],.0027,'373348','rib',6,.6,61)
    shell(m,[(94,-158,107,-20),(97,-149,107,-19),(96,-144,105,-18)],'302b3b',61,'rib')

def dress(m,man,p):
    man.dress(m,p)
    k=man.key
    with m.at(p['H'],p['R']['head']):
        if k=='W':wool(m)
        else:helmet(m,k)
    with m.at(p['S'],p['C']):
        if k=='W':
            for s in [-1,1]:
                with m.at([.081*s,-.04,.142],rz(s*-29)):
                    m.box([0,0,0],[.055,.162,.025],'9a3743','cloth',4,61)
                    m.ball([0,.047,.015],.007,'c08a52','metal',8,spec=62)
            m.tube([[0,-.105,.18],[0,-.164,.181],[0,-.32,.157]],.003,'e4b570','metal',6,spec=61)
            m.box([0,-.137,.184],[.012,.025,.008],'ffe7ab','metal',4,62)
        else:
            for s in [-1,1]:
                m.box([.139*s,-.06,.117],[.072,.225,.066],'1d2a36','rib',3,61,rot=rx(-15))
                m.box([.136*s,-.068,.153],[.047,.029,.016],'a68b66','metal',2,61)
            m.box([0,-.212,.145],[.37,.264,.082],'202c36','cloth',3.8,61)
            m.box([0,-.122,.19],[.203,.054,.009],'131b24','rib',3,61)
            for x in [-.117,-.038,.038,.117]:
                m.box([x,-.25,.192],[.068,.144,.055],'3b4443','cloth',5,61)
                m.box([x,-.202,.212],[.07,.04,.03],'58583e','rib',2,61)
                m.ball([x,-.218,.228],.006,'b89a68','metal',6,spec=61)
            for i in range(1 if k=='A' else 2):
                m.box([-.05+i*.03,-.121,.198],[.012,.034,.005],'dbb669','metal',4,61,rot=rz(-16))
