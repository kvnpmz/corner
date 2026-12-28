"""Three visitors. Brush cut and whiskers, a severe flat top and a bearded giant."""
import numpy as np
from ensemble import men, formal, marv, gus
from ensemble.men import pose, build
from model import ry, rx

men.SEED.update(A=5501,R=5502,D=5503)
COATS={'A':('213751','293f55'),'R':('252033','33243c'),'D':('7e2236','962e43')}


def paint(key):
    if key=='D':
        result=marv.paint(key)
    else:
        result=gus.paint(key)
        tint={'A':[1.47,1.57,1.61],'R':[.46,.28,.19]}[key]
        men.LIBRARY[key+'locks']=men.LIBRARY[key+'locks'].mean(2)[:,:,None]*tint
    plain,pin=COATS[key]
    men.wear(key,dict(formal.DUTY,cloth=plain,stripe=pin,
                      collar='151629',shirt='ffeacc' if key=='D' else 'f6f3e9'))
    return result


def cast(key,materials):
    shape=marv if key=='D' else gus
    maps=dict(shape.DESIGN['maps'],legs=key+'weave',coat=key+'front')
    suit=dict(shape.DESIGN,maps=maps,hand='c28159')
    if key!='D':
        maps.update(head=key+'head',hair=key+'locks')
        height=[60,78,94,106,108,109] if key=='R' else [60,76,96,112,119,120]
        suit.update(hair=dict(gus.HAIR,sweep=None,
              rings=[(w,h,d,x) for (w,_,d,x),h in zip(gus.RINGS,height)],
              locks=[([(s*82,19,25),(s*83,44,14),(s*70,46,-48)],[5,8,2]) for s in (-1,1)]))
    man=men.cut(key,materials,suit,dict(shape.CROWN,centre=(0,80,0)),1.)
    man.design.update(crown=None)
    face=man.d['base'].copy()
    x,y,z=face.copy().T
    face[:,0]*=1+{'R':-.088,'A':.13,'D':.16}[key]*np.clip(-y*19,0,1)
    face[:,2]+={'A':.012,'D':-.004,'R':.007}[key]*np.exp(-((y+.04)/.021)**2-(x/.017)**2)*np.clip(z*17,0,1)
    man.d['base']=face
    return man


def dress(m,man,p):
    man.dress(m,p)
    key=man.key
    if key=='A':
        with m.at(p['H'],p['R']['head']):
            for s in (-1,1):
                m.tube([[s*x,y,z] for x,y,z in [(0,-.057,.109),(.015,-.056,.111),(.032,-.062,.106),(.055,-.066,.09),(.073,-.056,.075),(.076,-.044,.07)]],
                       [.008,.013,.015,.012,.006,.001],'fff9ee','Alocks',8,.55,-14)
                m.tube([[s*.006,-.052,.118],[s*.027,-.056,.118],[s*.054,-.06,.102],[s*.069,-.054,.086]],[.002,.004,.003,.0004],'fffde4','grain',5,.6,-14)
                m.tube([[s*.081,.016,.031],[s*.084,-.023,.02],[s*.08,-.04,.03]],[.012,.009,.002],'ebebdf','Alocks',7,.5,-14)
        with m.at(p['S'],p['C']):
            m.ball([.114,-.059,.157],[.017,.021,.006],'f7c363','metal',9,spec=60)
    if key=='D':
        with m.at(p['H'],p['R']['head']):
            m.lathe([0,-.051,.014],[(-.104,0),(-.094,.045,.058,0,.014),(-.078,.068,.077),(-.043,.084,.09),(-.017,.088,.072),(-.006,.064,.044)],'6c4331','locks',12,.55,-14)
            for s in (-1,1):
                m.tube([[s*.003,-.055,.111],[s*.024,-.061,.11],[s*.045,-.075,.10],[s*.062,-.092,.078]],[.007,.012,.01,.008],'5d3928','locks',6,.6,-14)
        with m.at(p['S'],p['C']):
            for s in (-1,1):
                m.lathe([s*.174,-.126,.044],[(0,.06),(.07,.12,.138),(.14,.122,.136),(.175,.078,.098),(.186,0)],'851a35','cloth',12,.6,60)
                m.tube([[s*.18,.038,-.002],[s*.202,.037,.105],[s*.178,.017,.166]],.012,'dda452','metal',6,.6,60)
            m.lathe([0,-.49,.04],[(0,.215,.161),(.07,.241,.183),(.235,.251,.175),(.39,.218,.145),(.47,.17,.095)],'772038','cloth',16,.65,60)
            for s in (-1,1):
                m.tube([[s*.085,.045,.012],[s*.10,.018,.124],[s*.091,-.084,.192],[s*.04,-.247,.216],[s*.002,-.31,.229]],[.036,.044,.046,.04,.031],'f6d896','cloth',9,.5,60)
            m.lathe([0,-.351,.04],[(0,.248,.19),(.057,.249,.192)],'ebbd6f','cloth',16,.4,60)
        for side in ['L','R']:
            with m.at(p['P']['foot.'+side],p['R']['foot.'+side]):
                m.lathe([0,0,.054],[(-.088,.075,.146),(-.059,.078,.151),(-.002,.076,.139),(.016,.047,.088)],'9c2842','cloth',12,.47,60)
                m.ball([0,.006,.144],[.052,.028,.045],'fff0c0','cloth',9,.5,60)
