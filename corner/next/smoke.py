import play,sys
from pathlib import Path
from readings import V,sound
import numpy as np
play.data()
cam=play.setup(180,0)
a=np.asarray(play.render(0)); play.render(801); b=np.asarray(play.render(0))
assert np.array_equal(a,b)
paths={k:str(Path(m.__file__).resolve()) for k,m in list(sys.modules.items()) if getattr(m,'__file__',None) and Path(m.__file__).resolve().is_relative_to(play.ENGINE)}
assert 'look' in paths and 'model' in paths and 'registry' in paths
assert len(paths)==len(set(paths.values()))
assert not any('/archive/corner/' in getattr(m,'__file__','') for m in list(sys.modules.values()) if getattr(m,'__file__',None))
sound.dump(V/'live-imports.json',dict(paths=paths,gpu=cam.ctx.info['GL_RENDERER']))
print('PASS live engine, random access',cam.ctx.info['GL_RENDERER'])
