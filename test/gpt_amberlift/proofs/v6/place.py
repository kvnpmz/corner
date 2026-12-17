from model import *
from paint import Image,ImageDraw,ImageFont,aged,cv,resize
def enamel():
 # A screen printed pennant, faded corners.
 rng=Rng(18)
 im=Image.new('RGB',(360,260),'#202b30')
 d=ImageDraw.Draw(im);d.rounded_rectangle((4,4,355,255),13,fill='#b74b23',outline='#eac991',width=5)
 d.rectangle((12,12,348,182),fill='#dbb266')
 d.ellipse((173,54,263,144),fill='#e05c22')
 d.polygon([(12,134),(82,78),(120,112),(163,59),(247,145),(269,103),(348,161),(348,182),(12,182)],fill='#4d6968')
 d.polygon([(119,113),(163,59),(195,92),(162,80),(156,98),(144,93)],fill='#f0dab6')
 for i in range(42):
  x=rng.uniform(22,338);y=rng.uniform(164,181);w=rng.uniform(6,15)
  d.polygon([(x-w,y),(x,y-4*w),(x+w,y)],fill='#163a3e')
 d.rectangle((12,171,348,182),fill='#163a3e')
 def lettering(text,y,size,c):d.text((180,y),text,font=ImageFont.truetype(str(data/'DejaVuSans-Bold.ttf'),size),anchor='mm',fill=c)
 lettering('CEDAR PASS',35,41,'#273939');lettering('COFFEE',211,58,'#f1dcb2')
 for x in [20,340]:
  for y in [20,240]:d.ellipse((x-4,y-4,x+4,y+4),'#48301d')
 a=resize(np.float32(im)/255,96,70,cv.INTER_AREA)
 return a*(1+aged(96)[:70,:,None])
def lamp(m):
 bronze='44332a'
 with m.at([.097,.754,.368],ry(12)*.9):
  m.tube([[0,.16,0],[0,.9,0]],.007,bronze)
  m.lathe(O,[(.137,.071),(.146,.071),(.16,.044),(.161,.022),(.19,.019),(.194,0)],bronze,'iron',12,.15,.39)
  m.lathe(O,[(-.008,.182),(-.002,.188),(.004,.186),(.006,.175)],bronze,'iron',12,.18,.3)
  for i in range(12):
   with m.at(O,ry(i*30)):
    def pane(x,y):
     r=.185-y*.84
     return [x*r*.259,y,r*.966]
    for j,(y0,y1,tint) in enumerate([(0,.022,[1.26,.65,.21]),(.025,.105,[1.25,.74,.27]),(.108,.122,[.9,.32,.085]),(.125,.14,[1.24,.72,.27])]):
     m.quad([pane(-1,y0),pane(1,y0),pane(1,y1),pane(-1,y1)],tint,'stucco',(.4,.4),(.25*i,.17*j),spec=-1)
    m.tube([pane(1,0),pane(1,.141)],.0034,bronze,sides=5)
    for h in [.024,.107,.124]:
     m.tube([pane(-1,h),pane(1,h)],.0025,bronze,sides=5)
    for q in range(3):
     w=.6-.12*q;y=.036+q*.015
     a,b,c=[A(pane(xx,yy))+Z*.002 for xx,yy in [(-w,y),(w,y),(0,y+.034)]]
     m.quad([a,b,c,c],'394338','grain',spec=-1)
  m.lathe([0,.012,0],[(0,.17),(0,.001)],[1.36,.97,.4],'grain',12,.05,-1)
def inside(m,art):
 art['enamel']=enamel()
 m.box([-.767,.6,-.53],[2.26,3.6,.09],'704932','planks',.54,ofs=(.09,.12))
 m.box([1.25,-.25,-.53],[2.12,.99,.09],'85644c','planks',.54)
 m.box([1.25,1.74,-.53],[2.12,1.,.09],'815136','planks',.55)
 wood='63412e'
 for y in [.195,1.24]:
  m.box([1.37,y,-.449],[2.15,.097,.14],wood,'walnut',(1,2))
  m.box([1.37,y+.05,-.42],[2.16,.026,.19],'896348','walnut',1.6,.12)
 for x in [.353,1.79]:
  m.box([x,.73,-.466],[.094,1.1,.132],wood,'walnut',(5,.39))
  m.box([x,.733,-.397],[.06,1.11,.018],'906044','walnut',(5,.48))
 for x in [.426,1.02,1.62]:
  m.box([x,.743,-.52],[.029,.99,.055],'78503a','walnut',(8,.43))
  m.box([x,.743,-.485],[.012,.99,.018],'895837','iron',1)
 m.box([1.04,.77,-.51],[1.53,.028,.062],'745039','walnut',1.4)
 m.box([1.04,.264,-.51],[1.53,.036,.068],wood,'walnut',1.4)
 m.box([1.04,.282,-.52],[1.53,.007,.052],'ab9074','walnut',1.)
 with m.at([.052,.889,-.466],rz(-3)):
  m.box(O,[.308,.224,.028],'36241a','walnut')
  m.quad([[-.152,-.11,.015],[.152,-.11,.015],[.152,.11,.015],[-.152,.11,.015]],'ffffff','enamel')
 for x in [-.319,.264]:
  m.box([x,.78,-.479],[.027,1.6,.022],wood,'walnut',(3,.47))
 # The banquette
 m.box([0,.021,-.267],[2.21,.62,.114],'461e21','leather',1.9)
 for i in range(17):
  x=(i-8)*.128
  m.lathe([x,0,-.222],[(-.21,.064,.057),(.214,.064,.055),(.291,.064,.046),(.317,.062,.034),(.319,.012,.01)],'722627','leather',12,.69,.19,tile=(.86,1.35),power=.64)
 m.box([0,.321,-.234],[2.2,.043,.145],'d2a678','leather',2,.16)
 m.box([0,.354,-.237],[2.25,.031,.166],'633622','walnut',1.27,.15)
 m.box([0,.344,-.153],[2.25,.009,.009],'c19256','iron',2,.23)
 m.box([0,-.03,.68],[1.32,.06,1.],[.58,.395,.271],'walnut',.96,.065)
 lamp(m)
 breakfast(m)
def breakfast(m):
 ivory='f9edcc';green='36544c'
 with m.at([-.337,.001,.683],ry(-12)):
  m.lathe(O,[(0,.004),(0,.086),(.012,.135),(.021,.142),(.023,.142),(.025,.14),(.021,.125),(.012,.102),(.01,.074),(.01,.001)],ivory,'grain',24,.4,.24)
  for r1,r2,y,h in [(.131,.136,.0237,.0016),(.123,.126,.0211,.001)]:
   m.lathe(O,[(y,r1),(y+h,r2)],green,'grain',24,.5,.23)
  # Uneven grilled edges and browned tops
  rng=Rng(12)
  for i in range(3):
   with m.at([rng.uniform(-.006,.006),.012+i*.018,rng.uniform(-.004,.004)],ry(92*i)):
    a=np.arange(18)*2*pi/18
    j=rng.uniform(.97,1.035,18)
    rows=[];cs=[]
    for y,r,c in [(0,.073,'a85923'),(.004,.082,'e1903c'),(.011,.085,'ffc171'),(.017,.081,'f6b358'),(.02,.074,'b86820'),(.021,.049,'d58937'),(.0215,.001,'dc8b38')]:
     rows.append(np.stack([j*r*np.sin(a),y+j*.001*np.cos(a*5),j*r*np.cos(a)],1))
     cs.append(col(c))
    m.rings(A(rows),A(cs),'bread',.47,.06)
  # A thin asymmetric pool, spilling over one edge and into the plate.
  a=np.arange(28)*2*pi/28
  f=.057+.009*np.sin(a*5)+.005*np.sin(a*9)
  f+=.023*np.exp(-((a-5.6)/.35)**2)
  f+=.016*np.exp(-((a-2.5)/.28)**2)
  p=[]
  for k,h in [(1,.068),(.91,.070),(.45,.071),(0,.071)]:
   p.append(np.stack([f*np.sin(a)*k,h+0*a,f*np.cos(a)*k],1))
  m.rings(A(p),'a65310','grain',.81,.89,tile=(1,.5))
  for ang,l in [(-47,1.),(-32,.70),(139,.56)]:
   with m.at(O,ry(ang)):
    p=A([[0,.070,.036],[.002,.070,.072],[.001,.067,.08],[0,.061,.084],[-.001,.052,.085],[0,.041,.086],[.001,.032,.086],[.002,.023,.087],[0,.014,.091],[.004,.012,.097]])
    rings=[]
    for i,(q,r) in enumerate(zip(p,[.015,.012,.009,.007,.007,.006,.005,.004,.005,.011])):
     u=np.arange(8)*2*pi/8
     rings.append(q+(r*l*np.sin(u))[:,None]*X+(.002*np.cos(u))[:,None]*(Y if i<2 or i>7 else Z))
    m.rings(A(rings[:round(10*l)]),'90400a','grain',.52,.6)
  m.ball([-.068,.012,.064],[.022,.002,.015],'9f4b0b','grain',11,spec=.48)
  m.box([0,.077,0],[.042,.013,.035],'ffde74','grain',3,.25,rot=ry(32))
  for x,z in [(.079,.055),(.087,.039),(.058,.082),(.077,.076),(-.066,.072),(-.085,.055),(.092,.063),(-.037,.023),(-.039,.04),(-.022,.042)]:
   y=.082 if z<.045 and x<0 else .022
   m.ball([x,y,z],.010,'47435b','bread',8,spec=.42)
 with m.at([-.538,.003,.649],ry(-10)):
  m.box(O,[.114,.005,.234],'ddc69e','canvas',1.8)
  for i in [-1,1]:
   m.box([i*.043,.003,0],[.004,.001,.234],'a5432b','canvas')
  m.tube([[0,.008,.093],[0,.009,.086],[0,.01,-.034],[0,.017,-.049],[0,.014,-.066]],[.005,.008,.004,.006,.011],'ffefe0','iron',7,.46,1.6)
  for i in range(4):
   x=(i-1.5)*.006
   m.tube([[x,.014,-.065],[x,.009,-.078],[x,.012,-.103]],[.0024,.0019,.0007],'ffffff','iron',5,.6,1.7)
 # Diner syrup carafe with chrome lever cap
 with m.at([-.07,.001,.744],ry(-19)):
  m.lathe(O,[(0,.002),(0,.047),(.007,.054),(.015,.054),(.116,.042),(.133,.036),(.14,.034)],'923f10','grain',14,.55,.71)
  for y,r in [(.005,.054),(.015,.054),(.116,.042)]:
   m.lathe(O,[(y,r),(y+.002,r+.001)],'c97b36','iron',14,.62,.49)
  m.lathe(O,[(.127,.039),(.135,.044),(.16,.044),(.17,.041),(.179,.028),(.18,.001)],'fff7db','iron',14,.33,1.5)
  m.box([-.039,.157,0],[.043,.018,.038],'e4d5b8','iron',2,1.5)
  m.tube([[.037,.149,0],[.069,.142,0],[.082,.125,0],[.08,.069,0],[.067,.053,0],[.044,.05,0]],.009,'423125','iron',8,.54,.4)
  m.box([.044,.182,0],[.066,.008,.02],'ac8c7a','iron',3,1.5,rot=rz(15))
def tree(seed):
 rng=Rng(seed); im=Image.new('RGBA',(330,640));d=ImageDraw.Draw(im)
 d.line([(165,638),(165,39)],fill='#232439',width=14)
 for t in np.arange(.88,.04,-.016):
  y=t*610;rad=170*t**.77
  for s in [1,-1]:
   x0=165+rng.normal(0,4)
   l=rad*rng.uniform(.51,1.)
   dy=rng.uniform(.15,.56)*l
   def branch(u):return x0+s*l*u,y+dy*(1-(u-1)**2)
   v=rng.uniform(.6,1.13)
   for j in range(25):
    a=j/25
    x,h=branch(a)
    f=rng.uniform(.39,.95)*(1-.65*a)*(28+t*43)
    q=tuple(np.uint8(A([28,44,64])*v*rng.uniform(.78,1.27)))
    d.polygon([(x-8,h-9),(x+s*14,h+f),(x+9,h-7)],q)
    d.line([(x,h),(x+s*18,h+f*.71)],q,width=5)
   if rng.random()<.97:
    for i in range(15):
     x,h=branch(rng.uniform(.05,.93))
     r=rng.uniform(4,14)*(.45+t)
     q=tuple(np.uint8(A([153,174,206])*v*rng.uniform(.72,1.11)))
     d.ellipse((x-r*1.55,h-8-r,x+r*1.55,h-8+r),q)
 return resize(np.float32(im)/255,144,288,cv.INTER_AREA)
def outside(m,art):
 rng=Rng(9845)
 for i in range(3):art['fir'+str(i)]=tree(i)
 # Snow and rolling hills
 art['sky']=np.linspace([.135,.17,.36],[.52,.58,.81],128)[:,None,:]+.04*aged(128)[:,:,None]
 m.quad([[-44,-4,-25],[47,-4,-25],[47,14,-25],[-44,14,-25]],'ffffff','sky',spec=-1)
 m.box([7,-.98,-7.5],[25,.4,13.4],'a3badf','stucco',.18)
 for z in [-15,-10,-6,-4.7,-3.25]:
  for x in np.arange(-1,24,-z*.14):
   x+=rng.uniform(-.22,.22);h=rng.uniform(2.,5.) if z<-5 else rng.uniform(1.73,2.48)
   if z>=-10 and x>2.13 and x<13.:continue
   w=h*.255
   m.quad([[x-w,-.8,z],[x+w,-.8,z],[x+w,h-.8,z],[x-w,h-.8,z]],[.87,.94,1.04],'fir'+str(rng.integers(3)))
 for x,z,h in [(2.66,-3.77,2.74),(3.33,-5.62,3.27),(4.14,-6.7,3.23),(4.40,-4.4,2.74),(2.01,-1.44,1.3)]:
  w=h*.207
  m.quad([[x-w,-.78,z],[x+w,-.78,z],[x+w,h-.78,z],[x-w,h-.78,z]],[.94,.95,1.04],'fir'+str(rng.integers(3)))
 # Chalet in the distance with two lights on.
 with m.at([12.78,-.91,-10.16],ry(-33)):
  m.box([0,.922,0],[4.,1.844,2.4],'414359','planks',.43)
  m.quad([[-2,1.84,1.202],[2,1.84,1.202],[0,3.12,1.202],[0,3.12,1.202]],'41435e','planks',tile=(1,1))
  for s in [-1,1]:
   m.box([s*1.16,2.363,0],[2.84,.16,3.04],'262539','walnut',rot=rz(-s*33))
   m.box([s*1.16,2.51,0],[2.84,.235,3.08],'acbee5','stucco',rot=rz(-s*33))
  m.box([1.32,2.55,.0],[.34,1.55,.32],'343142','stucco')
  for x,y in [(-1.28,1.),(.08,1.),(1.25,1.),(.04,2.236)]:
   m.box([x,y,1.24],[.64,.76,.09],'1f2130','walnut')
   m.box([x,y,1.30],[.49,.61,.04],[1.12,.637,.239],'stucco',1.7,-1)
   m.box([x,y,1.34],[.047,.68,.043],'342831')
   m.box([x,y+.08,1.34],[.52,.046,.043],'312839')
   m.box([x,y-.34,1.35],[.73,.088,.14],'adbedb')
 for x in np.arange(-.5,5,.82):
  m.box([x,-.31,-1.59],[.093,1,.12],'504c60','walnut')
  m.ball([x,.19,-1.59],[.076,.05,.095],'b4c7ef')
 m.box([2,-.04,-1.616],[6,.099,.08],'585872','walnut')
 m.box([2,.015,-1.616],[6,.043,.09],'acbfe1')
def snow(m,t):
 rng=Rng(8);n=3800
 x=rng.uniform(.7,6.4,n);y=rng.uniform(0,3.7,n);z=rng.uniform(-5.,-.78,n)
 p=np.stack([x+.091*t+.049*np.sin(y*29+t*2.),(y-t*rng.uniform(.33,.725,n))%3.7-.95,z],axis=1)
 r=rng.uniform(.0022,.0094,n)[:,None,None]
 q=p[:,None,:]+r*A([[-1.1,0,-.46],[0,-1.48,0],[1.1,0,.46],[0,1.48,0]])
 c=(rng.uniform(.72,1.13,n)[:,None]*[.82,.89,1.]).repeat(4,0)
 m.mesh(q.reshape(-1,3),np.arange(n*4).reshape(-1,4),np.tile(uvquad(),(n,1)),c,'flat',spec=-1)
