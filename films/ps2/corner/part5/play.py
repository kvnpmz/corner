from block import *
import time,subprocess as sp
B=json.load(open('part5/shots.json'));shots=B['shots'];P=json.load(open('part5/performance.json'));art=json.load(open('part5/articulation.json'))
marks=[0, 2, 48, 89, 123, 154, 209, 267, 295, 363, 431, 476, 558, 603, 678, 772, 820, 885, 935, 989, 1031, 1068, 1102, 1132, 1185, 1235, 1285, 1321, 1390, 1443, 1491, 1521, 1612]
recorded=[0]+[e['start'] for e in P]+[B['frames']-1]
def stage_time(f):return float(np.interp(f,recorded,marks))
def waveform(f):return sin(f*.119)
def F(i):return P[i-1]['start']
def pulse(f,t,width=9):return np.exp(-((f-t)/width)**2)
def ease(f,a,b):return float(smooth((f-a)/(b-a)))
def keys(f,ls):
 for a,z in zip(ls,ls[1:]):
  if f<z[0]:
   e=ease(f,a[0],z[0]);return (1-e)*A(a[1:])+e*A(z[1:])
 return A(ls[-1][1:])
def act(w,f):
 ix=int(round(np.interp(f,marks,recorded)))
 a,hiss=art[w][ix];t=f/30
 wave=sin(4*t)+.54*sin(8*t)
 nod=sum(pulse(ix,e['start']+9,5)+.66*pulse(ix,e['end']-8,6) for e in P if e['speaker']==w)
 if w=='M':
  yaw,pitch,roll,smile,brow,lean=keys(f,[(0,-22,0,0,0,0,0),(35,-32,7,2,0,.7,0),(60,21,-3,-4,.85,1,.05),(110,23,0,0,.46,.16,.02),(133,-16,-6,4,.25,.05,.062),(178,-27,-3,-4,-.18,-.45,0),(218,-49,-8,3,.39,.36,.02),(273,-55,-6,-5,.65,.95,.038),(308,-48,5,0,.2,-.2,.02),(331,-45,19,2,0,-.2,.012),(360,-43,0,0,.44,.45,.01),(424,-38,-3,4,0,.8,.02),(486,-40,-6,0,.12,.5,0),(563,-57,-9,-4,.4,.2,.044),(617,-53,-7,-3,.25,.6,.024),(660,-48,-5,2,.79,.88,.03),(675,22,0,0,.68,.24,.008),(753,31,-5,3,.9,.52,.045),(848,24,0,0,.65,0,0),(884,15,21,-9,.0,-.35,-.026),(921,6,23,-4,-.12,-.46,-.02),(990,-6,14,2,-.1,1,-.014),(1033,-6,8,-3,.59,.85,.02),(1105,-12,14,-7,.33,-.12,.026),(1149,-10,13,-2,.6,.12,.038),(1171,-8,9,0,-.18,.94,.018),(1193,28,1,5,-.24,1,-.02),(1250,31,2,1,.0,.61,.009),(1358,22,-2,-9,-.24,.76,-.024),(1401,19,1,-6,.09,.3,.022),(1498,27,0,4,0,1,.018),(1582,22,-1,2,.7,.36,.014)])
  attention=ease(f,152,193)-ease(f,651,669)
  hop=pulse(f,55,11)+pulse(f,715,15)+.6*pulse(f,1043,16)
  H=A([-.054-.018*attention+.008*sin(t*1.77),.975+.004*wave+.014*hop,-.73+lean+.018*hop])
  br=rot(9+lean*80,5-16*attention+roll*.46,roll*.34)
  bl=[34,127,177,323,495,586,673,778,884,976,1090,1172,1296,1382,1478,1567]
 elif w=='G':
  yaw,pitch,roll,smile,brow,lean=keys(f,[(0,0,0,0,0,0,0),(34,-7,7,1,0,.4,.06),(80,-36,1,2,0,.56,.009),(118,-41,1,2,-.22,-.55,0),(162,-29,5,0,-.17,-.5,0),(214,-7,0,-3,0,.1,0),(660,0,0,0,0,0,0),(730,-5,1,0,-.08,0,0),(777,-17,4,2,0,-.25,0),(842,-5,2,-5,-.31,-.45,0),(896,0,2,0,-.05,-.3,0),(956,-18,1,4,-.11,-.52,0),(1030,0,0,0,0,.12,0),(1062,-12,-4,0,0,1,.026),(1095,-4,0,0,-.1,.18,0),(1188,-4,2,1,-.04,0,0),(1207,0,10,0,-.21,.6,.07),(1230,-9,0,0,-.23,0,0),(1284,-24,2,3,-.36,-.2,0),(1329,-56,0,1,-.1,.3,.016),(1383,-58,1,0,-.17,0,.01),(1447,-39,-1,0,-.16,-.4,0),(1506,-32,1,1,0,-.56,0),(1556,-59,1,4,-.15,-.81,.046),(1612,-62,-3,3,-.07,-.61,.036)])
  slump=pulse(f,836,31)
  H=A([.413+.00048*yaw,.987+.003*wave-.026*slump,-.237+lean-.019*slump]);br=rot(-7-5*slump+yaw*-.066,yaw*.39,roll*.5)
  bl=[30,111,193,669,771,812,846,937,1010,1084,1204,1270,1366,1430,1502]
 else:
  yaw,pitch,roll,smile,brow,lean=keys(f,[(0,29,1,2,0,.85,0),(30,48,4,-3,-.17,.45,0),(160,117,10,2,.09,.2,0),(211,116,9,2,.25,.92,.029),(248,119,13,-7,.36,.1,.04),(287,116,8,0,.3,.24,.02),(348,127,14,2,.8,.64,.01),(368,132,25,1,.17,.1,.03),(410,116,10,-3,.32,.16,.03),(470,119,11,-3,.02,-.23,.028),(534,115,7,3,.31,.72,.055),(564,106,10,3,.56,.34,.034),(610,118,8,-6,.45,.42,.058),(654,122,11,-4,.78,.59,.061)])
  H=A([-1.222,1.552,-.28]) if f<80 else A([-1.067+lean,1.247+.003*wave,-.162]);br=rot(3 if f<80 else 18,yaw*.7+14,0)
  H+=A([.015*pulse(f,622,19),.027*pulse(f,198,23)-.013*pulse(f,400,20),.018*sin(t*1.74)])
  bl=[37,218,277,345,381,480,529,590,633]
 blink=max(pulse(f,t,2.2) for t in bl)
 if w=="M":blink=max(blink,ease(f,120,125)-ease(f,143,151))
 if w=='G':blink=max(blink,.52*pulse(f,850,19))
 R=rot(pitch+.64*wave+3*nod,yaw+1.9*sin(t*2.8),roll+sin(t*3.1))
 glance=(np.sign(yaw)*min(abs(yaw)*.29,11) if w!='D' else 4)+3*sin(t*3)
 if w=="G" and 1195<f<1613:glance=-21
 if w=="D":
  glance=1+15*pulse(f,534,12)-9*pulse(f,315,8)+7*pulse(f,624,15)
  blink=max(blink,.22*pulse(f,651,13))
 if w=='M' and 884<f<1175:glance=-8+3*sin(f*.32)
 if w=='G' and 1040<f<1096:glance-=13*pulse(f,1064,10)
 return H,br,R,(a,smile,blink,brow+.17*nod,(glance,-pitch*.45+2*sin(t*2)-17*pulse(f,1041,36)*(w=="M")),hiss,.022*sin(t*3))
def player(b,w,f):
 actor=cast[w];H,br,R,face=act(w,f);jacket=w=='M' and f>=stage_time(shots[13]['start'])
 actor.head(b,H+[0,.018 if w=="D" else .027,0],R,*face)
 tr=torso(b,actor,H,br,jacket)
 denim(b,actor,w,tr)
 for side in [-1,1]:
  S=tr([side*(.167 if w=='D' else .187),-.17,-.023])
  S[1]+=.006*sin(f*.092)+.015*pulse(f,280,14)+.014*pulse(f,934,16)
  style='loose'
  if w=='G':
   E=A([.42+side*.248,.63,-.043]);W=driving_hand(b,side);handR=rot(20,side*67,side*6);style='grip'
  if w=='D':
   if f<80:
    E=S+A([.083,.024,-.107]);W=E+A([.046*sin(f*.18),.253,0]);handR=rot(0,202,-10*sin(f*.18));style='wave'
    if side<0:E=S+br@[-.048,-.248,.015];W=E+br@[-.017,-.212,.046];style='loose';handR=rot(173,92,0)
   else:
    E=S+A([-.02,-.21,.021]);W=E+A([.199,-.018,.027]);handR=rot(8,117,-75)
    if side==1:
     lift=ease(f,341,376)
     W=A([-.974+.037*pulse(f,489,13),.785+.31*lift+.007*waveform(f),-.347+.022*sin(f*.081)]);E=W+[-.222,-.094,.076];style='grip';handR=rot(23,126,-49)
     if lift>0:
      L=W+handR@[0,.069,.022];coat(b,L,rot(0,122,-6+sin(f*.12)*5))
  if w=='M':
   E=S+A([side*.048,-.212,.034]);W=E+A([-side*.108,.014,.208]);handR=rot(105,0,side*14)
   if side==1 and f>=859:
    W+=A([.036,-.058,.006])
   if side==-1 and f>=858:
    lift=ease(f,858,891);up=ease(f,967,1019);down=ease(f,1187,1226)
    target=tr([.006,-.289,.146])*(1-up)+A([-.116,.826,-.467])*up-[.033*up,.14*down,.008*sin(f*.1)]
    W=W*(1-lift)+target*lift;E=E*(1-lift)+A([-.269,.615,-.514])*lift
    handR=rot(93*(1-lift)+9*lift-23*up,14+12*sin(f*.09),-47*lift+49*up+9*sin(f*.1)*up)
    style='pinch'
   elif side==-1:
    g=pulse(f,276,15)+.89*pulse(f,450,20)+.58*pulse(f,720,17)
    W+=A([.012,.235,-.036])*g;handR=rot(100-70*g,14+45*g,27*g)
  tip=arm(b,w,S,E,W,handR,style,side,jacket)
  if w=='M' and side==-1 and f>=974:
   orient=rot(8*sin(f*.11)+39*pulse(f,1140,23),22*sin(f*.073),-9)
   center=tip+orient@[0,.013,0];ring(b,center,orient)
   global RP
   RP=center+[0,.004,0]
   shine=pulse(f,1026,3.4)
   if shine>.01:
    point=center+orient@[0,.026,0]+[0,0,.005]
    for angle in [18,108]:
     for sign in [-1,1]:
      q=A([[[-.001,0,0],[.001,0,0]],[[0,.015*sign,0],[0,.015*sign,0]]])
      b.grid((q*shine)@rot(0,0,angle).T+point,[1,1,.95],m=6)
def coat(b,L,R):
 q=A([[[x,y,z] for x,z in [(-r,-.018),(-r*.37,.014),(0,.004),(r*.43,.02),(r,-.023)]] for y,r in [(0,.045),(-.054,.141),(-.096,.159),(-.38,.113),(-.51,.131)]])
 b.grid(q@R.T+L,navy,'twill',flip=True)
 for side in [-1,1]:
  q=A([[[x*side,y,.031],[z*side,y,.038]] for x,y,z in [(.026,-.012,.046),(.023,-.07,.112),(.018,-.084,.066),(.017,-.09,.092),(.0,-.23,.012)]])
  b.grid(q@R.T+L,lapel,'twill',flip=side==1)
  tube(b,A([[.13*side,-.074,-.012],[.16*side,-.225,-.036],[.12*side,-.51,-.063]])@R.T+L,[.04,.058,.045],navy,'tee')
 ball(b,L+R@[0,-.248,.027],.009,gold,m=7)
def setup(w=270,aa=0):
 global cutaway,auto,lining,cast,world,car,passenger,driver,wheel,screen
 cast={k:Actor(k) for k in 'MGD'};world=street();car,passenger,driver,wheel=cabin();cutaway=cabin(True)[0];auto=coupe();lining=liner();screen=Screen(w,w*16//9,aa)
cameraLog=[]
def render(f):
 s=next(s for s in shots if s['start']<=f<s['end']);k=s['setup'];u=(f-s['start'])/s['frames']
 f=stage_time(f)
 screen.start();b=Batch()
 for w in ('MD' if s['id'] in [11,12] else 'MG' if k=='pair' else s['speaker'] or ''):player(b,w,f)
 cam=A(s['cam'],float);tgt=A(s['target'],float)
 if k=='brake':
  cam[2]-=1.45*(1-(1-min(1,(f-1199)/18))**2)
  tgt[1]+=.065*pulse(f,1214,5)
 if k=='ring':tgt=RP+tgt;cam=tgt+cam+[-.064*u,0,-.023*u]
 if k=='flag':cam[2]-=.255*(1-u)**2
 if k=='coat':tgt[1]-=.074*u
 if k=='window':cam[2]+=.055*u
 if k=='pair':
  tgt[0]+=.016
  tgt[1]-=.034
  cam[0]+=.074*(1-u);cam[1]-=.068;cam[2]+=.085
 if k=='shirt':tgt[1]+=.014
 if k=='M' and f>850 and f<966:
  tgt[1]-=.11*ease(f,879,918)
  cam[2]+=.163
 if k=='shirt' and f>660:cam[0]+=.37
 if k=='read':tgt[1]-=.049*(1-ease(f,978,1015))
 if k=='turn' and f>1500:cam[2]-=.12*u;tgt[2]-=.023*u
 if k=='G' and f>1400:cam[0]-=.147
 if k=='over' and f>500:cam[0]+=.089;tgt[1]+=.024
 if k=='D' and f>500:cam[2]+=.063;tgt[1]+=.022
 if k=='drive':cam[0]+=.13*u
 if k=='eyes':cam[0]+=.079
 if k=='shirt':tgt[1]+=.05*u
 if k in ('D','turn'):cam+=(tgt-cam)*.087*u
 if s['id'] in [11,12]:
  pivot=act(s['speaker'],f)[0];other=act('M' if s['speaker']=='D' else 'D',f)[0]
  cross=unit(np.cross(pivot-other,[0,1,0]))
  cam=other+cam[0]*unit(pivot-other)+cam[1]*cross
  tgt=pivot+[0,tgt[1],0]+cross*tgt[2]
 a=ease(f,670,701);d=ease(f,1199,1212)
 cam[1]+=.002*sin(f*.13)+.016*pulse(f,1206,4)
 if k!='brake':shadow.cast(b,act(s['speaker'],f)[0])
 screen.start()
 pr['glint'].value=.55+.44*sin(f*.072) if 668<f<1200 else .7
 cameraLog.append([s['id'],*cam.round(6),*tgt.round(6),s['vFov']])
 camera(cam,tgt,s['vFov']);pr['drive'].value=float((a-d)*(.6+.4*sin(f*.071)))
 travel=max(0,min(f-673,526))*.163
 speed=ease(f,673,741)
 if f>=1199:travel+=1.46*(1-(1-min(1,(f-1199)/18))**2)
 origin=(3.86-2.2*speed,0,121-travel)
 world.draw(origin)
 if k=='brake':
  auto.draw((0,.014*pulse(f,1207,4)-.006*pulse(f,1215,3),0));b.release();return screen.read()
 if k in ('window','coat'):
  rail=Batch();box(rail,[-.797,.824,-.27],[.071,.053,.806],[.266,.137,.117],'twill',4)
  box(rail,[-.778,.879,-.267],[.045,.006,.795],[.94,.464,.398],m=7)
  rail.draw();rail.release()
 if k not in ['flag','window','D','coat']:
  if s['id']==12:cutaway.draw()
  else:car.draw();lining.draw()
  if k not in ['window','D','over','coat','shirt','pair','read']:passenger.draw()
  if k not in ['M','eyes','shirt','read','over']:driver.draw()
  if s['speaker']=='G' or k=='pair':wheel.draw()
 b.draw();im=screen.read();b.release();return im
def sheet(frames,name,w=216,cols=7):
 im=Image.new('RGB',(cols*w,((len(frames)+cols-1)//cols)*(w*16//9)))
 for i,f in enumerate(frames):
  tile=render(f).resize((w,w*16//9))
  ImageDraw.Draw(tile).text((6,6),str(f),fill='white',stroke_width=2,stroke_fill='black')
  im.paste(tile,(i%cols*w,i//cols*(w*16//9)))
 im.save('part5/evidence/'+name+'.jpg',quality=94)
if __name__=='__main__':
 setup(288)
 sheet([(s['start']+s['end'])//2 for s in shots],sys.argv[1] if len(sys.argv)>1 else 'first')
