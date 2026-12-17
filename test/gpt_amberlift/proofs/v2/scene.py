from model import *
head=dict(np.load(data/'head.npz'))
key=A([.18,.797,.335])
def face(m,blink,smile,gaze,raiseb):
 p=head['p']+head['blink']*blink+head['smile']*smile+head['brow']*raiseb
 p=p.copy()
 p[:,[0,2]]*=1-ease((-p[:,1:2]-.129)/.046)*.63
 p[:,2]+=ease((-p[:,1]-.135)/.04)*-.018
 m.mesh(p,head['f'],head['uv'],'ffffff','skin',.85)
 for sign in [-1,1]:
  eye=head['eye']*[sign,1,1]
  with m.at(eye,ry(gaze-3*sign)):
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
 jacket='404c61';dark='32394a';edge='62697a'; fur='d2b688'
 m.lathe(O,[(-.28,.18,.141),(-.01,.189,.153),(.122,.193,.144),(.214,.218,.142),(.303,.235,.127),(.338,.213,.107),(.374,.091,.065),(.39,.014,.01)],jacket,'canvas',14,.68,tile=(1.9,1.25),power=.8)
 m.lathe([0,0,.009],[(.092,.055,.126),(.124,.08,.144),(.24,.132,.164),(.318,.132,.151),(.351,.115,.133),(.38,.086,.098),(.391,.073,.071)],'fffcee','plaid',14,.7,tile=(4.0,1.35))
 m.tube([[0,.119,.15],[0,.238,.173],[0,.321,.16],[0,.375,.109]],.008,"642b1f","plaid")
 for s in [-1,1]:
  def path(q):return A(q)*[s,1,1]
  def seam(q,r,c):m.tube(path(q),r,c,'canvas',6,.52,tile=(.17,1))
  seam([(.014,-.12,.153),(.012,.108,.15),(.054,.24,.17),(.104,.333,.128),(.092,.38,.049)],[.013,.012,.014,.017,.015],dark)
  seam([(.006,-.12,.161),(.008,.108,.158),(.048,.24,.18),(.094,.333,.137)],.0035,'c59960')
  seam([(.052,.237,.169),(.076,.277,.164),(.094,.309,.151),(.107,.35,.116),(.107,.376,.037),(.091,.373,-.035)],[.008,.022,.034,.042,.036,.032],fur)
  with m.at([.131*s,.15,.129],ry(s*16)):
   m.box(O,[.103,.121,.012],lit(jacket,.92),'canvas',3)
   m.box([0,.048,.009],[.112,.032,.013],edge,'canvas',3)
   m.ball([0,.04,.019],[.008,.008,.003],'94754a',spec=.4)
  seam([(.118,.267,.145),(.164,.269,.127),(.214,.27,.081)],.003,edge)
 for y in [.152,.208,.268,.324]:
  m.ball([.0,y,.18-abs(y-.24)*.22],[.005,.005,.003],'ebc496')
def arm(m,a,b,hand,bend):
 # Two-link sleeve solved against wrist, independent pole for each elbow
 axis=norm(hand-a);pole=norm(bend-axis*(axis@bend))
 d=np.linalg.norm(hand-a);along=(.314**2-.279**2+d*d)/(2*d)
 e=a+axis*along+pole*np.sqrt(max(0,.314**2-along**2))
 p=[];cc=[];v=[]
 for u,r,light in [(-.1,.043,1.08),(.06,.083,1.08),(.22,.092,1.),(.39,.086,1.07),(.49,.081,1),(.52,.079,.89),(.6,.087,1.08),(.78,.074,.94),(.85,.078,1.08),(.94,.071,.91),(1,.068,.88),(1.13,.074,1.03),(1.22,.075,.97),(1.27,.066,.85),(1.35,.074,1.08),(1.56,.067,1.),(1.65,.063,.86),(1.73,.066,1.08),(1.81,.06,.84),(1.85,.044,.8)]:
  pos=mix(a,e,u) if u<=1 else mix(e,hand,u-1)
  q=norm(mix(norm(e-a),norm(hand-e),ease((u-.74)/.53)))
  rot=align(q,X)
  ang=np.arange(10)*2*pi/10
  rad=r*(1+.041*np.sin(3*ang+u*5))
  p.append(pos+(rad*np.sin(ang))[:,None]*rot[:,0]+(rad*np.cos(ang))[:,None]*rot[:,2])
  cc.append(lit('404c61',light));v.append(u/2)
 m.rings(A(p),cc,'canvas',.55,tile=(.93,1.4),v=v)
 m.tube([mix(e,hand,x)for x in [.798,.83,.98,1]],[.051,.053,.044,.035],'343747','rib',10,.44,tile=(1,.28))
skin='c98a5d'
def finger(m,pts,r):
 m.tube(pts,r,skin,'grain',7,.78,tile=(.27,.43))
def loose(m):
 # Palm-down left hand on the table. Local -X is forward.
 m.ball([-.042,.038,0],[.068,.032,.05],skin,'grain',10)
 for i in range(4):
  z=.034-.022*i
  x=-.086+.006*i
  l=[.076,.083,.077,.066][i]
  r=.013-.00065*i
  finger(m,[[x+.03,.048,z],[x,.052,z],[x-l*.47,.044,z*1.17],[x-l*.83,.018,z*1.19],[x-l,.012,z*1.21],[x-l-.004,.011,z*1.21]],[r*1.18,r*1.12,r,r*.91,r*.75,.004])
 finger(m,[[-.028,.04,-.025],[-.065,.031,-.051],[-.094,.02,-.072],[-.125,.019,-.081],[-.136,.016,-.081]],[.027,.024,.017,.013,.007])
def hold(m):
 # Knuckles sit in front of a C handle. Thumb rests on the bridge.
 m.ball([-.102,.056,-.008],[.034,.047,.043],skin,'grain',10)
 for i in range(4):
  y=.083-.0195*i;x=-.059-.002*i
  r=.0113-.00055*i
  finger(m,[[-.115,y-.002,.007],[-.091,y,.027],[-.073,y,.028],[x,y,.019],[x+.003,y,-.006],[x-.003,y,-.017],[x-.009,y,-.022]],[r*1.28,r*1.21,r*1.05,r,r*.9,r*.77,r*.47])
 finger(m,[[-.113,.071,-.017],[-.098,.093,-.011],[-.078,.104,-.004],[-.053,.102,.003],[-.049,.099,.004]],[.025,.02,.015,.013,.008])
 m.ball([-.06,.112,.003],[.01,.003,.007],'dc9f79')
def mug(m,angle):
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
 with m.at([0,.081+.014*(1+angle/26),0],rx(-angle)):
  m.lathe(O,[(0,.044,.044/cos(rad(angle))),(0,0,0)],'422316','grain',18,.25,.45)
def action(t):
 def s(a,b):return ease((t-a)/(b-a))
 up=s(.32,1.68)-s(2.46,3.82)
 sip=s(1.62,2.19)-s(2.25,2.52)
 turn=s(3.18,3.96)
 blink=max(s(.31,.38)-s(.4,.54),s(1.48,1.65)-s(2.51,2.72),s(3.24,3.31)-s(3.35,3.46),s(4.68,4.75)-s(4.76,4.9))
 yaw=-9-4*up+48*turn+1.5*sin(t*3)
 pitch=12-6*up-8*sip-15*turn+1.4*sin(t*4)
 r=ry(yaw)@rx(pitch)@rz(-3+turn*6)
 lean=.05*up; lift=.004*sin(3*t)-.013*up+.008*turn
 center=A([.004*sin(t*3),.532+lift,.05+lean])
 mouth=center+r@[0,-.068,.099]
 tilt=-3*up-23*sip
 cr=ry(-10+up*-3)@rx(tilt)
 seated=A([-.042,.001,.428])
 cup=mix(seated,mouth-cr@[0,.105,-.046],up)+[0,0,.084*sin(pi*up)]
 return locals()
def animate(m,t):
 snow(m,t)
 a=action(t); r=a['r'];cup=a['cup'];cr=a['cr']; up=a['up']
 with m.at(a['center'],r):face(m,a['blink'],.38*ease((t-3.7)/.75),-5+12*a['turn'],.24*a['turn'])
 with m.at([0,a['lift']*.6,a['lean']*.65]):coat(m)
 with m.at(cup,cr):mug(m,a['tilt']);hold(m)
 wrist=cup+cr@[-.123,.053,-.032]
 arm(m,[-.188,.307+a['lift'],.034+a['lean']],None,wrist,A([-.54,-1.,.38]))
 arm(m,[.188,.307+a['lift'],.028+a['lean']],None,A([.243,.049,.397]),A([.6,-1.,.34]))
 with m.at([.243,0,.397],ry(24)):loose(m)
 return a
from place import inside,outside,snow
def environment(m,art):
 inside(m,art);outside(m,art)
