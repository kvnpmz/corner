from model import *
head=dict(np.load(data/'head.npz'))
key=A([.18,.797,.335])
def face(m,blink,smile,gaze,raiseb):
 p=head['p']+head['blink']*blink+head['smile']*smile+head['brow']*raiseb
 p=p.copy()
 p[:,[0,2]]*=1-ease((-p[:,1:2]-.128)/.046)*.61
 p[:,2]+=ease((-p[:,1]-.135)/.04)*-.017
 # Restrict the neck below the jawline so its UV border stays under the collar.
 neck=ease((-p[:,1]-.132)/.061)
 p[:,0]*=1-.14*neck
 m.mesh(p,head['f'],head['uv'],'ffffff','skin',.85)
 for sign in [-1,1]:
  eye=head['eye']*[sign,1,1]
  with m.at(eye,ry(gaze-3*sign)@rx(12-13*ease((gaze+4)/9))):
   m.ball(O,[.015,.014,.0158],'d7c7af','flat',16)
   m.ball([0,0,.014],[.0065,.0065,.0027],'392519','grain',12)
   m.ball([0,0,.0154],[.0036,.0036,.0019],'180e10','flat',10)
   m.ball([.0018,.0025,.017],.001,'ffe6bc','flat',6,spec=-1)
 m.lathe([0,0,-.005],[(.022,.083,.104),(.06,.084,.106),(.093,.072,.091),(.117,.05,.067),(.127,.025,.034),(.128,.001)],'97311b','rib',14,.64)
 m.lathe([0,0,-.005],[(.023,.082,.102),(.022,.091,.11),(.061,.093,.112),(.065,.084,.105)],'a5301e','rib',16,.57,tile=(3,.28))
 for i in [-1,0]:
  l=i*.034;h=l+.034
  m.quad([[l,.025,.106-.006*abs(i)],[h,.025,.106-.006*abs(i+1)],[h,.061,.109-.006*abs(i+1)],[l,.061,.109-.006*abs(i)]],'ffffff','badge',(.5,1),((i+1)/2,0))
def coat(m):
 # Fleece collar, half-open duck canvas jacket with quilted panels, flannel insert.
 jacket='404c61';dark='32394a';edge='62697a'; fur='d1b492'
 m.lathe(O,[(-.28,.18,.141),(-.01,.189,.153),(.122,.193,.144),(.214,.218,.142),(.303,.235,.127),(.338,.213,.107),(.374,.091,.065),(.39,.014,.01)],jacket,'canvas',14,.68,tile=(1.9,1.25),power=.8)
 # Cut the shirt to the opening and wrap it around the chest.
 rows=[(.106,.011,.157,.156),(.16,.031,.166,.16),(.24,.061,.172,.162),(.302,.089,.157,.14),(.331,.104,.148,.121),(.354,.097,.129,.093),(.375,.085,.105,.071),(.39,.073,.075,.021),(.39,.059,.025,-.048)]
 pts=[];uv=[];q=[]
 for i,(y,w,z,side) in enumerate(rows):
  for j,u in enumerate(np.linspace(-1,1,9)):
   k=len(pts)
   pts.append([u*w,y,mix(z,side,u*u)])
   uv.append([u*w*5+.26,(y-.11)*5])
   if i*j:q.append([k-10,k-9,k,k-1])
 m.mesh(pts,q,uv,'d4c59c','plaid',.79)
 m.tube([[0,y,z]for y,w,z,side in rows[:-5]],.005,"b56c53","plaid",6,.57,tile=(.1,1.4))
 for s in [-1,1]:
  def path(q):return A(q)*[s,1,1]
  def seam(q,r,c):m.tube(path(q),r,c,'bread' if c==fur else 'canvas',8,.52,tile=(.4,.52))
  seam([(.014,-.12,.153),(.012,.108,.152),(.056,.24,.164),(.104,.333,.128),(.092,.38,.049)],[.013,.012,.014,.017,.015],dark)
  seam([(.006,-.12,.161),(.008,.108,.165),(.048,.24,.174),(.094,.333,.137)],.0035,'c59960')
  seam([(.052,.237,.169),(.076,.277,.164),(.094,.309,.151),(.107,.35,.116),(.101,.377,.047),(.073,.371,-.046)],[.008,.022,.034,.042,.036,.032],fur)
  # Wrap the undershirt to the collar; keep the shirt placket below the notch.
  for a,b in zip([(.31,.002,.162),(.333,.017,.156),(.356,.032,.143),(.373,.044,.119)],[(.333,.017,.156),(.356,.032,.143),(.373,.044,.119),(.386,.055,.10)]):
   y,w,z=a;yy,ww,zz=b
   m.quad(path([(0,y,z+.002),(w,y,z),(ww,yy,zz),(0,yy,zz+.002)]),'c9bfa7','canvas',(.16,.075))
  seam([(0,.386,.104),(.029,.388,.1),(.059,.396,.076)],.005,'c7b792')
  seam([(.0,.31,.164),(.017,.333,.157),(.03,.356,.144),(.05,.386,.098)],.005,'70251a')
  m.quad(path([(.026,.352,.151),(.057,.304,.167),(.083,.357,.127),(.054,.393,.082)]),'e7c5a4','plaid',(.3,.43))
  seam([(.026,.352,.151),(.057,.304,.167),(.083,.357,.127)],.002,'581d13')
  # folds and edging
  seam([(.007,.115,.16),(.028,.169,.168),(.049,.23,.173)],[.0025,.002,.0025],'c5a782')
  with m.at([.119*s,.17,.121],ry(s*21)):
   m.box(O,[.088,.089,.012],lit(jacket,.92),'canvas',3)
   m.box([0,.039,.009],[.097,.032,.012],edge,'canvas',3)
   m.ball([0,.031,.019],[.007,.007,.003],'94754a',spec=.4)
  seam([(.118,.267,.134),(.164,.269,.115),(.214,.27,.081)],.003,edge)
 m.box([.003,.106,.171],[.014,.022,.008],'b78448','iron',5,.34)
 m.box([.003,.088,.174],[.009,.023,.004],'bd9b55','iron',5,.32,rot=rz(-9))
 for y,z in [(.162,.171),(.213,.176),(.265,.171),(.303,.161)]:
  m.ball([.0,y,z],[.005,.005,.0035],'ebc496')
def arm(m,a,hand,bend):
 # Two-link sleeve solved against wrist, independent pole for each elbow
 axis=norm(hand-a);pole=norm(bend-axis*(axis@bend))
 d=np.linalg.norm(hand-a);along=(.314**2-.279**2+d*d)/(2*d)
 e=a+axis*along+pole*np.sqrt(max(0,.314**2-along**2))
 p=[];cc=[];v=[]
 for u,r,light in [(-.1,.043,1.08),(.06,.083,1.08),(.22,.088,1.),(.39,.086,1.07),(.49,.081,1),(.52,.077,.81),(.6,.082,1.1),(.78,.074,.94),(.85,.079,1.13),(.94,.071,.81),(1,.068,.88),(1.13,.074,1.03),(1.22,.075,.97),(1.27,.066,.85),(1.35,.074,1.08),(1.56,.067,1.),(1.65,.063,.86),(1.73,.066,1.08),(1.81,.06,.84),(1.85,.044,.8)]:
  pos=mix(a,e,u) if u<=1 else mix(e,hand,u-1)
  q=norm(mix(norm(e-a),norm(hand-e),ease((u-.74)/.53)))
  rot=align(q,X)
  ang=np.arange(10)*2*pi/10
  rad=r*(1+.041*np.sin(3*ang+u*5))
  p.append(pos+(rad*np.sin(ang))[:,None]*rot[:,0]+(rad*np.cos(ang))[:,None]*rot[:,2])
  cc.append(lit('404c61',light));v.append(u/2)
 p=A(p)
 # Compress the thick fabric against the table
 p[:,:,1]=np.logaddexp(p[:,:,1]*170,-.3)/170
 m.rings(p,cc,'canvas',.55,tile=(.93,1.4),v=v)
 m.tube([mix(e,hand,x)for x in [.798,.83,.98,1]],[.051,.053,.044,.035],'343747','rib',10,.44,tile=(1,.28))
skin='c98a5d'
def finger(m,pts,r):
 m.tube(pts,r,skin,'grain',7,.78,tile=(.27,.43))
def loose(m):
 # Palm-down left hand on the table. Local -X is forward.
 m.ball([-.04,.036,0],[.065,.034,.049],skin,'grain',10)
 for i in range(4):
  z=.034-.022*i
  x=-.086+.006*i
  l=[.076,.083,.077,.066][i]
  r=.013-.00065*i
  finger(m,[[x+.03,.048,z],[x,.052,z],[x-l*.47,.044,z*1.17],[x-l*.83,.018,z*1.19],[x-l,.012,z*1.21],[x-l-.004,.011,z*1.21]],[r*1.18,r*1.12,r,r*.91,r*.75,.004])
 finger(m,[[-.026,.04,-.021],[-.065,.031,-.051],[-.094,.02,-.072],[-.126,.017,-.078],[-.135,.014,-.077]],[.027,.024,.017,.013,.007])
def hold(m):
 # Knuckles sit in front of a C handle. Thumb rests on the bridge.
 m.ball([-.106,.054,-.008],[.034,.044,.041],skin,'grain',10)
 for i in range(4):
  y=.08-.019*i;x=-.059-.002*i-.004*max(i-1,0)
  r=.0111-.00063*i
  finger(m,[[-.115,y-.002,.007],[-.1,y,.029],[-.082,y,.032],[x,y,.019],[x+.003,y,-.006],[x-.003,y,-.017],[x-.009,y,-.022]],[r*1.28,r*1.21,r*1.05,r,r*.9,r*.77,r*.47])
 finger(m,[[-.113,.071,-.017],[-.1,.095,.0],[-.082,.106,.009],[-.059,.102,.013],[-.054,.099,.012]],[.025,.02,.015,.013,.008])
 m.ball([-.065,.112,.014],[.01,.003,.007],'dc9f79')
def mug(m,angle,drunk):
 ivory='f6eada';green='245043'
 m.lathe(O,[(0,.001),(0,.036),(.006,.042),(.013,.045),(.096,.05),(.104,.05),(.106,.048),(.105,.044),(.099,.043),(.028,.039),(.027,0)],ivory,'grain',16,.63,.22,tile=(1,.5))
 for y,h in [(.015,.005),(.024,.0025),(.087,.003),(.094,.006)]:
  r=.045+.005*(y-.013)/.083+.0007
  m.lathe(O,[(y,r),(y+h,r+.0004)],green,'grain',16,.66,.08)
 for i in range(-2,2):
  p=[]
  for j,y in [(i,.029),(i+1,.029),(i+1,.085),(i,.085)]:
   a=j*.31-.36;r=.045+(y-.013)*.005/.083+.001
   p.append([r*sin(a),y,r*cos(a)])
  m.quad(p,'ffffff','pine',(.25,1),((i+2)*.25,0))
 m.tube([[-.041,.087,0],[-.071,.088,0],[-.086,.076,0],[-.086,.047,0],[-.075,.029,0],[-.04,.023,0]],.0085,ivory,'grain',9,.72,.21)
 # Ellipse with projected circle section remains level as cup rotates.
 with m.at([0,.094+.00038*angle-.004*drunk,0],rx(-angle)):
  m.lathe(O,[(0,.044,.044/cos(rad(angle))),(0,0,0)],'422316','grain',18,.25,.45)
def action(t):
 def s(a,b):return ease((t-a)/(b-a))
 up=s(.35,1.62)-s(2.50,3.76)
 sip=s(1.59,2.17)-s(2.24,2.55)
 turn=s(3.11,3.85)
 blink=max(s(.31,.38)-s(.4,.54),s(1.48,1.65)-s(2.51,2.72),s(3.24,3.31)-s(3.35,3.46),s(4.68,4.75)-s(4.76,4.9))
 yaw=-10-4*up+46*turn+1.5*sin(t*3)
 pitch=12-5*up-9*sip-12*turn+2.6*sin(pi*turn)+1.4*sin(t*4)
 r=ry(yaw)@rx(pitch)@rz(-3+turn*5)
 lean=.06*up; lift=.004*sin(3*t)-.013*up+.002*turn
 center=A([.003*sin(t*3)+.013*turn,.531+lift,.049+lean])
 mouth=center+r@[0,-.068,.099]
 tilt=-3*up-22*sip
 cr=ry(-10+up*-3)@rx(tilt)
 seated=A([-.042,.001,.428])
 cup=mix(seated,mouth-cr@[0,.105,-.046],up)+[0,0,.084*sin(pi*up)]
 return locals()
def animate(m,t):
 snow(m,t)
 a=action(t); r=a['r'];cup=a['cup'];cr=a['cr']; up=a['up']
 with m.at(a['center'],r):face(m,a['blink'],.08+.51*ease((t-3.33)/.77),-6+24*ease((t-3.01)/.19)-10*a['turn'],.24*a['turn'])
 with m.at([0,-.007+a['lift']*.62,a['lean']*.74],ry(a['turn']*7-2)@rx(2.7*up)):coat(m)
 with m.at(cup,cr):mug(m,a['tilt'],ease((t-2.03)/.36));hold(m)
 wrist=cup+cr@[-.123,.053,-.032]
 arm(m,[-.184,.296+a['lift'],.034+a['lean']],wrist,A([-.63,-1.,.38]))
 arm(m,[.181,.296+a['lift'],.028+a['lean']],A([.243,.049,.397]),A([.6,-1.,.34]))
 with m.at([.243,0,.397],ry(24)):loose(m)
 return a
from place import inside,outside,snow
def environment(m,art):
 inside(m,art);outside(m,art)
