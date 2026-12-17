"""Live moving proofs. Simultaneous front, profile and overhead, same contacts and frame numbers."""
import play as p
from play import *
from subprocess import Popen,PIPE
from PIL import ImageDraw
mode=sys.argv[1]
setup(162,0);data()
def draw(f,pts):
    im=Image.new('RGB',(486,288))
    for i,(pos,target,width) in enumerate(pts):
        pos=A(pos);target=A(target)
        v=np.degrees(2*np.arctan(width/.5625/2/np.linalg.norm(pos-target)))
        if mode=="fit":p.lenses[f]=(pos,target,v)
        im.paste(render(f,(pos,target,v) if mode=="turn" else None),(i*162,0))
    ImageDraw.Draw(im).text((4,3),str(f),stroke_width=2,stroke_fill='black',fill='white')
    return im
def test(f):
    if f<100:T=A([0,1.22,0]);width=2.74
    elif f<1100:T=A([0,1.21,0]);width=3.32
    elif f<1500:T=A([0,1.34,-.451]);width=1.83
    else:T=A([-.12,1.374,1.956]);width=1.05
    return draw(f,[(T+width*A(v),T,width) for v in [[0,.39,1.67],[1.67,.32,.013],[0,1.68,.14]]])
def fit(f):
    w={560:'Y',1702:'Q',91:'G',615:'M'}[f]
    r=rows_at(f)[w]
    T=eye(r)-[0,.109,0];R=rot(*r[6:9])
    return draw(f,[(T+R@rot(0,u)@[0,.11,.81],T,.454)for u in (-41,0,41)])
out=Path('out/part13/comparisons')
if mode=='turn':
    p.world=Batch()
    movie=out/'turn.mp4'
    frames=[*range(0,61,3),*range(864,998,4),*range(1310,1482,3),*range(1550,1650,3)]
    with Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','486x288','-framerate','10','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',movie],stdin=PIPE) as enc:
        for f in frames:enc.stdin.write(test(f).tobytes())
        enc.stdin.close();assert enc.wait()==0
    dump(out/'turn.json',frames)
else:
    im=Image.new('RGB',(486,1152))
    for i,f in enumerate([615,91,560,1702]):im.paste(fit(f),(0,i*288))
    im.save(out/'fit.png')
print('PASS',mode)
