import sys, numpy as np
sys.path.insert(0,'shorts/scripts')
import picture_gate as pg
ref='/workspace/shorts/ref/fs-ytP2dzZs/video.mp4'
ov=pg.overlay_mask(ref_path=ref)
d=sys.argv[1]
rows={}
for tag,t in (('start',0.215),('mid',2.15),('end',4.085)):
    gen=pg.load_bgr('%s/%s.png'%(d,tag)); r=pg.ref_frame(ref,t); b=ov.boxes(t,r)
    dg=pg.descriptor(gen,b); dr=pg.descriptor(r,b)
    rows[tag]=dg
    print(tag,'gen',[round(x,4) for x in dg],'ref',[round(x,4) for x in dr])
for i,(a,c) in enumerate((('start','mid'),('mid','end'))):
    print('delta %s->%s'%(a,c),[round(rows[c][k]-rows[a][k],4) for k in range(3)])
