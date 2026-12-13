from stage import *
def sign(name,label,color,ink,sub=''):
 im=Image.new('RGB',(768,256),color);d=ImageDraw.Draw(im)
 d.rectangle((10,10,756,244),outline=ink,width=6)
 size=min(159,int(1010/len(label)))
 font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf',size)
 d.text((384,102 if sub else 125),label,fill=ink,anchor='mm',font=font)
 if sub:d.text((384,201),sub,fill=ink,anchor='mm',font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf',36))
 a=A(im).astype(float)*np.random.default_rng(888).normal(.98,.055,(256,768,1))
 register(name,Image.fromarray(np.clip(a,0,255).astype('uint8')))
def panel(b,P,W,H,R,t,c=(1,1,1),m=11):
 q=A([[[-W,H,0],[W,H,0]],[[-W,-H,0],[W,-H,0]]])
 b.grid(q@R.T+P,c,t,m,flip=True)
def branch(b,p,size,rng):
 for j in range(10):
  a=rng.uniform(0,2*pi);lift=rng.uniform(-.4,.7)
  r=size*rng.uniform(.34,.73)
  center=p+size*A([.36*sin(a),lift,.33*cos(a)])
  ball(b,center,[r,r*.76,r],A([.49,.656,.245])*rng.uniform(.75,1.4),'mottle',5,res=7)
def neighborhood(b):
 for nm,src in [('stucco','white_stucco'),('planks','weathered_plank_siding'),('mottle','forest_leaves_03'),('sidewalk','brushed_concrete')]:
  im=Image.open('media/part5/textures/'+src+'.jpg').convert('RGB').resize((512,512))
  if nm=='mottle':im=im.convert('L').point(lambda v:v*2.3+60).convert('RGB')
  register(nm,im)
 rng=np.random.default_rng(432)
 signs=[('GARDENIA','#772c32','#ffe78f','FLOWERS   •   GIFTS'),('SUNRISE','#0d5560','#fff1c4','CAFE   &   BAKERY'),('TROPIC','#c55429','#ffefbf','M O T E L'),('LAUNDRY','#15726f','#fbebe0','WASH   •   DRY'),('RECORDS','#672b41','#ffe28d','BUY   •   SELL'),('CABANA','#254535','#ffe299','FRESH   JUICE')]
 for name,bg,fg,sub in signs:sign(name,name,bg,fg,sub)
 sign('plate','NO PLNS','#eddfb8','#1b2744','S U N S H I N E')
 sign('address','1427','#194147','#f8e6b1')
 glass=[.222,.329,.335];metal=[.187,.16,.129];cream=[.96,.832,.612]
 colors=[[.82,.48,.309],[1,.85,.58],[.51,.73,.64],[.87,.634,.409],[.71,.291,.208]]
 for side in [-1,1]:
  R=rot(0,-side*90)
  for i in range(17):
   z=-136+i*8
   def pt(depth,y,off=0):return [side*(6.65-depth),y,z+off]
   name=signs[i%len(signs)][0]
   col=colors[(i+side)%len(colors)]
   height=5+(i%3)*1.6
   box(b,pt(-.6,height*.5),[.59,height*.5,4],col,'stucco',5,scale=2)
   box(b,pt(.042,.428),[.077,.35,3.98],[.632,.368,.242],'st_brick',5,scale=6)
   for y in [3.4,height-.2]:box(b,pt(.025,y),[.195,.101,4],cream,'stucco',5,scale=3)
   for j in [-1,1]:
    box(b,pt(.036,1.674,j*1.925),[.021,1.03,1.55],glass,'st_window_shop',11,scale=1.5)
    for pos in [-1.52,0,1.52]:box(b,pt(.078,1.671,j*1.925+pos),[.033,1.067,.043],metal)
    for pos in [1.76,2.37]:box(b,pt(.08,pos,j*1.925),[.031,.024,1.55],cream)
    if height>5:
     box(b,pt(.043,4.64,j*1.986),[.084,.73,.74],cream)
     box(b,pt(.132,4.64,j*1.986),[.031,.64,.67],glass,'st_window_upper',11)
   panel(b,pt(.121,2.956),1.32,.394,R,name,m=10)
   for j in range(16):
    box(b,pt(.465,2.608,(j-7.5)*.467),[.496,.044,.234],cream if j%2 else col,'twill',11,rot(0,0,-side*17))
    box(b,pt(.92,2.406,(j-7.5)*.467),[.026,.073,.234],cream if j%2 else col,'twill',11)
   x=side*5.39
   box(b,[x,.341,z+3.52],[.381,.23,.423],[.67,.345,.235],'stucco',5)
   tube(b,[[x,.45,z+3.52],[x,2.75,z+3.52]],[.112,.065],[.44,.28,.17],'st_bark',5,res=8)
   branch(b,A([x,2.795,z+3.52]),1.04,rng)
   branch(b,A([x,.721,z+3.52]),.528,rng)
   box(b,[side*4.77,.078,z],[.78,.082,4],[1.1,1.045,.952],'sidewalk',5,scale=2)
   box(b,[side*4.0,.064,z],[.096,.074,4],[.88,.654,.372],'stucco',5,scale=2)
   box(b,[side*.11,.015,z],[.045,.005,2.58],[1,.791,.4],'twill',5)
   if side==-1 and i==2:
    box(b,pt(.19,1.407,-1.2),[.12,1.3,1.58],[.887,.481,.239],'st_brick',5,scale=3)
    box(b,pt(.34,1.34,-1.14),[.053,1.18,.696],cream,'stucco',11)
    box(b,pt(.409,1.316,-1.146),[.029,1.13,.625],[.32,.36,.26],'planks',11)
    panel(b,pt(.454,1.794,-1.146),.328,.119,R,'address')
    for j in [-1,1]:
     q=A(pt(.795,.405,-1.14+j*.967));tube(b,[q-[0,.236,0],q+[0,.218,0]],[.153,.226],[.79,.327,.184],'stucco',5)
     branch(b,q+[0,.455,0],.484,rng)
     for k in range(32):ball(b,q+rng.uniform([-.276,.46,-.32],[.279,.75,.33]),.05,[1,.168,.196],res=6)
 for z in np.arange(-130,3,7.6):
  box(b,[0,.007,z],[3.956,.006,3.8],[.497,.447,.429],'road',5,scale=3)
 # Street furniture casts painted patches on the sidewalk. Utility lines sag between poles.
 for side in [-1,1]:
  for z in range(-138,-6,16):
   if side==-1 and z==-122:continue
   px=4.31*side
   bcol=[.267,.204,.155]
   tube(b,[[px,.1,z],[px,6.355,z]],[.097,.061],bcol,'st_bark',5,res=8)
   box(b,[px,5.94,z],[.72,.057,.06],bcol,'planks',5)
   for dx in [-.6,.6]:
    tube(b,[[px+dx,5.96,z],[px+dx,6.162,z]],.066,[.3,.35,.34],res=6)
    tube(b,[[px+dx,6.162-.735*sin(a*pi),z+a*16] for a in np.linspace(0,1,10)],.017,[.154,.112,.106],res=5,axis=[1,0,0])
   tube(b,[[px,4.28,z],[px-side*.34,4.73,z],[px-side*1.56,4.73,z]],.051,[.32,.294,.24],res=7,axis=[0,0,1])
   ball(b,[px-side*1.46,4.664,z],[.326,.105,.143],[.33,.31,.27],'twill',res=8)
   ball(b,[px-side*1.46,4.604,z],[.277,.071,.126],[1,.846,.62],m=6,res=8)
   if z in [-42,-90,-26]:
    for j in (-1,1):
     box(b,[px-side*.14,.55,z+j*.46],[.21,.39,.15],[.37,.427,.442] if j==1 else [.872,.417,.14],'twill',5)
     box(b,[px-side*.14,.99,z+j*.46],[.239,.06,.186],cream,'twill',5)
 for z in [-22,-67,-104,-142]:
  for i in range(10):box(b,[(i-4.5)*.768,.017,z],[.23,.004,1.203],[.83,.79,.683],'road',5)
  for s in [-1,1]:
   box(b,[1.97*s,.019,z+1.935],[1.73,.004,.1],[.816,.788,.68],'road',5)
 # silhouettes at the end of the avenue
 for j in range(19):
  h=7.5+8.4*(1+sin(j*31.772));x=-52+5.8*j
  for z in [-166,28]:
   box(b,[x,h*.5,z],[2.63,h/2,3],[.36,.422,.527],'st_window_upper',11,scale=[5,h])
   box(b,[x,h+.31,z],[1.39,.42,1.3],[.28,.27,.32],'stucco',5)
   tube(b,[[x,h,z],[x,h+3.6,z]],.056,[.25,.25,.24],res=5)
 # Traffic lights over the intersection
 for z in [-24,-69,-106,-144]:
  cable=A([[4.31*s,5.57+.63*s*s,z] for s in np.linspace(-1,1,11)])
  tube(b,cable,.023,[.144,.134,.12],res=5,axis=[0,0,1])
  for x in [-1.84,1.84]:
   box(b,[x,5.091,z],[.19,.638,.17],[.815,.459,.083],'twill',5)
   for k in [-1,1]:
    box(b,[x,5.08,z+k*.18],[.164,.596,.016],[.16,.137,.119])
    for i in range(3):
     y=5.433-i*.35
     ball(b,[x,y,z+.19*k],[.126,.126,.048],([1,.205,.092] if z==-24 else [.142,.268,.166]) if i==0 else [.094,.134,.126] if i==1 or z==-24 else [.32,.969,.68],m=6,res=8)
 # Before opening. Delivery wagons and taxis occupy the curb lanes.
 sign('cab','TAXI','#ffc243','#29252a')
 for index,(x,z) in enumerate([(3.04,-111),(3.02,-84),(3.05,-47),(-3.02,-17),(3.08,-129),(-3.05,-146),(3.01,-75)]):
  cab=index%2==1
  body=[.97,.57,.101] if cab else ([.36,.515,.512] if index%3==0 else [.725,.772,.823])
  rubber=[.126,.126,.137];chrome=[.614,.577,.5]
  def part(p,r,c,t='',m=11):box(b,A([x,0,z])+p,r,c,t,m)
  ball(b,[x,.028,z],[1.03,.012,2.27],[.16,.135,.124],res=12)
  part([0,.55,0],[.779,.311,1.929],body,'twill')
  part([0,.848,0],[.753,.048,1.936],body)
  part([0,.576,0],[.799,.045,1.931],rubber)
  length=1.17 if cab else 1.52
  for s in [-1,1]:
   part([0,.4,s*1.96],[.81,.092,.072],chrome)
   part([.54*s,.695,1.945],[.182,.085,.024],[.937,.876,.574])
   part([.54*s,.68,-1.946],[.132,.096,.035],[.813,.117,.087])
   for zz in [-1.27,1.27]:
    point=A([x+.776*s,.314,z+zz])
    tube(b,[point-[.085,0,0],point+[.085,0,0]],.283,rubber,res=12)
    for k,c in enumerate([rubber,chrome,rubber]):
     ball(b,point+[s*(.092+.016*k),0,0],[.032,.285-.103*k,.285-.103*k],c,res=10)
   part([s*.738,1.08,.01],[.024,.254,.039],body)
   part([s*.796,.974,.829],[.122,.057,.092],rubber)
  part([0,1.35,-.16],[.707,.052,length-.182],body,'twill')
  for i,j in [(0,1),(1,2),(2,3),(3,0)]:
   u=A([[-1,-1],[-1,1],[1,1],[1,-1]])[[i,j]]
   q=A([[[x+xx*rx,y,z+zz*(length-dz)-.16] for xx,zz in u] for rx,y,dz in [(.756,.881,0),(.694,1.348,.241)]])
   b.grid(q,[.19,.292,.345],'twill',11)
   tube(b,q[:,0],.046,body,res=5)
  if cab:
   part([0,1.483,0],[.326,.099,.133],[1,.657,.254])
   for s in [-1,1]:panel(b,[x,1.482,z+s*.146],.29,.09,rot(0,90-90*s),'cab')
