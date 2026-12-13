from paint import repaint,eyes
from stage import *
from scipy.spatial import ConvexHull
def clamp(x):return np.clip(x,0,1)
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def bell(x):return np.exp(-x*x)
skin={'M':[.976,.676,.528],'D':[.99,.668,.503],'G':[.71,.457,.349]}
fabric={'M':[.155,.144,.17],'D':[.314,.161,.234],'G':[.93,.876,.774]}
pivot=A([.007,.77,.061])
def hair(w,p):
 d=w=='D';g=w=='G'
 center=A([.01,.822,.075 if d else .033])
 top=p[(p[:,1]>.709)&(p[:,2]<( .178 if d else .143))&(abs(p[:,0]-.009)<(.099 if d else .085))]
 planes=ConvexHull(top).equations
 a=np.linspace(-pi,pi,37)[None,:];u=np.abs(a)
 hem=np.interp(u,[0,.28,.55,.76,.95,1.02,1.17,1.26,1.39,1.7,2,2.45,pi],[.871,.875,.87,.859,.85,.815,.786,.795,.821,.825,.79,.749,.73])+(d*.009)
 if d:hem=np.interp(u,[0,.4,.68,.87,1,1.25,1.7,2.15,pi],[.875,.884,.864,.84,.79,.758,.73,.731,.733])
 v=np.linspace(.005,1,11)[:,None]
 th=v*np.arccos(clamp((hem-center[1])/.226+.5)*2-1)
 ray=np.stack([np.sin(th)*np.sin(a),np.cos(th),np.sin(th)*np.cos(a)],2)
 dist=np.min(-(planes[:,-1]+planes[:,:3]@center)/np.maximum(.00001,ray@planes[:,:3].T),2)
 q=center+ray*dist[:,:,None]
 wave=np.sin(13*a+2*v)+.56*np.sin(24*a-3*v)
 pad=.008+.004*(1-v)+(.006 if d else 0)+.0013*wave*v
 pad+=.004*bell((u-1.64)/.34)*v
 if g:
  pad+=.009*bell((v-.68)/.21)*bell((a+.42)/.68)
  pad-=.0003*v*bell((u-1.52)/.5)
 q+=ray*pad[:,:,None]
 q[:,:,1]+=(1-v**2)*(.009 if g else .014)+.012*bell((v-.57)/.24)*bell((a-.28)/1.1)
 q[:,:,0]+=(1-v**2)*(-.006 if g else .013)
 q[:,:,2]-=(1-v)**2*.016
 if d:
  q[:,:,1]-=.018*(1-v)**1.3
  q[:,:,0]+=.003*np.sin(a)*v
  q[:,:,1]-=.004*bell((u-.34)/.28)*v**2
 else:
  q[:,:,1]-=(.007 if g else .004)*(1-v)
  q[:,:,1]+=.007*bell((v-.75)/.17)*bell((a+.31)/.97)
  if g:
   q[:,:,1]-=.006*bell((a-.44)/.52)*bell((v-.88)/.2)
   q[:,:,0]-=.001*bell((v-.48)/.42)
 if not d:
  q[:,:,0]+=(-.004 if g else .004)*bell((v-.56)/.21)*bell((a+.16)/1.04)
  q[:,:,1]+=(-.005 if g else -.004)*bell((v-.2)/.32)
  q[:,:,1]-=.004*bell((a-(.58 if g else -.59))/.166)*bell((v-.69)/.36)
  q[:,:,2]+=.0023*np.sin(20*a+v*4)*bell(a/.98)*v
  q[:,:,1]+=.002*np.cos(21*a+3*v)*bell(a/.92)*v
  q[:,:,1]-=.007*bell((u-1.13)/.1)*v**4
 # Lower the sweep, narrow the temples and graduate the hairline
 if not d:
  q[:,:,1]-=(.012 if g else .014)*smooth((q[:,:,1]-.872)/.06)
  q[:,:,0]=.009+(q[:,:,0]-.009)*(1-.058*smooth((q[:,:,1]-.798)/.073))
  q[:,:,2]-=.006*bell(a/.84)*bell((v-.62)/.36)
  q[:,:,1]+=.0045*bell(a/.68)*v**4+.002*np.sin(18*a+v*3)*v**3
  q[:,:,1]+=.008*bell((u-1.12)/.28)*v**3
 else:
  q[:,:,1]-=.007*smooth((q[:,:,1]-.883)/.067)
  q[:,:,1]+=.003*bell((a+.34)/.42)*v**2
  q[:,:,1]-=.006*bell((a-.54)/.29)*v**3
  q[:,:,2]-=.006*bell(a/.78)*v**4
  q[:,:,1]+=.0045*bell((a+.18)/.14)*v**4
 q=np.concatenate([q,q[-1:]-ray[-1:]*.018])
 U=np.broadcast_to(.5+a/(2*pi),q.shape[:2]);V=np.tile(np.r_[v.ravel(),1.02][:,None],(1,q.shape[1]))
 uv=np.stack((U+(.13 if g else -.116 if not d else .04)*V*bell(a/1.37)+.04*V*np.sin(a+.65),V*.94),2)
 n=unit(np.cross(np.gradient(q,axis=0),np.gradient(q,axis=1)))
 return q,n,uv
class Actor:
 def __init__(s,w):
  s.w=w;s.d=w=='D';s.r=Cast(w)
  s.hair=hair(w,s.r.geo[0][0]);s.orig=s.r.geo[0][0]
  for k in [0,2,3,6]:
   im=s.r.im[k]
   if k==0:
    a=repaint(A(im).astype(float),w)
    a[:,:,:3]*=dict(M=[1.065,.935,.836],G=[1.23,1.06,.94],D=[1.01,.915,.83])[w] if not os.getenv('PALE') else [1,1,1]
    im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    im.save('media/cast_part5/'+w+'skin.png')
   register(w+str(k),eyes(w) if k in (2,3) else im)
  b,z=s.r.pose(dict(M='SitRearLean',G='SitCarHeld',D='StandBooth')[w]);s.legs=s.r.deform(6,z)
  s.base=b['head'][:3,3]
 def head(s,b,H,R,jaw=0,smile=0,blink=0,brow=0,gaze=(0,0),hiss=0,sway=0):
  w=s.w;d=s.d
  def world(p):return (p-pivot)@R.T+H
  p,n,uv,j,wt,f=s.r.geo[0]
  p=p.copy()
  x,y,z=p.T.copy()
  f=f[(y[f].min(1)>.669)]
  eye=.810 if d else .816
  my=.741 if d else .745
  mx=.007 if d else .005
  mz=.174 if d else .155
  dx=x-mx;dy=y-my
  mouth=smooth((z-mz+.063)/.04)*bell((dx/.044)**2)
  pull=bell(dy/.023)*mouth
  p[:,1]+=smile*.008*pull*bell((abs(dx)-.026)/.014)
  p[:,0]+=smile*.24*pull*dx
  p[:,1]-=jaw*.012*mouth*smooth((.001-dy)/.006)
  p[:,2]-=jaw*.005*mouth*smooth((-dy)/.014)
  p[:,1]+=smile*.004*bell((abs(dx)-.043)/.02)*bell((dy-.033)/.024)*smooth((z-.082)/.02)
  if w=='G':
   p[:,0]+=.084*dx*bell((y-.723)/.035)*smooth((abs(dx)-.02)/.032)
   p[:,1]-=.003*bell((y-.707)/.019)
  if d:
   p[:,0]-=.087*dx*bell((y-.731)/.036)
   p[:,2]-=.0045*bell((y-.78)/.021)*bell(dx/.017)
   p[:,1]+=.004*bell((y-.693)/.019)*smooth((z-.096)/.035)
   p[:,1]+=.002*bell((y-.782)/.017)*smooth((z-.13)/.03)
   blink=.12+.88*blink
  e=y-eye+.051*dx
  lid=bell((abs(dx)-.031)/.017)*smooth((z-.086-.022*d)/.027)
  p[:,1]-=blink*lid*np.clip(e/.006,-1,1)*.0062*bell(e/.016)
  p[:,1]+=brow*.0065*lid*bell((e-.024)/.014)*(1-.47*np.sign(dx))
  col=1-.22*bell((y-.675)/.036)-.13*bell((y-.868)/.021)
  neck=smooth((.728-y)/.046)*(1-smooth((z-.088)/.035))
  p[:,0]=mx+(p[:,0]-mx)*(1-.85*neck)
  p[:,2]=.037+(p[:,2]-.037)*(1-.85*neck)
  scalp=smooth((y-.847)/.031)
  p[:,0]-=.054*dx*scalp
  p[:,1]-=.006*scalp
  if not d:
   p[:,0]-=.066*dx*smooth((y-.803)/.064)
   p[:,1]-=.008*smooth((y-.875)/.05)
   p[:,2]-=.006*bell(dx/.083)*scalp*smooth((z-.042)/.068)
  else:
   p[:,1]+=.007*smooth((.728-y)/.045)
   p[:,0]+=dx*.033*bell((y-.762)/.041)
  p[:,1]+=.0025*bell((y-.706)/.017)*smooth((z-.066)/.035)
  b.add(world(p),n@R.T,uv,f,np.repeat(col[:,None],3,axis=1),w+'0',1)
  for k in (2,3):
   pp,nn,uu,_,_,ff=s.r.geo[k];ct=pp.mean(0)
   pos=pp-ct
   uu=(pos[:,[0,1]]-[gaze[0]*.000265,gaze[1]*.00019-.0002])*[28,-28]+.5
   pos[:,1]*=1-.89*blink;pos[:,2]-=.003*blink
   b.add(world(pos+ct),nn@R.T,uu,ff,[1,.86,.84],w+str(k),2)
  a=np.linspace(-1,1,25)
  kiss=(1 if w=="M" else 0)*blink*bell((smile-.24)/.26)
  x=a*(1-.395*kiss)*(.0218+.0049*smile+.0016*hiss-.0027*jaw*(1-hiss))
  y=my+smile*.0066*a*a-.00037*a*a+.0005
  z=mz+.001+.002*kiss-(.0105 if d else .0107)*a*a
  curve=(1-a*a)**.66
  cupid=bell((abs(a)-.255)/.19)
  height=(.00063+.0115*jaw+.0017*max(smile,0))*curve
  upper=y+.12*height+.00065*cupid
  lower=y-height-.00023
  def strip(y0,y1,z0,z1,c0,c1,mode=2):
   def row(yy,zz):return np.stack([x+mx,yy,z+zz],1)
   col=np.stack([np.broadcast_to(c0,(len(x),3)),np.broadcast_to(c1,(len(x),3))])
   q=np.stack([row(y0,z0),row(y1,z1)])
   b.grid(world(q),col,m=mode,n=np.broadcast_to(R[:,2],q.shape))
  strip(upper,lower,.0011,.0011,[.106,.034,.026],[.185,.041,.042])
  vis=float(smooth((jaw+max(0,smile)*.24-.08)/.24))
  side=(.72+.28*curve-.06*np.maximum(0,np.cos(20*a))**4)[:,None]
  ivory=(A([.14,.046,.034])+A([.655,.651,.583])*vis)*side
  strip(upper-.018*height,upper-height*(.056+min(.45,max(0,smile)*.17+jaw*.248+hiss*.33))*(1-.49*a**2),.00125,.0015,ivory*.62,ivory)
  strip(lower+height*jaw*.164,lower,.0016,.0014,[.29,.085,.089],[.255,.058,.048])
  lip=A([.76,.325,.273] if d else [.546,.266,.201] if w=='G' else [.703,.36,.292])
  outer=(.0031+.0014*cupid+.00065*d)*curve
  strip(upper+outer,upper,.0001,.0019,lip*.845,lip*.628,0)
  strip(lower,lower-(.00275+.001*d)*curve,.00185,.0025,lip*.805,lip*1.104,0)
  strip(lower-(.00275+.001*d)*curve,lower-(.0053+.0012*d)*curve,.0025,-.002,lip*1.104,lip*.773,0)
  q,n,uv=s.hair
  b.grid(world(q),[1,1,1],w+'hair',3,n=n@R.T,uv=uv)
  if not d:
   for ii in range(8):
    v=np.linspace(0,1,9)[:,None]
    u=np.linspace(-1,1,4)[None,:]
    I=(.31+.657*v)*10
    J=18+(ii-3.5)*1.19+u*.77+(-2.13 if w=='G' else 1.8)*(1-v)
    i=I.astype(int);j=J.astype(int)
    def blend(g):
     a=(I-i)[:,:,None];d=(J-j)[:,:,None]
     return (1-a)*(g[i,j]*(1-d)+g[i,j+1]*d)+a*(g[i+1,j]*(1-d)+g[i+1,j+1]*d)
    normal=unit(blend(n));off=(.0055*(1-u*u)+.002*np.sin(ii*4))*(np.sin(v*pi))-.0025
    strand=blend(q)+normal*off[:,:,None]
    b.grid(world(strand),[.95+.027*(ii%4)]*3,w+'hair',3,uv=blend(uv),n=normal@R.T)
  if d:
   a=np.linspace(.87,2*pi-.87,31)[None,:];v=np.linspace(0,1,10)[:,None]
   u=np.sin(a);cz=np.cos(a);front=np.maximum(0,cz)
   x=.011+(.107+.024*v+.007*np.sin(8*v+3*a)+.004*np.cos(15*a+v*5))*u
   y=.864-v*(.36+.04*cz+.011*np.cos(a*9))
   z=.066+.13*cz-.03*v+.004*np.cos(a*11-v*5)+v**2*front*.188
   q=np.stack([x,y,z],2)
   q[:,:,0]-=.031*u*bell(v/.14)
   q[:,:,2]-=.011*cz*bell((v-.24)/.20)
   q[:,:,2]-=.064*cz*bell(v/.14)
   q[:,:,1]+=.015*bell(v/.17)
   q=world(q);q[:,:,0]+=v*v*sway
   b.grid(q,[.95,.95,.95],w+'hair',3,flip=True)
   for sign in [-1,1]:
    v=np.linspace(0,1,12)[:,None]
    u=np.linspace(-1,1,5)[None,:]
    X=.011+sign*(.036+.052*np.sin(np.minimum(1,v*3.8)*1.55)+.004*np.sin(v*10)+.019*v+u*.021*(1-v**4))
    Y=.912-v*(.37+.012*sign)+.014*u
    Z=.121+.016*np.cos(v*6+sign)-.036*v+.008*(1-u**2)-.015*u
    Z+=.061*v**2
    q=world(np.stack(np.broadcast_arrays(X,Y,Z),2))
    q[:,:,0]+=sway*v*v
    b.grid(q,[1.25,1.16,1.11],w+'hair',3,uv=np.stack(np.broadcast_arrays(.25+.063*u,v),2),flip=sign==1)
    ear=world(A([.012+.086*sign,.767,.076]))
    tube(b,[ear,ear+[0,-.028,0]],.0016,[1,.74,.3],m=7,res=6)
    ball(b,ear+[0,-.029,0],.005,[1,.83,.51],m=7,res=8)
def portrait():
 S=Screen(360,480,4);out=Image.new('RGB',(5*360,3*480))
 for j,w in enumerate('MGD'):
  a=Actor(w)
  for i,(yaw,jaw,smile,blink) in enumerate([(0,0,0,0),(0,.81,.85,0),(36,.45,.8,0),(79,0,0,0),(-17,.1,.7,1)]):
   b=Batch();a.head(b,A([0,0,0]),rot(0,yaw),jaw,smile,blink,.6)
   S.start();camera([0,.065,.67],[0,.04,0],34,.75);b.draw();out.paste(S.read(),(360*i,j*480));b.release()
 out.save('part5/evidence/'+os.getenv('LABEL','heads')+'.jpg',quality=94)
if __name__=='__main__':portrait()
