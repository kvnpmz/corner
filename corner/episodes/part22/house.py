"""Three views of a rented flat. All dimensions in metres."""
import numpy as np
from model import A, X,Y,Z, rx,ry,rz,col,norm,Mesh
from blocking import GRILLE, BOWL, tin, metal
from ensemble import hands

def room(name):
    m=Mesh()
    def box(pos,size,color,tex='grain',tag=-10,**kw):
        m.box(pos,size,color,tex,spec=tag,scale=2.6,**kw)
    def rail(pos,size,color):
        box(pos,size,color,'elm')
    def knob(p,r=.023):
        m.ball(p,r,'cc9142','metal',10,spec=-15)
    def lamp(x,y,z):
        m.tube([[x,y-.12,z-.1],[x,y-.11,z],[x,y,z]],.013,'97602d','metal',spec=-15)
        m.lathe([x,y,z],[(-.061,.094),(.105,.059),(.11,.002)],'ffbf65','rib',14,spec=-16)
        for a,r in [(-.061,.095),(.1,.061)]:
            m.lathe([x,y,z],[(a,r),(a+.007,r)],'995025',spec=-15)
    if name=='bed':
        box([0,-.035,0],[8,.07,8],'bb8960','rib',-21)
        box([0,.505,1.16],[2,.302,1.71],'452738','elm')
        rail([0,.345,.581],[1.97,.052,.53],'573027')
        for x in [-.45,.45]:
            rail([x,.165,.48],[.064,.33,.064],'5b392b')
        box([0,1,-1.55],[7,3,.1],'b06649','plaster')
        for y in [.024,.127,.167]:rail([0,y,-1.46],[6,.053,.11],'874230')
    if name=='quilt':
        box([0,-.115,0],[1.88,.188,2.24],'266367','cloth')
        # Quilt puffed in a diagonal stitch. Hem has two satin bands.
        x,z=np.meshgrid(np.linspace(-.942,.942,69),np.linspace(-1.12,1.12,81))
        seam=np.abs(np.sin(15*(x+z))*np.sin(15*(x-z)))
        h=-.009+.014*seam**.55+.008*np.sin(28*x+np.sin(5*z))
        grid=np.stack((x,h,z),-1)
        i=np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
        m.mesh(grid.reshape(-1,3),i[:,None]+[0,69,70,1],grid[:,:,[0,2]].reshape(-1,2)*2.6,
               (seam.ravel()[:,None]*.26+.8)*col('418891'),'cloth',.56,-22)
        for x in (-.555,.555):
            for r in (0,.026):box([x+r,.016,0],[.009,.004,2.24],'deaa68')
        m.ball([0,.004,-.812],[.496,.127,.283],"ffebc3","cloth",18,spec=-10)
        for j in (-1,1):m.ball([.618*j,-.03,-.806],[.248,.141,.293],"daae76","cloth",14,spec=-10)
        rail([0,.171,-1.136],[2,.644,.076],"733c24")
        rail([0,-.18,1.153],[2,.57,.07],"733c24")
        box([0,-.39,0],[6,.05,5],'743821','elm')
    if name=='hall':
        # Pocket of light at the far end of the corridor.
        box([-.5,2.919,0],[4,.06,10],"d9a976","plaster")
        box([-.5,1.39,-4.48],[2.5,3,.11],'c0925f','plaster',-19)
        rail([-.67,1.06,-4.32],[.88,2.12,.07],"793722")
        for y in [.49,1.48]:
            rail([-.67,y,-4.27],[.73,.78,.046],"a15a37")
            rail([-.67,y,-4.242],[.68,.73,.046],"71321f")
        knob([-.32,.99,-4.186],.04)
        box([-.5,-.018,0],[3,.036,11],"985738","elm")
        box([-.57,.004,-.61],[.945,.009,7.5],"9a4230","cloth")
        for dx in [-.409,.409]:box([-.57+dx,.01,-.61],[.032,.002,7.5],"d59854","cloth")
        for wall,sign in [(.39,-1),(-1.41,1)]:
            box([wall-sign*.05,1.47,0],[.10,3,9],"c48a59",'plaster',-19)
            box([wall, .57,0],[.06,1.14,9],"535751","elm")
            for z in np.arange(-4,4,.55):
                rail([wall+sign*.023,.54,z+.19],[.04,1.06,.036],"333b39")
            for h,d,color in [(.04,.102,"573429"),(.144,.08,"af7546"),(1.077,.071,"39261c"),(1.134,.10,"855438"),(1.163,.131,"c58e52")]:
                rail([wall,h,0],[d,.043,9],color)
            for z in (-3.31,-1.456,1.4):
                with m.at([wall+sign*.04,1.72,z],ry(90*sign)):
                    lamp(0,0,.126)
                    rail([0,-.088,0],[.089,.24,.027],"693d28")
            for z in [-2.332,-.87]:
                for d,w,h,color in [(0,.544,.77,"6c361f"),(.033,.5,.728,"c88943"),(.042,.475,.696,"713324"),(.043,.44,.661,"ecb883"),(.046,.356,.535,"42707a")]:
                    box([wall+sign*d,1.687,z],[.03,w,h],color)
                m.ball([wall+sign*.062,1.73,z-.1],[.005,.09,.09],'f7c171',spec=-10)
                for j in range(4):
                    box([wall+sign*.065,1.543+.021*j,z+.065*j-.123],[.01,.118,.133],"273b42")
        # Cast brass vent with recessed throat and an adjusting slide.
        with m.at(GRILLE,ry(-90)):
            box([0,0,-.012],[.178,.119,.021],"ad8753","metal",-15)
            box([0,0,-.0006],[.143,.086,.002],"150f1b","flat")
            for j in range(-3,4):
                box([0,.011*j,.001],[.139,.0047,.007],"b59b71","metal",-15,rot=rx(26))
            for x in [-.078,.078]:
                for y in [-.047,.047]:
                    m.ball([x,y,-.001],.0043,"745139","metal",6,spec=-15)
                    box([x,y,.0033],[.005,.001,.0006],"271915")
    if name=='kitchen':
        # Buttermilk floor and dark dot inlay. High glazed dado.
        box([0,-.042,0],[8,.08,8],'704734','plaster',-23)
        for j in range(-6,6):
            for k in range(-7,6):
                x,z=(j+.41)*.324,(k+.4)*.324
                box([x,-.015,z],[.321,.03,.321],['e7bd8d','e4be92','edc597'][(j-k)%3],'plaster',-23)
                m.box([x+.162,.001,z+.162],[.042,.002,.042],"525956",'grain',spec=-23,rot=ry(45))
        box([0,1.38,-2.62],[6,3,.084],'edcfa0','plaster')
        for j in range(-13,14):
            for k in range(6,14):
                box([j*.156,(k+.5)*.156,-2.578],[.153,.152,.02],["42868a","417c7a","34747b","559194"][(j*j+3*k)%4],"metal",-17)
        for j in range(-3,4):
            x=.455*j
            box([x,.422,-2.306],[.454,.844,.53],'513426','elm')
            box([x,.486,-2.01],[.447,.71,.059],"945637",'elm')
            box([x,.399,-1.973],[.368,.477,.03],"c48954",'elm')
            box([x,.398,-1.967],[.339,.45,.03],"8e5436",'elm')
            rail([x,.744,-1.961],[.401,.143,.045],"b06a40")
            rail([x,.734,-1.912],[.127,.018,.028],"d19444")
            for sign in [-1,1]:knob([x+.063*sign,.735,-1.93],.019)
        box([0,.879,-2.261],[4,.081,.722],"f4cc9f","plaster")
        rail([0,.841,-1.899],[4,.023,.018],"844426")
        for i,x in enumerate([-.85,-.64,-.46,.82]):
            h=.208-.027*i
            m.lathe([x,.918,-2.22],[(0,.071),(h-.03,.079),(h,.068),(h,0)],'f3d79e',spec=-10)
            m.lathe([x,.918,-2.22],[(h,.082),(h+.015,.078),(h+.019,0)],'ae4628',spec=-10)
            knob([x,.95+h,-2.22])
        rail([.2,1.471,-2.495],[1.84,.042,.079],"653524")
        for i,x in enumerate([.36,.57,.78]):
            with m.at([x,1.465,-2.423],rz(-6+i*8)):
                m.tube([[0,.042,0],[0,-.233,0]],.013,"594435","elm",spec=-10)
                knob([0,0,0])
                m.ball([0,-.282,0],[.041,.072,.022],"c6894c","metal",spec=-15)
        with m.at(BOWL):
            m.lathe([0,0,0],[(0,.085),(.008,.093),(.057,.114),(.066,.115),(.067,.105),(.058,.103),(.022,.078),(.014,.065),(.014,0)],'fff1cc','grain',32,.65,-18)
            for y,r in [(.044,.1094),(.052,.1128)]:
                m.lathe([0,0,0],[(y,r),(y+.005,r+.002)],"166877","grain",32,.6,-18)
            for a in range(-150,181,45):
                with m.at(rot=ry(a)@rx(23)):
                    m.ball([0,.065,.084],[.011,.007,.002],"287878",sides=8,spec=-18)
    return m.pack()

def cover(m,c):
    # Scalloped teal binding. The hooked corner lifts the neighbouring pleats.
    x=np.linspace(-.82,.89,77)
    lift=np.exp(-((x+.146)/.22)**2)*c['lift']
    base=.110+.006*np.cos(x*66)+.186*lift+.048*np.exp(-((x+.146)/.07)**2)*(1-lift)
    y=base+(np.array([0,.013,.024,.031,.05,.36])[:,None])*(.49-base)/.34
    z=.286+.015*np.sin(x*49)+np.linspace(0,.012,6)[:,None]+.01*lift
    p=np.stack([x+0*y,y,z],-1).reshape(-1,3)
    i=np.arange(462).reshape(6,77)[:-1,:-1].ravel().reshape(5,-1)
    for j,color in enumerate(['25666a','d6b66b','245453','4c9692','347f80']):
        m.mesh(p,i[j,:,None]+[0,1,78,77],p[:,:2]*5,color,'cloth',.58,-12)

def torch(m,p):
    c=p['c']
    center=hands.grip(p,'R')
    mark=GRILLE+[-.03,.36*(1-c['aim']),-.28*(1-c['aim'])]
    from model import align
    with m.at(center,align(norm(mark-center),Z)):
        m.lathe([0,0,0],[(-.094,0),(-.094,.019),(.053,.02),(.073,.032),(.113,.032)],'1b1b26','rib',14,.6,-15)
        for y in (.049,.079,.104):m.lathe([0,0,0],[(y,.033),(y+.004,.033)],'957448','metal',14,spec=-15)
        m.lathe([0,0,0],[(.114,.03),(.114,0)],"fff6ce",spec=-16)

def supper(m,c):
    p=tin(c)
    with m.at(p):
        m.lathe([0,0,0],[(-.033,0),(-.033,.051),(-.03,.052),(.031,.052),(.032,.049),(.025,.047),(.02,0)],'837462','metal',32,.55,-15)
        m.lathe([0,0,0],[(-.026,.0525),(.026,.0525)],'bd341c','grain',32,spec=-10)
        for s in [-1,1]:
            m.lathe([0,0,0],[(s*.033-.002,.054),(s*.033+.002,.054),(s*.033+.002,.05)],'f6dfac','metal',32,spec=-15)
            m.lathe([0,0,0],[(s*.023-.0018,.053),(s*.023+.0018,.053)],'ffc14b','grain',32,spec=-10)
        # Deliberately pictorial label. A cream fish on a red band.
        with m.at(rot=ry(28)):
            m.ball([0,0,.052],[.024,.013,.003],"fff1bf",sides=14,spec=-10)
            m.mesh([[-.018,0,.054],[-.033,.013,.044],[-.033,-.013,.044]],[[0,1,2]],np.zeros((3,2)),'ffe2a0',spec=-10)
            m.ball([.013,.003,.055],.0025,"173c46",sides=8,spec=-10)
    hinge,angle,rivet,ring,T=metal(c)
    with m.at(hinge,rz(angle)):
        m.lathe([.045,0,0],[(-.001,0),(-.001,.049),(.001,.049),(.001,0)],"ceae75","metal",32,.6,-15)
        for r in (.034,.043):
            m.lathe([.045,0,0],[(.001,r-.001),(.002,r),(.001,r+.001)],"94622f","metal",32,spec=-15)
    m.ball(rivet,[.005,.003,.005],"f5d392","metal",sides=10,spec=-15)
    m.tube([rivet,ring+T@[-.014,0,0]],.0045,"d7b675","metal",spec=-15)
    a=np.linspace(0,2*np.pi,23)
    path=ring+np.stack([.016*np.sin(a),a*0,.012*np.cos(a)],1)@T.T
    m.tube(path,.0029,"ffe3a9","metal",sides=7,spec=-15,ref=Y)
