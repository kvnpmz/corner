"""Identical inputs and frame order in fresh live, frozen and restored processes."""
from pathlib import Path
import os, sys, json, hashlib, importlib, importlib.metadata
root = Path.cwd()
base = Path('out/part10/verification')
live = sys.argv[1] == 'live'
target = root / ('engine' if live else 'part10/frozen/engine')
assert Path(os.environ['CORNER_ENGINE']) == target
if not live:
    def guard(event,args):
        if event == 'open' and isinstance(args[0],(str,bytes)):
            p = Path(os.fsdecode(args[0])).absolute()
            if p.is_relative_to(root/'engine') or p.is_relative_to(root/'part9'):
                raise PermissionError(p)
    sys.addaudithook(guard)
    assert str(root/'engine') not in sys.path
from prepare import engine_files
import play as p
from preflight import clock
assert engine_files() == json.loads((base/'candidate-engine.json').read_text())
p.setup(720,4)
p.data()
clock(p)
paths = {}
for src in sorted(target.glob('*.py')):
    m = importlib.import_module(src.stem)
    assert Path(m.__file__).resolve() == src
    assert 'engine.'+src.stem not in sys.modules
    paths[src.stem] = str(src.relative_to(root))
for name in 'hypothesis numpy PIL scipy sortedcontainers moderngl glcontext glb'.split():
    m = importlib.import_module(name)
    path = Path(m.__file__).resolve().relative_to(root)
    assert str(path).startswith(('part10/runtime/','part5/lib/','kit/glb.py')),path
    paths[name] = str(path)
for requirement in Path('part10/requirements.txt').read_text().splitlines():
    name,value = requirement.split('==')
    assert importlib.metadata.version(name)==value
proof = dict(paths=paths, renderer=p.stage.ctx.info['GL_RENDERER'], msaa=4, width=720,
             frames=[1502,0,1,39,246,438,725,824,925,952,1007,1086,1219,1352,1522,1608,1701],
             rgb={},blocked_legacy_imports=not live)
for f in proof['frames']:
    image = p.render(f)
    assert image.mode=='RGB' and image.size==(720,1280)
    proof['rgb'][str(f)] = hashlib.sha256(image.tobytes()).hexdigest()
dest = base/'release'/('live.json' if live else 'frozen.json')
if not live:
    before=json.loads((base/'release/live.json').read_text())
    for k in ('frames','rgb','renderer','msaa','width'):
        assert proof[k]==before[k],k
dest.write_text(json.dumps(proof,indent=2)+'\n')
print('PASS',target,len(proof['frames']),'full-size raw frame hashes, camera and animation, dependencies')
