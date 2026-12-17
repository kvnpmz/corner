from scene import *
for t in np.arange(0.,2.3,.1):
 a=action(t)
 w=a['cup']+a['cr']@[-.123,.053,-.032]
 shoulder=A([-.188,.307+a['lift'],.034+a['lean']])
 b=A([-.54,-1.,.38])
 axis=norm(w-shoulder);pole=norm(b-axis*(axis@b))
 d=np.linalg.norm(w-shoulder);along=(.314**2-.279**2+d*d)/(2*d)
 e=shoulder+axis*along+pole*np.sqrt(max(0,.314**2-along**2))
 print('%.1f'%t,np.round(e*1000),np.round(w*1000))
