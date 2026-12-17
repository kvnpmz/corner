"""A small fake episode inside a test project: wiring, scripts, engine and candidate.

Nothing here resembles film content; the files only exercise the corner CLI's
verify, release preflight, explain, status --brief and fork paths.
"""

import hashlib
import json
import os
import shutil
from pathlib import Path

from common import FIXTURES, VENV_PY

RUN = f'''#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
exec {VENV_PY} -B "$@"
'''

RELEASE_TOML = '''[verify]
checker = "tools/video_check.py"
checker_shared = ""

[[verify.reviews]]
name = "gates"
script = "part{n}/gates.py"
command = ["sh", "part{n}/run", "part{n}/gates.py"]
required = false

[[verify.reviews]]
name = "opening"
script = "part{n}/opening.py"
command = ["sh", "part{n}/run", "part{n}/opening.py", "{master}"]
required = true
'''

SCRIPTS = {
    'test_preflight.py': "print('PASS preflight')\n",
    'smoke.py': "print('smoke ok')\n",
    'test_extra.py': ("from pathlib import Path\n"
                      "Path('out/part{n}/extra-ran').write_text('yes')\n"
                      "print('extra ok')\n"),
    'opening.py': ("import sys\nfrom pathlib import Path\n"
                   "assert Path(sys.argv[1]).is_file(), sys.argv[1]\n"
                   "print('opening ok')\n"),
}

ENGINE = {
    'check.py': ("import sys\nfrom pathlib import Path\n"
                 "assert sys.argv[1].startswith('part') and Path(sys.argv[2]).is_file()\n"
                 "print('PASS engine check')\n"),
    'rig.py': "SPINE = 3\n",
    'motion/ease.py': "def ease(t):\n    return t * t\n",
}

FAILING_SMOKE = '''def check():
    assert 1 + 1 == 3, "synthetic smoke failure"


check()
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def engine_hashes(root):
    engine = Path(root) / 'engine'
    out = {}
    for path in sorted(engine.rglob('*')):
        if path.is_file():
            out[path.relative_to(engine).as_posix()] = sha(path)
    return out


def make_episode(root, n=14, candidate=True, draft=True):
    """Create part{n}/ wiring and scripts, engine/, and (optionally) a candidate."""
    root = Path(root)
    part = root / f'part{n}'
    part.mkdir(parents=True, exist_ok=True)
    (root / 'out' / f'part{n}').mkdir(parents=True, exist_ok=True)
    wrapper = root / f'build_part{n}.sh'
    shutil.copy(FIXTURES / 'fake_build.sh', wrapper)
    run = part / 'run'
    run.write_text(RUN)
    run.chmod(0o755)
    (part / 'release.toml').write_text(RELEASE_TOML)
    for name, text in SCRIPTS.items():
        (part / name).write_text(text.replace('{n}', str(n)))
    tools = root / 'tools'
    tools.mkdir(exist_ok=True)
    shutil.copy(FIXTURES / 'fake_video_check.py', tools / 'video_check.py')
    for rel, text in ENGINE.items():
        path = root / 'engine' / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    if candidate:
        make_candidate(root, n, draft=draft)
    return part


def make_candidate(root, n=14, payload=b'fake candidate', draft=True):
    root = Path(root)
    out = root / 'out' / f'part{n}'
    (out / 'verification').mkdir(parents=True, exist_ok=True)
    video = out / 'candidate.mp4'
    video.write_bytes(payload + str(n).encode())
    digest = sha(video)
    (out / 'candidate.sha256').write_text(f'{digest}  out/part{n}/candidate.mp4\n')
    (out / 'verification' / 'candidate-engine.json').write_text(
        json.dumps(engine_hashes(root), indent=1, sort_keys=True))
    if draft:
        (out / 'verification' / 'guide-draft.md').write_text('draft\n')
    return digest


def add_bytecode(root, record=True, n=14):
    """Simulate a python run without -B: bytecode in engine/ (and the engine record)."""
    root = Path(root)
    cache = root / 'engine' / '__pycache__'
    cache.mkdir(exist_ok=True)
    names = ['rig.cpython-314.pyc', 'check.cpython-314.pyc']
    for name in names:
        (cache / name).write_bytes(b'\x00bytecode')
    if record:
        path = root / 'out' / f'part{n}' / 'verification' / 'candidate-engine.json'
        data = json.loads(path.read_text())
        for name in names:
            data[f'__pycache__/{name}'] = sha(cache / name)
        path.write_text(json.dumps(data, indent=1, sort_keys=True))
    return [cache / name for name in names]


def mark_released(root, n, digest):
    """A finished release: master, delivery and every release step recorded ok."""
    root = Path(root)
    out = root / 'out' / f'part{n}'
    (out / 'delivery').mkdir(parents=True, exist_ok=True)
    (out / 'release').mkdir(parents=True, exist_ok=True)
    master = root / 'out' / f'part{n}.mp4'
    shutil.copy(out / 'candidate.mp4', master)
    steps = {name: {'status': 'ok'} for name in
             ('approve', 'promote', 'verify', 'guides', 'pack', 'rebuild', 'deliver')}
    steps['approve']['approved_sha256'] = digest
    (out / 'release' / 'state.json').write_text(json.dumps({'steps': steps}))
    return master


def write_script(path, text, mode=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    if mode is not None:
        os.chmod(path, mode)
    return path
