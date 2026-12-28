"""Oak, blue glass, flecks of gilt. The same chapel seen in Part 32."""
import numpy as np
from model import Mesh, rx, ry, rz

def oak(m,p,d,c="713925",r=None):
    m.box(p,d,c,"elm",2.7,31,rot=r)

def brass(m,p,d,r=None):
    m.box(p,d,"d29b50","metal",3,32,rot=r)

def cross(m,x,y,z,s):
    brass(m,[x,y,z],[s*.105,s,s*.067])
    brass(m,[x,y+s*.165,z],[s*.546,s*.109,s*.079])

def glass(m,x,y,z,s=1):
    with m.at([x,y,z]):
        oak(m,[0,0,0],[.94*s,2.18*s,.071],"332125")
        for j in range(-2,3):
            for k in range(-5,6):
                hue=["467c99","235787","913230","fab867","cc8349","5998af"][(k+2*j+abs(j))%6]
                if j==0 or (abs(j)==1 and k==2): hue="ffc475" if k%2 else "ffdf8e"
                m.box([j*.172*s,k*.19*s,.04],[.157*s,.175*s,.018],hue,"grain",2.1,34 if j else 60)
        for side in (-1,1):
            oak(m,[side*.474*s,0,.042],[.055*s,2.21*s,.089],"533028")
            brass(m,[side*.47*s,0,.091],[.012*s,2.2*s,.014])

def nave(m):
    m.box([0,2.2,-3.15],[10,5,.23],"bda380","plaster",1.35,33)
    for i in range(-4,5):
        x=.98*i+.43
        oak(m,[x,.73,-3.0],[.978,1.48,.092],"552e27")
        oak(m,[x,.81,-2.945],[.813,1.21,.056],"794534")
        brass(m,[x,1.43,-2.92],[.87,.017,.033])
        if i%2:
            glass(m,x,2.56,-2.87)
        else:
            for rad,col in [(.185,"8f6d50"),(.145,"dcc09a")]:
                m.tube([[x,0,-2.87],[x,4.5,-2.87]],rad,col,"plaster",10,.33,31)
            for y in [1.37,1.5,3.34,3.48]:
                m.tube([[x,y,-2.87],[x,y+.068,-2.87]],.202,"b99559","elm",12,.5,32)
    oak(m,[0,1.49,-2.8],[10,.064,.11])
    m.box([0,-.05,0],[12,.1,10],"764432","elm",2.8,31)

def pew():
    m=Mesh()
    nave(m)
    for i in range(-1,3):
        z=-i*1.06
        oak(m,[-1.06,.4,z],[3.06,.072,.45])
        oak(m,[-1.06,.66,z-.226],[3.06,.532,.052],"773d2c")
        oak(m,[-1.06,.921,z-.228],[3.08,.068,.097],"542623")
        brass(m,[-1.06,.906,z-.176],[3.05,.009,.008])
        oak(m,[.437,.387,z],[.062,.774,.484],"673323")
        brass(m,[.437,.761,z],[.069,.014,.481])
        oak(m,[.437,.854,z-.215],[.077,.24,.101],"8f4a29")
        if i==-1:
            for x in (-.65,-.08):
                oak(m,[x,.64,z-.184],[.49,.41,.038],"502323")
                oak(m,[x,.64,z-.161],[.45,.37,.014],"7a422c")
            cross(m,.32,.691,z-.158,.235)
    return m

def booth(side):
    """The panel and the lights mirror across the confessional screen."""
    m=Mesh()
    nave(m)
    # Open narrow view down the aisle behind the stole. Velvet on the other side.
    oak(m,[side*(.233 if side<0 else .307),1,-.374],[.973,2.1,.13],"432024")
    for i in range(-1 if side<0 else 0,3):
        x=side*i*.191
        oak(m,[x,1.11,-.294],[.176,1.58,.044],"603024")
        oak(m,[x,1.11,-.263],[.151,1.51,.026],"482326")
        oak(m,[x,1.11,-.25],[.127,1.49,.013],"56271e")
        brass(m,[x+.081,1.125,-.24],[.005,1.53,.006])
    oak(m,[0,.393,-.005],[.68,.083,.53],"38202a")
    for y in (.77,1.57):
        oak(m,[side*.097,y,-.216],[.737,.048,.069],"351c1c")
        brass(m,[side*.095,y+.002,-.178],[.732,.006,.012])
    for y,width in [(.81,.053),(1.56,.058)]:
        brass(m,[side*-.266,y,-.217],[width,.036,.085])
    oak(m,[(-side*.268 if side<0 else -.172),1.11,-.235],[.041,1.59,.07],"341e21")
    if side<0:
        for j in range(9):
            m.tube([[.278+.044*j,.24,-.285],[.28+.046*j,1.88,-.276]],.041,
                   "822638" if j%2 else "551829","cloth",9,.51,31,tile=(.6,3))
    else:
        for i in range(3):
            z=-.88-i*.73
            oak(m,[-.96,.91,z],[1.2,.11,.11],"613122")
            oak(m,[-.96,.64,z],[1.2,.45,.061],"773f2c")
        with m.at([-.64,1.09,-2.01]):
            glass(m,0,.31,0,.85)
    if side<0:
        cross(m,.17,1.41,-.213,.213)
    else:
        oak(m,[-.13,1.12,-.26],[.084,1.55,.086],"492220")
        brass(m,[-.163,1.134,-.214],[.009,1.47,.012])
    # Through lattice, backed with burgundy scrim. Brass bosses join the laths.
    with m.at([side*.48,1.226,.561],ry(side*43)):
        oak(m,[.041*side,0,0],[.037,1.22,.84],"251825")
        oak(m,[0,-.813,0],[.066,.931,.874],"442321")
        oak(m,[-.035*side,-.823,-.394],[.01,.909,.027],"643120")
        oak(m,[0,.665,0],[.064,.66,.874],"442321")
        oak(m,[0,-.327,0],[.08,.098,.904],"562724")
        oak(m,[0,.319,0],[.08,.09,.91],"562724")
        for s in (-1,1):
            brass(m,[-side*.044,.303*s,0],[.016,.012,.899])
            oak(m,[0,0,.411*s],[.029,.696,.016],"613328")
            brass(m,[-side*.016,0,.401*s],[.009,.663,.008])
            for i in range(-10,11):
                # Clip the diagonals to the opening.
                a,b=max(-.276,i*.074-.405),min(.276,i*.074+.405)
                if b<=a:continue
                x=-side*(.005+s*.003)
                m.tube([[x,a,s*(a-i*.074)],[x,b,s*(b-i*.074)]],
                       .0083,"b47940" if s>0 else "8a532d","elm",6,.6,32)
        for y in range(-2,3):
            for z in range(-5,6):
                m.ball([-.014*side,.074*y,.074*z],.0103,"d9a251","metal",6,.4,32)
    return m
