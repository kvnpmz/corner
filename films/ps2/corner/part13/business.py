from acting import *
from scipy.spatial.transform import Slerp
def blend(A0,B0,t):
    if t<=0:return A0
    if t>=1:return B0
    return A0@Rot.from_rotvec(Rot.from_matrix(A0.T@B0).as_rotvec()*t).as_matrix()
def specs(f,rows):
    r=rows['G'];q=rows['Q']
    right=ease(f,17,114)
    g=face(r,[0,.012+.013*right,.095])
    a=rot(*r[6:9])@rot(0,0,11*(1-right)-2)
    dad=face(q,[0,.048,.095])
    b=rot(*q[6:9])
    mid=A([-.093,1.416,1.94])
    u=ease(f,1571,1606)
    v=ease(f,1609,1639)
    h=mix(mix(g,mid,u),dad,v)
    h+=A([0,.055,.103])*pulse(f,1587,7)*(f>1571)*(f<1606)
    h+=A([0,.064,-.124])*pulse(f,1622,6)*(f>1609)*(f<1639)
    return h,blend(blend(a,rot(0,105),u),b,v)
def glasses(b,P,R):
    m=Batch()
    dark=[.109,.064,.033]
    for s in (-1,1):
        p=A([s*.039,0,0])
        tube(m,p+A([[-.034,.022,0],[.03,.022,0],[.034,.018,0],[.032,-.019,0],[.028,-.023,0],[-.029,-.023,0],[-.034,-.019,0],[-.034,.022,0]]),.0043,dark,res=6)
        tube(m,[[s*.069,.013,0],[s*.087,.007,-.046],[s*.082,0,-.116]],.0033,dark,res=5)
    tube(m,[[-.008,.007,0],[0,.011,0],[.008,.007,0]],.0039,brass,res=6)
    instance(b,m,P,R)
def fork(f,r):
    p=local(r,[-.094,-.117,.185])
    a=line(f,(550,18),(575,37),(612,23),(733,21),(771,4),(811,75),(836,11),(958,28),(1673,21),(1754,13),(1770,51),(1789,24))
    R=rot(0,212)@rot(a)
    p+=A([.012*sin(f*.18),.016*cos(.129*f),-.148*pulse(f,812,8)])
    p=mix(p,face(r,[0,-.018,.142])-R@[0,.131,0],window(f,1750,1770,1775,1793))
    return p,R
def note(f,r):
    v=ease(f,485,505)
    return local(r,[.053+.041*v,-.115-.17*v,.133+.153*v]),rot(*r[3:6])@rot(0,-22*v,-11+18*v)
def fingers(f,w,s):
    end=-1 if w=='G' else 1
    p=s*end
    q=pocket(end,p,f)
    if f>1392:q=corners(f)[(w=='M')*2+(p==1)]
    return q
def elbow(S,W,s,R,dist=.305):
    line=unit(W-S)
    pole=R@[s*.74,-.19,-.49]+[0,-.64,0]
    h=np.sqrt(max(.0004,dist**2-(np.linalg.norm(W-S)*.5)**2))
    return (S+W)*.5+unit(pole-line*(pole@line))*h
def grip(direction):
    y=unit(A(direction))
    x=unit(np.cross(y,[0,0,1] if abs(y[2])<.96 else [0,1,0]))
    return np.column_stack([x,y,np.cross(x,y)])
def targets(w,f,rows):
    r=rows[w];R=rot(*r[3:6]);tr=lambda p:local(r,p)
    for s in [-1,1]:
        S=tr([s*dict(Q=.218,W=.23).get(w,.159 if w in women else .19),-.17,-.015])
        W=tr([s*.225,-.704,.142])
        D=R@rot(158);style='loose'
        def to(point,orient,weight,kind='grip',offset=(0,.073,.023)):
            nonlocal W,D,style
            if weight<=0:return
            W=mix(W,point-orient@offset,weight)
            D=blend(D,orient,weight)
            if weight>.27:style=kind
        if w in 'MG':
            if f<882:
                sit=up(w,f)
                W=tr([s*(.244+.078*(1-sit)),-.644,.188+.122*sit])
                D=R@rot(126,0,-s*17)
                if f<300 and w=='M' and s<0:
                    to(local(rows['G'],[.105,-.185,.125]),R@rot(132,0,58),window(f,-10,7,119,161))
                if w=='M' and s==1:
                    to(note(f,r)[0]+R@[.049,-.018,.004],R@rot(32,-18,23),window(f,485,496,524,541),'pinch',[-.032,.118,.037])
                if w=='M' and s==-1:
                    to(tr([.002,-.125-.067*window(f,521,542,587,603),.132]),R@rot(-28,-8,-39),window(f,512,531,603,620))
                W=mix(W,S+R@[s*.062,-.542,.097],ease(f,816,851))
            end=-1 if w=='G' else 1
            if 855<=f<=1474:
                grab=ease(f,864,881) if w=='G' else ease(f,899,926)
                dst=fingers(f,w,s)
                dad=1 if w=='G' else -1
                reach=clip(w,'Reach',int(np.clip((f-859)*1.4,0,35)))
                W+=R@(reach[4+(s==1)]-reach[0]-[s*.2,-.48,.257])*.22*window(f,855,865,875,881)
                hold=grip([dad,.31,-.18])
                hold=blend(grip(dst-S),hold,ease(f,1343,1364))
                follow=blend(hold,rot(90),ease(f,1392,1426))
                to(dst,follow,grab*(1-ease(f,1394,1407)),'grip',[0,.111,.024])
                if f>=1394:
                    h=.273+.181*(s==end)
                    a=window(f,1394,1412,1432,1448)
                    to(A([end*h,1.382-.277*ease(f,1404,1428),-.419+.122*(s==end)]),rot(90),a,'touch',[0,.095,.018])
                if f>=1427 and s==end:
                    i=0 if end<0 else 1
                    a=pi*ease(f,1435+14*i,1450+14*i)
                    p=A([end*(.17+.298*cos(a)),1.086+.31*sin(a)+i*.03,-.316])
                    to(p,blend(rot(90),grip(p-S),ease(f,1437+14*i,1450+14*i)),window(f,1427,1435,1450+i*14,1458+i*14),'touch',[0,.095,.017])
            if w=='M' and s<0:
                to(A([0,line(f,(1450,1.37),(1467,1.503),(1475,1.155),(1481,1.155),(1495,1.43)),-.257]),rot(90),window(f,1441,1460,1482,1502),'touch',[0,.063,.019])
            if w=='G' and s==1 and f>=1548:
                P,U=specs(f,rows)
                to(P+U@[.067,.012,0],grip([-.41,.88,.23]),window(f,1548,1571,1609,1628),'pinch',[-.032,.118,.037])
        elif w=='W':
            W=tr([s*.321,-.529,.138]);D=R@rot(150,0,16*s)
        else:
            W=tr([s*.202,-.292,.368])
            D=R@rot(93,0,s*16)
            if w=='Y' and s<0:
                P,U=fork(f,r)
                to(P,R@rot(72,0,-4),1)
            if w=='Q' and s==1:
                palm=grip([0,.58,-1])
                to(A([-.126,1.384,1.951]),palm,ease(f,1534,1562),'wave')
                P,U=specs(f,rows)
                to(P+U@[-.067,.012,0],grip([.26,.89,-.29]),window(f,1596,1606,1640,1660),'pinch',[-.032,.118,.037])
                if f>1640:W=mix(W,tr([s*.183,-.33,.338]),ease(f,1640,1666));D=blend(D,R@rot(93),ease(f,1640,1666))
            if w not in 'YQ':
                j=ord(w)
                cheer=window(f,1471+j%9,1488+j%8,1524,1550)
                W=tr([s*(.221+.1*cheer+.036*sin(f*.21+j)),-.18+.13*s+(.348+.061*sin(.32*f+j+s))*cheer,.33-.18*cheer])
                D=R@rot(35-28*cheer,0,-s*18)
                style='wave' if s<0 else 'grip'
        E=elbow(S,W,s,R,.282 if w in women else .305)
        yield S,E,W,D,style
def arms(b,w,f,r,rows,shoulder=None):
    result=[]
    for s,(S,E,W,D,style) in zip([-1,1],targets(w,f,rows)):
        if w in women or w=='W':
            c=skin[w];m=1.56 if w=='W' else 1.
            ball(b,S,.061*m,c,'hide',res=7)
            tube(b,[S,.57*S+.43*E,E,.78*E+.22*W,W],A([.054,.053,.039,.046,.027])*m,c,'hide',res=8)
            hand(b,W,D,c,style,s)
            if w!='W' and w!='Y' and s>0:panel(b,W+D@[0,.13,0],.066,.048,D,'50')
        else:sleeve(b,w,S,E,W,D,s,style)
        result.append([S,E,W])
    return A(result)
def footprints(w,f,r):
    R=rot(*r[3:6])
    if w in seats:return A([A([*r[:3]])*[1,0,1]+rot(0,seats[w][2])@[s*.124,.369 if w in "ICRF" else .005,.421] for s in [-1,1]])
    feet=[]
    for s in [-1,1]:
        hip=local(r,[0,-.61,-.02])
        base=hip*[1,0,1]+(R@[s*.129,0,.0])*[1,0,1]+[0,.321,0]
        if w in 'MG':
            step=window(f,1240,1257,1353,1369)+int(w=='G')*window(f,1481,1499,1562,1576)
            base[1]+=step*max(0,s*sin(f*.235))*.078
            base[0]+=step*s*cos(f*.235)*.086
        feet.append(base)
    return feet
def caught_legs(b,p):return False
def dancer(b,H,R,f):
    tr=lambda p:A(p)@R.T+H
    c=skin['W']
    a=np.linspace(0,2*pi,13)
    hip=.164*sin(min(f,1414)*.181)
    for rows,shade,m in [([(0,.057),(.126,.119),(.163,.237),(.294,.208),(.476,.137),(.603,.154)],c,1),([(.531,.161),(.578,.164),(.692,.192),(.704,.19)],brass,7)]:
        b.grid(tr([np.stack([x*np.sin(a)+hip*y,-y+a*0,x*.674*np.cos(a)],1)for y,x in rows]),shade,'hide',m,flip=True)
    for s in [-1,1]:
        ball(b,tr([s*.093,-.225,.071]),[.116,.091,.084],c,'hide',m=1,R=R)
        ball(b,tr([s*.03,-.104,.072]),[.031,.021,.014],dark,R=R)
        X=tr([s*.099+hip*.61,-.666,0])
        tube(b,[X,X+[.034*s,-.319,.061],X+[s*.092,-.817,-.036]],[.096,.071,.042],c,'hide')
        ball(b,X+[s*.092,-.853,.02],[.08,.061,.122],dark)
def figure(b,w,f,rows,actor):
    r=rows[w]
    strategy=registry.lookup(w)
    if strategy:
        p=strategy.pose(r,f)
        p.feet=footprints(w,f,r);p.rows=rows;p.legsR=rot(0,seats[w][2])
        strategy.build(b,actor,p)
        return strategy.dress(b,actor,p)
    H=r[:3];R=rot(*r[3:6]);Q=rot(*r[6:9])
    j,fr,rnd,wd,sm,bl,br,gx,gy=r[9:18]
    actor.head(b,H+R@[0,.027,0],Q,j,sm,bl,br,(gx,gy),fr,.002*sin(f*.11),rnd,wd)
    if w=='G' and 30<=f<116:
        lid=1-ease(f,80,115)
        tmp=Batch()
        actor.head(tmp,H+R@[0,.027,0],Q,j,sm,1,br,(gx,gy),fr,.002*sin(f*.11),rnd,wd)
        for key in [('G0',1),('G2',2),('G3',2)]:
            p=b.parts[key][0][-1]
            target=tmp.parts[key][0][-1]
            xx=(p[:,:3]-(H+R@[0,.027,0]))@Q[:,0]
            m=xx<0
            p[m,:3]+=lid*(target[m,:3]-p[m,:3])
    coiffure(b,w,H+R@[0,.027,0],Q)
    if w in women:dress(b,w,H,R,f*.082,r[18],footprints(w,f,r))
    elif w=='W':dancer(b,H,R,f)
    else:
        tr=suit(b,w,H,R,.059*sin(.047*f)+.15*window(f,520,541,588,603) if w=='M' else -.072)
        if w=='M':
            for i in range(13):
                ball(b,tr([(-1)**i*(.087+.025*sin(i*3)), -.183-.032*i,.114+.009*cos(i)]),[.015+.008*sin(i),.022,.012],[1.06,.966,.784],'silk',23,5,R)
        if f<883:
            for s in [-1,1]:
                end=1 if w=='M' else -1
                hip=tr([s*.086,-.598,-.01])
                ankle=rot(0,turn(f))@[end*.262+s*.102,1.165,.897]
                step=ease(f,817,864)
                ankle=mix(ankle,footprints(w,f,r)[(s+1)//2]+[0,.085,0],step)
                knee=(hip+ankle)*.5+A([0,.033+.168*up(w,f)+.204*pulse(f,836,10),0])
                tube(b,[hip,knee,ankle],[.103,.091,.067],cloth[w],'twill',res=9)
                ball(b,ankle,[.079,.082,.138],[.114,.058,.041],m=3,R=R)
        else:legs(b,w,H,rot(0,np.degrees(np.arctan2(R[0,2],R[2,2]))),footprints(w,f,r),ease(f,1558,1590) if w=='G' else 0,R)
    return arms(b,w,f,r,rows)
def props(b,f,rows,show):
    if 'G' in show or ('Q' in show and f>=1606):glasses(b,*specs(f,rows))
    if 'M' in show and 484<=f<=539:
        P,U=note(f,rows['M'])
        P+=U@[.019,-.343,.027]*ease(f,519,539)
        panel(b,P,.061,.048,U,'50')
    if 'Y' in show:
        P,U=fork(f,rows['Y'])
        tube(b,[P+U@[0,-.086,0],P+U@[0,.096,0]],.006,brass,m=7,res=6)
        for x in [-.013,0,.013]:tube(b,[P+U@[0,.072,0],P+U@[x,.096,0],P+U@[x,.145,0]],.003,brass,m=7,res=5)
        if f<1772:ball(b,P+U@[0,.124,0],[.023,.017,.013],[1,.671,.172],res=6)
