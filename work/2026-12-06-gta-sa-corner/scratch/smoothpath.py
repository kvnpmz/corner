import sys,math
sys.path.insert(0,'kit')
import blocking as B
cands={
'A(6pts)':[(-9.2,68.2,0.16),(-7.3,68.7,0.16),(-5.4,69.75,0.16),(-4.95,70.25,0.0),(-4.6,70.95,0.0),(-4.52,71.55,0.0),(-3.8,71.62,0.0),(-3.0,71.62,0.0),(-2.35,71.55,0.0)],
'B(4pts)':[(-9.2,68.25,0.16),(-6.6,69.3,0.16),(-4.95,70.3,0.0),(-4.57,71.1,0.0),(-3.9,71.6,0.0),(-2.35,71.55,0.0)],
'C(5pts)':[(-9.2,68.2,0.16),(-7.0,69.1,0.16),(-5.05,70.15,0.0),(-4.6,70.9,0.0),(-3.6,71.55,0.0),(-2.35,71.55,0.0)],
}
for k,path in cands.items():
  P=B.spline(path,40);L=B.path_len(P)
  cum=[0]
  for a,b in zip(P,P[1:]):cum.append(cum[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
  br=[]
  for i in range(2,len(P)-2):
    br.append((cum[i],math.degrees(math.atan2(P[i+2][0]-P[i-2][0],-(P[i+2][1]-P[i-2][1])))))
  un=[br[0][1]]
  for c,b in br[1:]:
    p=un[-1];un.append(p+(b-p+180)%360-180)
  rates=[abs((un[i+1]-un[i])/(br[i+1][0]-br[i][0])) for i in range(len(un)-1) if br[i+1][0]>br[i][0]]
  print(k,'len',round(L,2),'max deg/m',round(max(rates),0),'turn',round(un[-1]-un[0]),'start/end',round(un[0]),round(un[-1]))
