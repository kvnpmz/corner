import sys,subprocess,numpy as np,cv2
sys.path.insert(0,'/workspace/rea-video')
from rea_video.layers import _side
v=sys.argv[1]
for t in [float(x) for x in sys.argv[2:]]:
    r=subprocess.run(['ffmpeg','-v','error','-ss','%.3f'%t,'-i',v,'-frames:v','1','-vf','scale=480:-2','-f','image2pipe','-vcodec','png','-'],capture_output=True)
    im=cv2.imdecode(np.frombuffer(r.stdout,np.uint8),cv2.IMREAD_COLOR)
    s=_side(im); m=s['mask'].astype(np.uint8)
    n,lab,stats,cen=cv2.connectedComponentsWithStats(m,8)
    areas=sorted(stats[1:,4])[::-1][:6]
    print('t %.2f cover %.3f pieces %d top %s'%(t,s['cover'],n-1,areas))
