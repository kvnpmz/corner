from players import *
navy=A([.094,.145,.246]);lapel=A([.18,.25,.37]);gold=[1,.738,.255]
def ring(b,P,R):
 a,v=np.meshgrid(np.linspace(0,2*pi,33),np.linspace(0,2*pi,9))
 n=np.stack([np.sin(a)*np.cos(v),np.cos(a)*np.cos(v),np.sin(v)],2)
 q=np.stack([np.sin(a),np.cos(a),np.zeros_like(a)],2)*.015+n*.00265
 b.grid(q@R.T+P,gold,m=7,n=n@R.T)
 a=np.linspace(0,2*pi,9)
 q=A([np.stack((r*np.sin(a),a*0+y,r*np.cos(a)),1) for y,r in [(.015,.003),(.023,.009),(.026,.005),(.0261,0)]])
 for i in range(8):
  for j in range(3):b.grid(q[j:j+2,i:i+2]@R.T+P,[[.65,.84,1],[1,.986,.955],[.43,.72,.85]][(i+j)%3],m=7)
 for i in (-1,1):
  tube(b,[P+R@[.004*i,.014,0],P+R@[.008*i,.024,0]],.0015,gold,m=7,res=6)
def hand(b,W,R,color,style='loose',side=1):
 def tr(p):return A(p)@R.T+W
 ball(b,W,[.029,.033,.027],color,"hide",res=8,R=R)
 ball(b,tr([0,.04,0]),[.041,.055,.022],color,'hide',res=10,R=R)
 for i in range(4):
  x=(i-1.5)*.017*side
  l=[.073,.078,.072,.059][i]
  curl={'grip':1.45,'loose':.55,'wave':.13,'pinch':.42 if i==0 else 1.56}[style]
  pts=[tr([x,.058,0])]
  for j in range(3):
   ang=curl*(.25+j*.92)
   pts.append(pts[-1]+R@A([x*(.24 if style=="wave" else .11),l*[.46,.31,.23][j]*cos(ang),l*[.46,.31,.23][j]*sin(ang)]))
  if style=='pinch':pts=[pt+R@[0,.006,0] for pt in pts]
  tube(b,pts,[.011,.010,.0087,.0065],color,'hide',res=7,axis=R[:,0])
  ball(b,pts[-1],.0067,A(color)*1.02,res=6)
  if i==0 and style=='pinch':
   ball(b,pts[-1]+R@[0,.003,-.006],[.0049,.0078,.0022],A(color)*[1.032,1.15,1.21],res=8,R=R@rot(48))
 if style=='pinch':path=[[-.023,.028,0],[-.042,.058,.031],[-.043,.091,.044],[-.035,.123,.036]]
 elif style=='wave':path=[[-.022,.016,0],[-.049,.042,.009],[-.069,.078,.007]]
 else:path=[[-.026,.023,.004],[-.04,.05,.027],[-.018,.071,.042]]
 pts=tr(A(path)*[side,1,1])
 tube(b,pts,np.linspace(.018,.009,len(pts)),color,'hide',res=8);ball(b,pts[-1],.009,color,res=6)
 return tr([-.034*side,.126,.033])
def arm(b,w,A0,E,W,R,style,side,jacket=False):
 clr=skin[w];fab=navy if jacket else A(fabric[w]);V=E-A0;L=W-E
 if jacket:
  tube(b,[A0-V*.16,A0,A0+.38*V,A0+.82*V,E,E+.12*L,E+.29*L,W-.12*L,W],[.04,.079,.073,.056,.064,.055,.057,.041,.042],fab,'tee',res=13)
 else:
  tube(b,[A0+V*.29,A0+V*.65,E,E+.29*L,W-.08*L,W,W+.082*L],[.053,.048,.039,.044,.029,.027,.022],clr,'hide',res=11)
  tube(b,[A0-.17*V,A0,A0+.22*V,A0+.52*V,A0+.57*V,A0+.58*V],[.034,.072,.073,.064,.065,.045],fab,'tee',res=14)
  tube(b,[A0+.513*V,A0+.529*V],.065,fab*.77,'twill',res=14)
 if w=='D':
  for d in [.12,.158]:
   tube(b,[W-d*L,W-(d+.018)*L],.032,[.984,.68,.234],m=7,res=12)
 if jacket:
  for t0 in [.11,.16,.21]:ball(b,W-L*t0+unit(np.cross(L,[0,0,1]))*(.042*side),.0055,gold,m=7,res=6)
 if w=='G':return W
 return hand(b,W,R,clr,style,side)
def torso(b,actor,H,R,jacket=False):
 w=actor.w;d=w=='D';clr=skin[w];fab=A(fabric[w])
 def tr(p):return A(p)@R.T+H
 def surf(rows,a=np.linspace(-pi,pi,29)):
  return tr([np.stack([rx*np.sin(a),a*0+y,rz*np.cos(a)+z],1) for y,rx,rz,z in rows])
 def piece(q,c,t,uv=None):b.grid(q,c,t,flip=True,uv=uv)
 neck=[(.022,.044,.052,-.026),(-.064,.052,.056,-.028),(-.10,.07,.074,-.023),(-.135,.104,.09,-.019),(-.185,.138,.102,-.01)]
 piece(surf(neck),A(clr)*.765,'hide')
 rows=[(-.106,.072,.074,-.022),(-.108,.12,.092,-.021),(-.127,.181,.101,-.022),(-.17,.216,.121,-.023),(-.238,.204,.139,-.02),(-.3,.186,.14,-.018),(-.381,.166,.124,-.014),(-.46,.152,.123,-.024),(-.532,.166,.131,-.029),(-.567,.161,.125,-.022),(-.59,.152,.12,-.022)]
 if d:rows=[(y,rx*.9,rz*1.03,z) for y,rx,rz,z in rows]
 piece(surf(rows),fab,'tee')
 if d:
  a=np.linspace(-1.05,1.05,25)
  yy=-.108-.09*np.cos(a)**3
  xx=.117*np.sin(a)
  rx,rz,cz=[np.interp(-yy,-A(rows)[:,0],A(rows)[:,k]) for k in (1,2,3)]
  ch=tr(np.stack((xx,yy,cz+.005+rz*np.sqrt(1-(xx/rx)**2)),1))
  tube(b,ch,.0019,gold,m=7,res=5)
  ball(b,tr([0,-.207,.12]),[.008,.012,.005],gold,m=7,res=8,R=R)
 collar=[(-.091,.065,.067,-.025),(-.091,.074,.076,-.024),(-.102,.089,.083,-.022),(-.105,.092,.084,-.022)]
 piece(surf(collar),fab*.74,'twill')
 if not d:
  piece(surf([(y,rx+.002,rz+.002,z) for y,rx,rz,z in rows[3:7]],np.linspace(-.878,.878,17)),[1,1,1],w+'print')
 if jacket:
  for sign in [-1,1]:
   angles=np.linspace(.0,pi,17)[None,:]
   edges=A([.51,.46,.455,.44,.38,.31,.19,.065,.01,.01,.01])[:,None]
   a=sign*(angles*(1-edges/pi)+edges)
   q=tr([np.stack([(rx+.014)*np.sin(aa),aa*0+y+.006,(rz+.015)*np.cos(aa)+z],1) for aa,(y,rx,rz,z) in zip(a,rows)])
   b.grid(q,navy,'twill',flip=sign==1)
   l=q[:9,0];o=q[:9,2]
   l=l+R[:,2]*.004;o=o+R[:,2]*.012
   o[3]=.66*l[3]+.34*o[3];o[6:]=l[6:]*.83+o[6:]*.17
   b.grid(np.stack((l,o),1),lapel,'twill',flip=sign==1)
   tube(b,l,.0023,[.23,.29,.39],res=5)
  for y in [-.415,-.492]:ball(b,tr([0,y,.127]),.009,gold,m=7,res=8)
  box(b,tr([.12,-.259,.14]),[.044,.009,.006],lapel,'twill',R=R@rot(0,25,3))
  box(b,tr([.119,-.241,.139]),[.03,.013,.003],[.91,.81,.63],R=R@rot(0,32,6))
 return tr

def driving_hand(b,side):
 # Fingers follow the rim in wheel space. Keep the wrist attached to the forearm.
 psi=radians(36 if side==-1 else 23)
 a=pi-psi if side==-1 else psi
 norm=unit(A([0,-.41,.91]))
 def rim(t):return A([cos(t),.91*sin(t),.41*sin(t)])
 C=A([.42,.752,.205])
 r=unit(rim(a));t=unit(np.cross(norm,r))
 basis=np.stack((t,norm,-r),axis=1)
 center=C+.192*r
 palm=center+r*.021-norm*.037
 wrist=palm-norm*.046+r*.008-[0,.036,0]
 clr=A(skin['G'])*1.08
 tube(b,[wrist,palm,palm+.014*norm],[.029,.032,.026],clr,'hide',axis=t)
 ball(b,palm,[.044,.04,.024],clr,'hide',res=10,R=basis)
 for i in range(4):
  rr=rim(a+(.15-.1*i)*side)
  pt=C+.192*rr
  path=[pt+norm*u+rr*v for u,v in [(-.044,.024),(-.011,.024),(.014,.023),(.027,.009),(.024,-.012),(.007,-.022)]]
  tube(b,path,[.012,.011,.0105,.010,.009,.007],clr,'hide',res=7,axis=t)
  ball(b,path[-1],.007,clr,res=6)
 thumb=[palm-.027*t*side,center-norm*.026-r*.009-.04*t*side,center-r*.03-.033*t*side]
 tube(b,thumb,[.021,.016,.012],clr,'hide',res=8,axis=t)
 ball(b,thumb[-1],.012,clr,res=6)
 return wrist

def denim(b,actor,w,tr):
 p,n,u,idx=actor.legs
 p=p.copy()
 hip=tr([0,-.554,-.028])
 boots=[]
 if w=='D':
  # plant the shoes in curb space. Belt and upper hip follow the leaning torso
  R=rot(0,33 if hip[1]>.86 else 104)
  p[:,0]*=1-.21*smooth((p[:,1]+.04)/.20)
  p[:,2]*=.86
  p[:,1]=np.minimum(p[:,1],.134)
  p=p@R.T
  anchor=hip-[0,.099,0]
  foot=A([-1.248,.845,-.351]) if hip[1]>.86 else A([-1.345,.844,-.115])
  p+=foot+(anchor-foot)*smooth((p[:,1:2]+.55)/.59)
  n=n@R.T
  boots=[(foot+R@[s*.138,-.719,.048 if s==1 else -.008],R) for s in [-1,1]]
 else:
  s=w=='M'
  anchor=hip-[0,.114,.053]
  p[:,1]-=(.11 if s else .01)*smooth((p[:,2]-.082)/.23)
  p[:,2]*=.83 if s else .9
  # legs turn down from the knees into the footwell
  k=smooth((p[:,2]-.305)/.307)
  p[:,1]-=k*(.126 if s else .046)
  ankle=A([-.043,.278,-.925] if s else [.421,.266,-.219])
  p+=anchor*(1-k[:,None])+ankle*k[:,None]
  boots=[(ankle+[d*.19,-.114 if s else -.006,.622 if s else .692],rot(-12 if s else -30,7*d)) for d in [-1,1]]
  ball(b,hip-[0,.011,0],[.152,.055,.119],[.152,.135,.14],'tee',res=10)
 b.add(p,n,u,idx,[.8,.8,.84],w+'6')
 a=np.linspace(-pi,pi,13)
 for pt,R in boots:
  layers=[(.070,.046,.05,0),(.017,.052,.061,0),(-.023,.057,.112,.041),(-.044,.06,.131,.059),(-.077,.061,.132,.06),(-.081,0,0,.06)]
  q=A([np.stack([rx*np.sin(a),a*0+y,rz*np.cos(a)+dz],1) for y,rx,rz,dz in layers])@R.T+pt
  b.grid(q[:4],[.222,.155,.128],'hide',flip=True)
  b.grid(q[3:],[.098,.093,.096],'twill',flip=True)
