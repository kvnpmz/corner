"""Opt-in short scene edit exercise. Requires the disposable four_stars.py short fixture."""
import json
import os
from pathlib import Path
import subprocess
import tomllib

root = Path.cwd()
ep = root / 'next'
cfg = tomllib.loads(Path(os.environ['CORNER_CONFIG']).read_text())
assert root.is_relative_to('/tmp') and Path(cfg['project']['root']).resolve() == root
assert all(Path(cfg['limits'][f'{d}_dir']).resolve().is_relative_to(root.parent)
           for d in ('lock','cache','log'))
assert ep.resolve() == ep and not any(p.is_symlink() for p in ep.rglob('*'))
fixtures = Path(__file__).resolve().parent
scene = json.loads((fixtures/'fixtures/short.json').read_text())
assert json.loads((ep/'cues.json').read_text()) == scene
assert not (ep/'checks/release').exists()
movies = []
for mode in ('before','answer','camera'):
    if mode == 'answer':
        scene['actions'][5]['strength'] = 1.25
    if mode == 'camera':
        scene['cameras']['second'][0] = .18
    if mode != 'before':
        (ep/'cues.json').write_text(json.dumps(scene, indent=1))
        refusal = subprocess.run(['corner','build','917','candidate'], capture_output=True, text=True)
        assert refusal.returncode == 1 and 'stale' in refusal.stdout
    subprocess.run(['corner','direct','917','preview','answer'], check=True)
    movie = (ep/'work/detail/answer.mp4').read_bytes()
    assert movie and movie not in movies
    movies.append(movie)
    subprocess.run(['sh','next/run',fixtures/'picture_delta.py',mode], check=True)
