import sys,subprocess,numpy as np,cv2
sys.path.insert(0,'/workspace/rea-video')
from rea_video.layers import _side
v=sys.argv[1]
def frame(t):
    r=subprocess.run(['ffmpeg','-v','error','-ss','%.3f'%t,'-i',v,'-frames:v','1','-vf','scale=480:-2','-f','image2pipe','-vcodec','png','-'],capture_output=True)
    return cv2.imdecode(np.frombuffer(r.stdout,np.uint8),cv2.IMREAD_COLOR)
ts=[float(x) for x in sys.argv[2:]]
for t in ts:
    im=frame(t); s=_side(im); m=s['mask']
    print('=== t %.2f cover %.3f centre %s'%(t,s['cover'],np.round(s.get('centre',[0,0]),2)))
    small=cv2.resize(m.astype(np.uint8),(28,16),interpolation=cv2.INTER_AREA)
    for row in small:
        print(''.join('#' if x>0.5 else ('+' if x>0.18 else ('.' if x>0.03 else ' ')) for x in row))
