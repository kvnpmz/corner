"""Red roses, cut crystal, foil, cork, and the agency's belt radio."""
from math import sin, cos, pi
import numpy as np
from model import rx, ry, rz
from directions import when
import marv_pistol
import blocking as b


def lathe(m, profile, c, spec=32, tex="grain", n=16, cap=True):
    m.tube([[0,y,0] for y,r in profile],[r for y,r in profile],c,tex,n,.68,spec,cap=cap)


def flute(m,f):
    lathe(m,[(0,.038),(.003,.04),(.006,.033),(.011,.011),(.018,.005),(.104,.004),(.11,.012),
             (.122,.025),(.139,.033),(.162,.035),(.227,.03),(.235,.03)],'fdeda1',33,n=20,cap=False)
    for y,r,w in ((.001,.04,.0025),(.233,.0315,.003),(.216,.0314,.0015),(.108,.009,.008)):
        lathe(m,[(y,r),(y+w,r)],'ffc776',34,cap=False)


def wine(m,f):
    lathe(m,[(.0,.037),(.009,.05),(.169,.05),(.2,.043),(.227,.027),(.273,.018),(.329,.019)],'123d2b',35,n=18)
    lathe(m,[(.221,.034),(.259,.022),(.318,.02),(.333,.023),(.338,.022)],'ffa339',34,'metal')
    for h,r in ((.006,.048),(.033,.051),(.139,.051),(.222,.035),(.316,.021)):
        lathe(m,[(h,r),(h+.005,r)],'fbd185',34,'metal')
    lathe(m,[(.038,.0506),(.139,.0506)],'f2d89d',32,'plaster')
    lathe(m,[(.065,.051),(.105,.051)],'72233b')
    for j in [0,90,180,270]:
        with m.at([0,0,0],ry(j)):
            m.box([0,.089,.051],[.032,.032,.002],'ffbf48','grain',4,34,rot=rz(45))
            m.box([0,.089,.053],[.02,.02,.002],'481b30','grain',4,32,rot=rz(45))
    lathe(m,[(.334,.014),(.339,.014)],'1d1216',32)
    if b.pop(f)<=0:
        with m.at([0,b.LIP,0]):
            cork(m)


def cork(m):
    lathe(m,[(-.021,.016),(-.005,.017),(-.004,.028),(.024,.028),(.029,.023)],'c5884d',38,'elm',12)
    lathe(m,[(.003,.029),(.009,.029)],'4b1d25',38,'grain',12)


def gun(m,f):
    if when("shot.bank.start") <= f < when("shot.duck.start"):
        marv_pistol.draw(m,asset=marv_pistol.PROP)
        if 0<=b.pop(f)<5:
            with m.at(marv_pistol.MUZZLE,np.eye(3)*1.5):
                marv_pistol.draw(m,b.pop(f),marv_pistol.FLASH)


def radio(m,f):
    pressed = b.tx(f)
    m.box([0,0,0],[.074,.152,.04],'202337','rib',9,32)
    m.box([0,.021,.021],[.065,.093,.01],'343746','metal',4,32)
    for n in range(6):
        m.box([0,.006+.008*n,.027],[.048,.004,.004],'0c1020','rib',3,32)
    for x,h,r in ((-.024,.221,.006),(.017,.1,.013)):
        m.tube([[x,.076,0],[x,.099,0],[x,h,0]],[.013,.012,r],'171a24','rib',8,spec=32)
    m.box([.016,.06,.028],[.016,.009,.003],'ff3620' if pressed>.52 else '591720','metal',spec=37 if pressed>.52 else 32)
    m.box([-.008,.031,.034-.006*pressed],[.032,.026,.014],'ee7b32','grain',3,32)
    m.box([0,-.039,.022],[.05,.016,.003],'c89958','metal',4,32)


def rose(m, f=None):
    m.tube([[0,.006,-.264],[0,.026,-.126],[0,.05,0]],.0035,'345937','elm',5,spec=32)
    for j,s in enumerate((-1,1)):
        m.quad([[0,.029,-.159+j*.04],[s*.021,.047,-.137+j*.04],[s*.045,.057,-.109+j*.04],
                [s*.014,.031,-.119+j*.04]],'487733','elm',spec=32)
    with m.at([0,.045,0],rx(33)):
        lathe(m,[(-.028,.01),(-.011,.034),(.017,.036),(.03,.023)],'99132d',32,n=9)
        for j in range(9):
            r=.014+.0027*j
            with m.at([0,.012,0],ry(j*138)):
                with m.at([0,.016-j*.002,r],rx(10+j*3)):
                    m.ball([0,0,0],[r*.81,.018,.007],['fe4350','d91b38','ed2243'][j%3],'grain',7,.39,32)
        m.ball([0,.031,0],[.014,.008,.014],'7c1424','grain',7,spec=32)
