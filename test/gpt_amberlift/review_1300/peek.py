from pathlib import Path
import sys, cv2 as cv
cv.setNumThreads(1)
out=Path('frames');out.mkdir(exist_ok=True)
for nm,f in [('old','review'),('new','cedar_pilot')]:
  c=cv.VideoCapture('old/out/part12/'+f+'.mp4',cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
  for t in map(int,sys.argv[1:]):
    c.set(cv.CAP_PROP_POS_FRAMES,t)
    ok,im=c.read()
    assert ok
    cv.imwrite(str(out/f'{nm}_{t}.jpg'),im,[cv.IMWRITE_JPEG_QUALITY,96])
