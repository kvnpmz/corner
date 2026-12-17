import play as p,sys,subprocess as sp
from PIL import Image
from pathlib import Path
out=Path('out/part11/comparisons')
p.setup(234,4);p.data()
def tile(w,f,ang,d,dy,up=0,field=39):
    H=p.curves[w][f,:3]
    b=p.Batch()
    p.person(b,w,f)
    p.props(b,f,p.rows_at(f),w)
    p.stage.ctx.enable(p.stage.gl.DEPTH_TEST)
    p.stage.direction=(.87,.648,.76);p.stage.ambient=(.506,.489,.5);p.stage.keycolor=(.544,.484,.401)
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
            for j,(w,f) in enumerate(zip("MGDXS",[p.m-19,p.w0-26,p.z-40,p.l-20,p.s-20])):
                k=f+i
                grid.paste(tile(w,k,p.curves[w][k,7]-77+154*i/71,.762,-.024,.024,35),(234*j,0))
            writer.stdin.write(grid.tobytes())
        writer.stdin.close();assert writer.wait()==0
else:
    for label,actors in [('cast',[(w,905 if w in 'MGXS' else 801) for w in p.cast]),('fit',list(zip('MGDBGXSXGWMG',[p.c+16,p.why,p.z+12,p.z+12,p.touch,p.load,p.s+7,p.l+10,p.rest,51,p.m+11,p.w0+7])))]:
        grid=Image.new('RGB',(234*5,416*len(actors)))
        for j,(w,f) in enumerate(actors):
            for i,ang in enumerate([0,44,90,153,220]):
                seat=p.curves[w][f,18]
                grid.paste(tile(w,f,p.curves[w][f,4]+ang,2.94-.3*seat,-.725+.213*seat,.113),(234*i,416*j))
        grid.save(out/(label+'.jpg'),quality=96)
