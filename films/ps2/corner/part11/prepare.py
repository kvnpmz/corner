from pathlib import Path as P
import json,os,sys,hashlib
from roster import registry
def inputs():
    engine=P(os.environ['CORNER_ENGINE']).relative_to(P.cwd())
    files=[P(x) for x in ('build_part11.sh','part11/run','part11/SCRIPT.md','part11/requirements.txt','part11/approved.json','audio/mix_part11.py','kit/glb.py','media/part4/car_cut_uv.glb','media/part4/car_door_w_uv.glb','out/part11/audition.json','out/part11/compare.json','out/part11/ensemble.json')]
    files+=list(P('part11').glob('*.py'))
    for place in [engine,'part11/characters','part11/reference','part11/runtime','part5/lib','media/cast_sh2','media/tex/p4','media/part5/textures','out/part11/checker/tools']:
        files.extend(p for p in P(place).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ['.pyc','.pyo'])
    files.extend(P(e['path']) for e in json.load(open('out/part11/audition.json')))
    return sorted(set(files))
def engine_files():
    d=P(os.environ['CORNER_ENGINE'])
    return {str(p.relative_to(d)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(d.rglob('*')) if p.is_file()}
if __name__=='__main__':
    files=inputs()
    for p in files:
        assert p.is_file() and not p.is_symlink(),p
    import play as p,check,encode,snapshot,scipy,moderngl,glcontext, PIL
    import importlib.metadata as meta
    from sound import dump
    paths={}
    for file in P(os.environ['CORNER_ENGINE']).glob("*.py"):
        m=__import__(file.stem)
        assert P(m.__file__).resolve()==file.resolve()
        assert 'engine.'+file.stem not in sys.modules
        paths[file.stem]=m.__file__
    assert P(p.glb.__file__).resolve()==P('kit/glb.py').resolve()
    p.setup(180,0);p.data();p.log()
    versions={k:meta.version(k) for k in ['numpy','scipy','pillow','hypothesis','moderngl','glcontext']}
    dump('out/part11/verification/host.json',dict(python=sys.version,renderer=p.stage.ctx.info['GL_RENDERER'],opengl=p.stage.ctx.info['GL_VERSION'],packages=versions,modules=paths,rig=p.glb.__file__,files=len(files)))
    print(versions, len(files),'inputs')
