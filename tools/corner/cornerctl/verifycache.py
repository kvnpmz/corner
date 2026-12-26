"""Development-only reuse. Undeclared checks always run, as do release checks."""

from .config import Layout

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

from .config import TOOL_ROOT
from .util import sha256_file

SHARED_CHECKER = TOOL_ROOT.parent / 'video_check.py'


def native_probe(step, cfg, n):
    """Isolate probe caches before the checker launches its worker via the episode runner."""
    if step['group'] != 'standard' or step['name'] not in ('video-normal', 'video-deep'):
        return None
    checker = str(SHARED_CHECKER)
    part = f'episodes/part{n}'
    argv = step['argv']
    expected = ['sh', part + '/run', checker, part, '--root', '.', '--force']
    if step['name'] == 'video-deep':
        expected.append('--deep')
    if (cfg['project']['checker'] != checker or not SHARED_CHECKER.is_file()
            or argv != expected or step['blocked'] or step['skip']):
        return None
    return [cfg['project']['venv_python'], '-B', *[a for a in argv[2:] if a != '--force']]


def _hash(data):
    raw = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(raw).hexdigest()


def _files(root, names):
    """Hash each explicitly named file or whole tree. Missing and linked inputs fail closed."""
    files = {}

    def add(path):
        if path.is_symlink():
            raise ValueError('linked input')
        if path.is_dir():
            files[str(path.relative_to(root)) + '/'] = None
            for child in path.iterdir():
                if path == Layout(root).next and (child.name in ('checks', 'work', 'versions')
                                               or child.name.startswith('candidate.')):
                    continue
                if child.name != '__pycache__':
                    add(child)
        elif path.is_file():
            files[str(path.relative_to(root))] = sha256_file(path)
        else:
            raise ValueError('missing or non-regular input')

    for name in names:
        path = root / name
        if not name or Path(name).is_absolute() or '..' in path.parts or path.resolve() != path or path == root:
            raise ValueError('unsafe path')
        add(path)
    return _hash(files)


def _gpu(python, env):
    code = ('import moderngl as m; c=m.create_standalone_context(backend="egl"); '
            'print([c.info[k] for k in ("GL_VENDOR","GL_RENDERER","GL_VERSION")]); c.release()')
    return subprocess.check_output([python, '-B', '-c', code], env=env, text=True,
                                   stderr=subprocess.DEVNULL, timeout=10).strip()


class Reuse:
    """One last good result per explicit test. Never import the episode in the CLI."""

    def __init__(self, cfg, root, n, env):
        self.root, self.n, self.env = root, n, env
        self.part = Layout(root).relative
        self.python = cfg['project']['venv_python']
        self.folder = Path(cfg['limits']['cache_dir']) / 'verify' / _hash([str(root), n])
        self.rules = {}
        self.gpu = None
        self.warning = None
        self.policy = root / self.part / 'verify-inputs.toml'
        if self.policy.is_file() and not self.policy.is_symlink():
            try:
                self.policy_sha = sha256_file(self.policy)
                checks = tomllib.loads(self.policy.read_text())['checks']
                if not isinstance(checks, dict):
                    raise ValueError()
                self.rules = checks
            except (OSError, KeyError, ValueError):
                self.warning = 'invalid verify-inputs.toml, running custom checks fresh'

    def _receipt(self, step):
        return self.folder / (_hash([step['group'], step['name']]) + '.json')

    def invalidate(self, step):
        self._receipt(step).unlink(missing_ok=True)

    def invalidate_native(self, step):
        """Drop a prior pass before a forced run or after a failed worker."""
        folder = self.folder / step['name'] / 'video-check'
        for path in folder.glob(f'*/{self.part}/pass.json'):
            if path.resolve() == path:
                path.unlink(missing_ok=True)

    def inputs(self, step, *, preview=False):
        name = step['group'] + '/' + step['name']
        if (name not in self.rules or step['group'] == 'release' or step['blocked']
                or step['skip'] or step['kind'] != 'command' or step['name'].startswith(('video-', 'review-', 'direction-'))
                or any('candidate.mp4' in a for a in step['argv'])):
            return None
        try:
            rule = self.rules[name]
            if (not isinstance(rule, dict) or set(rule) != {'inputs', 'outputs', 'gpu'}
                    or type(rule['gpu']) is not bool or not rule['inputs']
                    or any(not isinstance(rule[k], list) or not all(isinstance(s, str) for s in rule[k])
                           for k in ('inputs', 'outputs'))
                    or sha256_file(self.policy) != self.policy_sha):
                return None
            if rule['gpu'] and self.gpu is None:
                if preview:
                    return None
                self.gpu = _gpu(self.python, self.env)
            paths = [s.replace('{n}', str(self.n)) for s in rule['inputs']]
            paths.extend([self.part, 'engine'])
            receipt = self.root / self.part / 'direction.json'
            if receipt.is_file():
                sources = json.loads(receipt.read_bytes())['inputs']
                if not isinstance(sources, dict):
                    return None
                paths.extend(sources)
            # Admission and optional parallelism don't change what this step proves.
            semantic = {k: v for k, v in self.env.items() if k not in (
                'CORNER_MESH_WORKERS', 'CORNER_TRANSCRIBE_SLOTS', 'CORNER_QUEUE_TIMEOUT', 'CORNER_LOCK_DIR')}
            key = _hash([1, str(self.root), name, step['argv'], step['prefix'], semantic,
                         self.gpu if rule['gpu'] else None, sys.version, sha256_file(Path(self.python)),
                         _files(self.root, paths)])
            return key
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.SubprocessError):
            return None

    def _outputs(self, step):
        rule = self.rules[step['group'] + '/' + step['name']]
        names = [s.replace('{n}', str(self.n)) for s in rule['outputs']]
        return _files(self.root, names)

    def hit(self, step, key):
        if key:
            try:
                record = json.loads(self._receipt(step).read_text())
                if (isinstance(record, dict) and record.get('key') == key
                        and record.get('outputs') == self._outputs(step)
                        and record.get('status') == 'pass'):
                    return True
            except (OSError, ValueError, RuntimeError):
                pass
        return False

    def save(self, step, key):
        if not key or key != self.inputs(step):
            return
        try:
            record = {'key': key, 'outputs': self._outputs(step), 'status': 'pass'}
            self.folder.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile('w', dir=self.folder, delete=False) as f:
                json.dump(record, f)
            os.replace(f.name, self._receipt(step))
        except (OSError, ValueError, RuntimeError):
            return
