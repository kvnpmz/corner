from play import *
out=sys.argv[1];w=int(sys.argv[2]);aa=int(sys.argv[3]);begin=int(sys.argv[4]) if len(sys.argv)>4 else 0;end=int(sys.argv[5]) if len(sys.argv)>5 else B['frames']
setup(w,aa)
start=time.time();path=out+'.partial.mp4'
cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{w*16//9}','-framerate','30','-i','-','-ss',str(begin/30),'-i','audio/part5/mix.wav','-t',str((end-begin)/30),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-preset','fast','-crf','15','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',path]
p=sp.Popen(cmd,stdin=sp.PIPE)
for f in range(begin,end):
 im=render(f)
 p.stdin.write(im.tobytes())
 if (f-begin)%100==0:print(f,time.time()-start,flush=True)
p.stdin.close()
if p.wait():raise RuntimeError('encoder')
assert int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',path]))==end-begin
if begin==0 and end==B['frames']:
 with open('part5/cameras.json','w') as dst:json.dump(dict(columns='shot x y z aimX aimY aimZ vFov',frames=cameraLog),dst)
os.replace(path,out)
