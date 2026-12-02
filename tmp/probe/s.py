import sys,subprocess,numpy as np,cv2
sys.path.insert(0,'/workspace/rea-video')
from rea_video.layers import _side,_score
v,imgp,t=sys.argv[1],sys.argv[2],float(sys.argv[3])
k=np.ones((5,5),np.uint8)
r=subprocess.run(['ffmpeg','-v','error','-ss','%.3f'%t,'-i',v,'-frames:v','1','-vf','scale=480:-2','-f','image2pipe','-vcodec','png','-'],capture_output=True)
a=cv2.imdecode(np.frombuffer(r.stdout,np.uint8),cv2.IMREAD_COLOR)
b=cv2.imread(imgp)
b=cv2.resize(b,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA)
s=_score(_side(a),_side(b),k); print(imgp,'ref t',t,s)
