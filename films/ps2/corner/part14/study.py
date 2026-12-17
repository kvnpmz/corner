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
    if f<197:T=A([0,1.016,.51]);width=1.75
    elif f<266:T=A([2.56,1.,walk('M',f)[0]]);width=1.67
    elif f<488:T=A([0,1.23,.274]);width=1.43
    else:T=A([.08,.984,.19]);width=1.83
    return draw(f,[(T+width*A(v),T,width) for v in [[0,.23,1.257],[1.26,.14,.013],[0,1.32,.063]]])
def fit(f):
    w={897:'H',986:'T',374:'G',573:'M'}[f]
    r=rows_at(f)[w]
    T=eye(r)-[0,.111,0];R=rot(*r[6:9])
    return draw(f,[(T+R@rot(0,u)@[0,.11,.81],T,.46)for u in (-41,0,41)])
out=Path('out/part14/comparisons')
if mode=='turn':
    p.world=(Batch(),Batch(),p.world[2],p.world[3])
    movie=out/'turn.mp4'
    frames=[f for a,z in [(0,61),(196,266),(415,488),(846,890),(972,1009),(1107,1165),(1261,1330),(1330,1441),(1555,1608),(1658,1772)] for f in range(a,z,3)]
    with Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','486x288','-framerate','10','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',movie],stdin=PIPE) as enc:
        for f in frames:enc.stdin.write(test(f).tobytes())
        enc.stdin.close();assert enc.wait()==0
    dump(out/'turn.json',frames)
else:
    im=Image.new('RGB',(486,1152))
    for i,f in enumerate([573,374,897,986]):im.paste(fit(f),(0,i*288))
    im.save(out/'fit.png')
print('PASS',mode)
