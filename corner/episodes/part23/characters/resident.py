"""The resident. Short silver brush, full cheeks, pince bridge and waxed tips."""
import numpy as np
from model import A,ry,rx,rz,col
from ensemble.men import build,pose
from ensemble import gus,men
KEY='R'
men.SEED[KEY]=2303
DESIGN=dict(gus.DESIGN,maps=dict(gus.DESIGN['maps'],head='Rhead',hair='Rlocks',legs='Rweave',coat='Rfront'),
    hand='ce8654',hair=dict(gus.HAIR,rings=[(86,58,105,0),(86,74,100,1),(76,93,85,3),(50,111,67,5),(19,118,34,3),(0,120,0,0)],sweep=None,
    locks=[([(s*x,y,z) for x,y,z in [(78,19,30),(84,42,20),(83,55,-13),(76,46,-52)]],[6,9,8,2]) for s in [-1,1]]+
    [([(-53,64,53),(-31,87,79),(9,95,72),(49,88,56),(69,69,36)],[4,12,14,12,4])]))
def paint(key):
    result=gus.paint(key)
    men.LIBRARY['Rlocks']=men.LIBRARY['Rlocks'].mean(2)[:,:,None]*[1.57,1.58,1.52]
    return result

def cast(key,materials):
    man=men.cut(key,materials,DESIGN,gus.CROWN,-1.)
    face=man.d['base'].copy()
    x,y,z=face.copy().T
    cheek=np.exp(-((y+.063)/.036)**2-((abs(x)-.045)/.024)**2)
    face[:,0]+=np.sign(x)*cheek*.010
    face[:,2]+=.011*np.exp(-((y+.039)/.018)**2-((x)/.020)**2)*np.clip(z*15,0,1)
    man.d['base']=face
    return man

def dress(m,man,p):
    man.dress(m,p)
    with m.at(p['H'],p['R']['head']):
        gold='cd9354'
        for s in [-1,1]:
            # Optical centres remain fixed as the eyes glance behind them.
            with m.at([s*.036,-.003,.105],ry(s*12)):
                circle=[[.031*np.cos(a),.031*np.sin(a),0] for a in np.linspace(0,np.pi*2,19)]
                m.tube(circle,.00245,'39211a','metal',5,.37,-16,cap=False)
                m.tube(circle[2:6],.00255,gold,'metal',4,.4,-16,cap=False)
            m.tube([[s*.066,.001,.098],[s*.078,.002,.078],[s*.088,-.005,-.006]],.0021,'5e3920','metal',5,.45,-16)
            # Swept whiskers leave the centre of the lower lip free.
            m.tube([[s*x,y,z] for x,y,z in [(.001,-.057,.105),(.013,-.057,.111),(.03,-.061,.098),(.049,-.064,.086),(.062,-.054,.075),(.065,-.044,.072)]],
              [.006,.011,.014,.010,.004,.0007],'fff1d0','Rlocks',8,.53,-14)
            m.tube([[s*.008,-.054,.112],[s*.024,-.058,.111],[s*.048,-.062,.093],[s*.059,-.055,.084]],[.002,.004,.003,.0005],'fffcdf','grain',5,.35,-14)
        m.tube([[-.007,.001,.112],[0,.006,.113],[.007,.001,.112]],.0023,gold,'metal',5,.4,-16)
