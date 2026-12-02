import sys,subprocess,numpy as np,cv2
sys.path.insert(0,'/workspace/rea-video')
from rea_video.layers import _side
for p in sys.argv[1:]:
    im=cv2.imread(p) if not p.endswith('.mp4') else None
    if im is None:
        r=subprocess.run(['ffmpeg','-v','error','-ss','5.8','-i',p,'-frames:v','1','-vf','scale=480:-2','-f','image2pipe','-vcodec','png','-'],capture_output=True)
        im=cv2.imdecode(np.frombuffer(r.stdout,np.uint8),cv2.IMREAD_COLOR)
    s=_side(im); m=s['mask']; print('==',p,'cover',round(s['cover'],3))
    small=cv2.resize(m.astype(np.uint8),(28,16),interpolation=cv2.INTER_AREA)
    for row in small: print(''.join('#' if x>0.5 else ('+' if x>0.18 else ('.' if x>0.03 else ' ')) for x in row))
