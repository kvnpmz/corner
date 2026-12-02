import sys,subprocess,numpy as np,cv2
sys.path.insert(0,'/workspace/rea-video')
from rea_video.layers import _side
v,t,p=sys.argv[1],float(sys.argv[2]),sys.argv[3]
r=subprocess.run(['ffmpeg','-v','error','-ss','%.3f'%t,'-i',v,'-frames:v','1','-vf','scale=480:-2','-f','image2pipe','-vcodec','png','-'],capture_output=True)
a=cv2.imdecode(np.frombuffer(r.stdout,np.uint8),cv2.IMREAD_COLOR)
b=cv2.imread(p); b=cv2.resize(b,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA)
sa,sb=_side(a),_side(b)
la,lb=sa['layout'],sb['layout']
print('diff (ref - mine), scaled x10')
d=(la-lb)*10
for row in d: print(' '.join('%+3d'%round(x) for x in row))
