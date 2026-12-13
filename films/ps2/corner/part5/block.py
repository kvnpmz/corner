from district import *
from wardrobe import *
tile=json.load(open('media/tex/p4/tiles.json'))['tiles']
def setpiece(b,name):
 j,data=glb.read('media/'+name+'.glb')
 for node in j['nodes']:
  if 'mesh' not in node:continue
  matx=A(node.get('matrix',np.eye(4))).reshape(4,4).T
  for mesh in j['meshes'][node['mesh']]['primitives']:
   nm=j['materials'][mesh['material']]['name']
   a=mesh['attributes']
   def acc(k):return glb.accessor(j,data,a[k])
   f=glb.accessor(j,data,mesh['indices']).reshape(-1,3)
   p=trans(acc('POSITION'),matx);uv=acc('TEXCOORD_0');n=acc('NORMAL')@matx[:3,:3].T
   if name in ['set','cards']:
    if nm=='car_paint':continue
    if nm in ('metal','signband'):
     center=p[f].mean(1)
     f=f[~((abs(center[:,0]-3.34)<1.12)&(center[:,1]<1.7))]
     if not len(f):continue
    t='st_'+nm
    if t not in textures:register(t,Image.open('media/'+tile[t][0]))
    c={'stucco_warm':[1.1,.68,.44],'stucco_green':[.54,.93,.79],'stucco_pink':[1,.6,.54],'awning':[1,.42,.34],'palm_frond':[.76,.96,.62],'shrub':[.75,1,.62]}.get(nm,[1,1,1])
    b.add(p,n,uv/(tile[t][1] if name=='set' else 1),f,c,t,5)
   elif nm=='Material_0':
    col=acc('COLOR_0')[:,:3]/255.
    palette={27:[.105,.092,.115],57:[.819,.781,.67],145:[.18,.123,.086],149:[1,.94,.77],178:[.96,.571,.582],185:[.28,.28,.28],190:[.32,.229,.23],241:[.64,.078,.067],165:[.108,.101,.098],237:[1,.7,.37]}
    if 'door' in name:p+=[-.955,0,.4]
    ids=acc('COLOR_0')[:,0]
    for i,color in palette.items():col[ids==i]=color
    if node['name'].startswith('Mesh_'):
     col[ids==190]=[.74,.72,.65];col[ids==241]=[.242,.231,.244]
    b.add(p,n,uv,f,col,'',0)
def street():
 b=Batch();setpiece(b,'set');setpiece(b,'cards')
 neighborhood(b)
 box(b,[0,0,-65],[80,60,131],[1]*3,m=8)
 for z in (-155,14):
  for j in range(14):
   x=(j-7)*6
   height=7+5*sin(j*1.73)
   box(b,[x,height/2,z],[3.02,height/2,2.9],[.454,.376,.364],'st_brick',5,scale=4)
   for h in np.arange(1.6,height-.55,2.28):
    box(b,[x,h,z+(3 if z<0 else -3)],[2.4,.62,.18],[.226,.28,.284],'st_window_upper',11,scale=[3,1])
 return b
def seat(b,x,y,z,width,height,depth,lean=0):
 r=rot(-lean);a=np.linspace(-pi,pi,29)
 def tr(p):return A(p)@r.T+[x,y,z]
 def panel(ww,dd,rows,t,col,dx=0,dz=0):
  q=[]
  for v,scale in rows:
   xx=np.sign(np.sin(a))*abs(np.sin(a))**.53
   zz=np.sign(np.cos(a))*abs(np.cos(a))**.53
   q.append(np.stack([dx+ww*scale*xx,a*0+v*height,dz+dd*scale*zz],1))
  b.grid(tr(q),col,t,4)
  return tr(q)
 l=[(-.504,.0),(-.50,.79),(-.45,.99),(-.20,1),(.28,.984),(.432,.938),(.488,.83),(.5,.74),(.5,0)]
 q=panel(width,depth,l,'twill',[.41,.248,.215])
 for k in [1,6]:tube(b,q[k],.003,[.65,.415,.308],res=5)
 panel(width*.695,.022,[(-.4,.04),(-.36,.94),(-.24,1),(.27,.94),(.38,.85),(.4,.01)],'seat',[.56,.378,.29],dz=depth*.89)
 for side in [-1,1]:
  panel(width*.162,depth*.57,l[1:-1],'twill',[.46,.25,.192],side*width*.807,depth*.6)
def cabin(cutaway=False):
 car=Batch()
 trim=[.196,.134,.125];chrome=[.55,.49,.45]
 if not cutaway:box(car,[0,1.273,-.437],[1.04,.013,1.49],[.39,.314,.255],'twill',4,scale=3)
 box(car,[0,.23,-.32],[.82,.04,1.1],trim,'twill',4)
 seat(car,0,.613,-1.176,.674,.602,.076,14)
 seat(car,0,.306,-.931,.702,.124,.215)
 for i in [-1,1]:
  box(car,[i*.802,.564,-.302],[.041,.246,.795],trim,'twill',4)
  box(car,[i*.76,.766,-.33],[.023,.043,.746],[.42,.197,.147],'twill',4)
  box(car,[i*.743,.719,-.33],[.01,.008,.73],chrome,m=7)
  box(car,[i*.734,.618,-.03],[.02,.024,.074],chrome,m=7)
  if not cutaway or i>0:tube(car,[[i*.785,.802,-.51],[i*.683,1.29,-.62]],.046,trim,'twill')
 box(car,[0,.638,.59],[.805,.158,.163],trim,'twill',4)
 for i in (-1,1):
  box(car,[i*.697,.764,.729],[.133,.014,.029],[.083,.082,.075],'seat')
 box(car,[0,.781,.612],[.629,.024,.134],[.266,.172,.139],'hide',4)
 tube(car,[[-.595,.802,.59],[.555,.802,.59]],.005,[.538,.392,.311],res=6)
 box(car,[0,.752,.442],[.75,.027,.048],[.38,.22,.15],'twill')
 for i in range(8):box(car,[0,.675+i*.009,.422],[.12,.002,.005],chrome)
 seats=[]
 for x in [-.42,.42]:
  b=Batch();seat(b,x,.601,-.392,.23,.618,.073,21);seat(b,x,.289,-.04,.235,.14,.246)
  for i in (-1,1):tube(b,[[x+i*.087,.847,-.48],[x+i*.087,1.018,-.485]],.009,chrome,m=7)
  seat(b,x,1.012,-.495,.145,.18,.061,6);seats.append(b)
 a=np.linspace(0,2*pi,41);C=A([.42,.752,.205])
 wh=Batch()
 tube(wh,C+.192*A([np.cos(a),np.sin(a)*.91,np.sin(a)*.41]).T,.018,[.148,.124,.126],'hide',res=10,axis=[0,0,1])
 for dx,dy in [(.19,.012),(-.19,.012),(0,-.18)]:
  tube(wh,[C,C+[dx,dy,dy*.465]],[.033,.021],trim)
 ball(wh,C,[.086,.058,.049],trim,'twill')
 return car,*seats,wh
def coupe():
 b=Batch();setpiece(b,'part4/car_cut_uv');setpiece(b,'part4/car_door_w_uv')
 j,data=glb.read('media/part4/car_cut_uv.glb')
 a=j['meshes'][-1]['primitives'][0];attr=a['attributes']
 p=glb.accessor(j,data,attr['POSITION'])+[0,.014,0];f=glb.accessor(j,data,a['indices']);n=glb.accessor(j,data,attr['NORMAL'])
 b.add(p,n,p[:,[0,1]],f,[.199,.25,.29],'twill',13)
 for k in [-1,1]:
  box(b,[k*.746,.578,-2.215],[.17,.061,.021],[1,.116,.051],m=6)
  box(b,[k*.746,.594,-2.239],[.145,.015,.002],[1,.616,.243],m=6)
  box(b,[k*.656,.27,-2.29],[.073,.062,.065],[.26,.241,.21],m=7)
  box(b,[k*.658,.271,-2.356],[.065,.049,.003],[.082,.067,.087])
 box(b,[0,.576,-2.235],[.265,.098,.022],[.13,.097,.077])
 panel(b,[0,.573,-2.259],.247,.082,rot(0,180),'plate',m=10)
 for r in [1,1.125,1.26]:
  ball(b,[0,.021+.014/r,0],[r,.01,2.22*r],[.105*r,.086*r,.087*r],res=16)
 return b
def liner():
 b=Batch()
 for z in [.23,-.19,-.63,-1.05]:
  box(b,[0,1.251,z],[.79,.011,.012],[.305,.218,.175],'twill',4)
 box(b,[0,1.228,-.18],[.092,.027,.052],[.26,.201,.16],'twill')
 box(b,[0,1.199,-.186],[.07,.004,.038],[.64,.512,.331],'seat')
 for i in [-1,1]:
  box(b,[i*.738,1.232,-.33],[.06,.048,.85],[.302,.225,.182],'seat',4)
  tube(b,[[i*.683,.807,-1.186],[i*.682,1.262,-.926]],.078,[.228,.164,.158],'twill',4)
  tube(b,[[i*.716,.818,-.51],[i*.716,1.254,-.601]],.048,[.24,.167,.156],'twill',4)
 box(b,[0,.861,-1.321],[.71,.054,.12],[.261,.176,.141],'seat',4)
 for i in [-1,1]:
  ball(b,[i*.483,.911,-1.298],[.12,.026,.073],[.112,.096,.095],'seat',4)
 for i in range(6):box(b,[0,.875+.048*i,-1.64+.089*i],[.681,.0013,.002],[.39,.217,.139],m=4)
 return b
