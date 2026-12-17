from render import *
w=540
draw=build(w)
with subprocess.Popen(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-r','30','-i','-','-vcodec','libx264','-crf','16','-threads','3','-pix_fmt','yuv420p','-y','research/rough.mp4'],stdin=subprocess.PIPE) as pipe:
 for i in range(150):
  pipe.stdin.write(draw(i/30.).tobytes())
  if i%30==0:print(i,flush=True)
