import sys, subprocess
import numpy as np, cv2
sys.path.insert(0,'/workspace/rea-video')
from rea_video.layers import _side, WORK_W
from rea_video.features import DETAIL
def frame(v,t):
    r=subprocess.run(['ffmpeg','-v','error','-ss','%.3f'%t,'-i',v,'-frames:v','1','-vf','scale=%d:-2'%WORK_W,'-f','image2pipe','-vcodec','png','-'],capture_output=True)
    return cv2.imdecode(np.frombuffer(r.stdout,np.uint8),cv2.IMREAD_COLOR)
v=sys.argv[1]
for t in [float(x) for x in sys.argv[2:]]:
    img=frame(v,t); s=_side(img); h,w=img.shape[:2]
    print('=== t',t,'shape',img.shape,'cover',round(s['cover'],3),'centre',np.round(s.get('centre',[]),2),'spread',np.round(s.get('spread',[]),2))
    print('ground bgr',s['ground'].round(1),'colour',None if s['colour'] is None else s['colour'].round(1))
    m=s['mask']; small=cv2.resize(m.astype(np.uint8),(32,18),interpolation=cv2.INTER_AREA)
    for row in small:
        print(''.join('#' if x>0.5 else ('+' if x>0.18 else ('.' if x>0.02 else ' ')) for x in row))
