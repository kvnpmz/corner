import play as p,sys,subprocess as sp
from PIL import Image
from pathlib import Path
out=Path('out/part12/comparisons')
p.setup(234,4);p.data()
def tile(w,f,ang,d,dy,up=0,field=39):
    H=p.curves[w][f,:3]
    b=p.Batch()
    p.person(b,w,f)
    if (w=="Q" and f<1003) or (w=="G" and f>=1003):p.instance(b,p.asset("glasses"),*p.specs(f,p.rows_at(f)))
    p.stage.ctx.enable(p.stage.gl.DEPTH_TEST)
    p.stage.direction=(-.62,.92,.79);p.stage.ambient=(.492,.437,.549);p.stage.keycolor=(.624,.467,.334);p.stage.warmth=.83
    aim=H+[0,dy,0]
    p.shadow.cast(b,aim)
    p.screen.start()
    p.camera(aim+p.rot(0,ang)@[0,up,d],aim,field)
    b.draw();pic=p.screen.read();b.release()
    return pic
if sys.argv[1]=='turn':
    with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s','1170x416','-pix_fmt','rgb24','-framerate','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','15',out/'turns.mp4'],stdin=sp.PIPE) as writer:
        for i in range(72):
            grid=Image.new("RGB",(1170,416))
            for j,(w,f) in enumerate(zip("YQDHB",[282,913,1133,215,223])):
                k=f
                grid.paste(tile(w,k,p.curves[w][k,7]+360*i/72,1.226,-.169,.014,51),(234*j,0))
            writer.stdin.write(grid.tobytes())
        writer.stdin.close();assert writer.wait()==0
else:
    for label,actors in [('cast',[(w,905 if w in 'MGXS' else 801) for w in p.cast]),("fit",list(zip("MGDYQHBDQ",[105,993,152,533,935,208,227,1136,1236])) )]:
        grid=Image.new('RGB',(234*5,416*len(actors)))
        for j,(w,f) in enumerate(actors):
            for i,ang in enumerate([0,44,90,153,220]):
                seat=p.curves[w][f,18]
                grid.paste(tile(w,f,p.curves[w][f,4]+ang,2.94-.3*seat,-.725+.213*seat,.113),(234*i,416*j))
        grid.save(out/(label+'.jpg'),quality=96)
