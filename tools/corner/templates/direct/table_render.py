"""Render the complete cut directly from animated 3D meshes, with the tested build preset."""
from pathlib import Path
import time,sys,shutil
import play,presets,sound,directed,movie
from play import HERE
def hashes(root):
    return {str(p.relative_to(root)):sound.digest(p) for p in sorted(root.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}
def render(mode):
    directed.prepared()
    source=directed.binding()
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
        for tag in ('characters','media','audio'):
            if (HERE/tag).is_dir():
                shutil.copytree(HERE/tag,root/tag)
        for name in directed.inputs():
            path = Path(name)
            target = root/path.relative_to('next') if path.is_relative_to('next') else root/'external'/path
            target.parent.mkdir(parents=True,exist_ok=True)
            if not target.exists():
                shutil.copy2(path,target)
        shutil.copytree(play.ENGINE,root/'engine')
        sound.dump(root/'engine.json',engine)
    t=time.monotonic()
    scope,pipeline=movie.encode(play,file,w,aa,0,play.N,HERE/'audio/mix.wav',mode=mode)
    assert hashes(play.ENGINE)==engine
    directed.prepared()
    assert directed.binding()==source
    if mode=='candidate':presets.delivery(file)
    sound.dump(dst/'candidate-engine.json',engine)
    sound.dump(dst/'render.json',dict(movie=sound.digest(file),width=w,internalWidth=w,height=w*16//9,
       direction=source["direction"],frames=play.N,msaa=aa,mode=mode,preset=presets.preset(mode),gpu=scope.ctx.info['GL_RENDERER'],
       mapTaps=scope.taps,seconds=time.monotonic()-t,engine=engine,audio=sound.digest(HERE/'audio/mix.wav'),pipeline=pipeline))
    print('PASS',mode,file,play.N)
if __name__=='__main__':render(sys.argv[1])
