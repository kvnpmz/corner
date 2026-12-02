import sys,subprocess,numpy as np,cv2
v=sys.argv[1]
for t in [float(x) for x in sys.argv[2:]]:
    r=subprocess.run(['ffmpeg','-v','error','-ss','%.3f'%t,'-i',v,'-frames:v','1','-vf','scale=240:-2','-f','image2pipe','-vcodec','png','-'],capture_output=True)
    im=cv2.imdecode(np.frombuffer(r.stdout,np.uint8),cv2.IMREAD_COLOR)
    # quantized top colors
    q=(im//24*24).reshape(-1,3)
    vals,counts=np.unique(q,axis=0,return_counts=True)
    idx=np.argsort(-counts)[:8]
    print('t',t,'mean',im.reshape(-1,3).mean(0).round(1))
    for i in idx: print('  ',vals[i][::-1],round(counts[i]/len(q)*100,1),'%')
