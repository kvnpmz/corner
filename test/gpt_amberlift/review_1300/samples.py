import cv2,os,sys
from pathlib import Path
import numpy as np
p=Path(os.environ['OPT'])
old=Path('/workspace/films/ps2/corner/out/part12.mp4')
cv2.setNumThreads(1)
def strip(path,frames):
    result=[]
    c=cv2.VideoCapture(str(path),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1])
    for f in frames:
        c.set(cv2.CAP_PROP_POS_FRAMES,f)
        ok,img=c.read()
        assert ok, path
        result.append(cv2.resize(img,(234,416),interpolation=cv2.INTER_AREA))
    c.release()
    return np.hstack(result)
cv2.imwrite('samples.jpg',np.vstack([strip('fast/Cedar_Pass_7500.mp4',[8,62,128]),strip(p/'Cedar_Pass_60s_crowd12.mp4',[8,662,1778]),strip(old,[8,622,856])]),[cv2.IMWRITE_JPEG_QUALITY,93])
