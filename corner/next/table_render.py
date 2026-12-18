"""Render the complete cut directly from animated 3D meshes, with the tested build preset."""
from pathlib import Path
import time,sys,shutil
import play,presets,sound
from readings import HERE
def hashes(root):
    return {str(p.relative_to(root)):sound.digest(p) for p in sorted(root.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}
def render(mode):
    play.data()
    draft=mode=='workprint'
    w,aa=(360,0) if draft else (720,4)
    dst=HERE/'work/early/night' if draft else HERE/'work/look' if mode=='look' else HERE/'checks'
    dst.mkdir(parents=True,exist_ok=True)
    file=dst/'workprint.mp4' if draft else dst/'night.mp4' if mode=='look' else HERE/'candidate.mp4'
    engine=hashes(play.ENGINE)
    if draft:
        root=dst/'inputs'
        root.mkdir()
        for p in HERE.iterdir():
            if p.is_file():shutil.copy2(p,root)
        for tag in ('characters','media','audio'):shutil.copytree(HERE/tag,root/tag)
        sound.dump(root/'engine.json',engine)
    t=time.monotonic()
    scope=play.setup(w,aa)
    presets.encode(play.render,file,w,0,play.N,HERE/'audio/mix.wav',mode=mode)
    assert hashes(play.ENGINE)==engine
    if mode=='candidate':presets.delivery(file)
    sound.dump(dst/'candidate-engine.json',engine)
    sound.dump(dst/'render.json',dict(movie=sound.digest(file),width=w,internalWidth=w,height=w*16//9,
       frames=play.N,msaa=aa,mode=mode,preset=presets.preset(mode),gpu=scope.ctx.info['GL_RENDERER'],
       mapTaps=scope.taps,seconds=time.monotonic()-t,engine=engine,audio=sound.digest(HERE/'audio/mix.wav')))
    print('PASS',mode,file,play.N)
if __name__=='__main__':render(sys.argv[1])
