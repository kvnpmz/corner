"""Shared test helpers: temporary project, config, CLI runner."""

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
CORNER = TOOLS / 'corner'
FIXTURES = TOOLS / 'tests' / 'fixtures'
VENV_PY = '/workspace/venv/bin/python3'


sys.path.insert(0,str(TOOLS))
from cornerctl import contracts
from contextlib import contextmanager, chdir
from unittest.mock import patch


def stamped(root,n):
    base=contracts.slot(root,n)
    base.mkdir(exist_ok=True,parents=True)
    for name,_,executable in contracts.template_rows():
        p=base/name
        p.write_bytes(contracts.install(name,n))
        p.chmod(0o755 if executable else 0o644)
    (base/'EPISODE.md').write_text(f'# Part {n}\n')
    (base/'contract.toml').write_text(''.join(f'{k} = {json.dumps(v)}\n'
                                    for k,v in contracts.identity(n).items()))
    contracts.validate(root,n)
    return base


def prior(root,n):
    """Tiny stamped release record. Never call approval or promotion."""
    from measurements import evidence
    import hashlib
    base=root.parent/'archive/corner'/f'part{n}'
    base.mkdir(exist_ok=True,parents=True)
    for name in ('release.toml','storage.py','build.sh','run','verify-inputs.toml'):
        (base/name).write_bytes(contracts.install(name,n))
    stamp=contracts.identity(n)
    (base/'contract.toml').write_text(''.join(f'{k} = {json.dumps(v)}\n' for k,v in stamp.items()))
    payload=b'synthetic movie'
    sha=contracts.sha(payload)
    evidence(base,sha,payload)
    movie=root/f'films/part{n}.mp4'
    movie.write_bytes(payload)
    movie.with_suffix('.md').write_text(f'# Part {n} test\n')
    checks=json.loads((base/'checks/checks.json').read_bytes())
    checks['file']=str(movie.relative_to(root))
    render=json.loads((base/'checks/render.json').read_bytes())
    manifest=base/'checks/manifest.json'
    manifest.write_bytes(b'{}')
    record=dict(schema=2,contract=stamp,episode=n,checks=checks,render=render,
                manifest_sha256=contracts.sha(manifest.read_bytes()),
                approval=dict(episode=n,approved_sha256=sha,candidate_sha256=sha),
                verified=dict(status='ok',master_sha256=sha))
    movie.with_suffix('.checks.json').write_text(json.dumps(record))
    return base


@contextmanager
def engine_context():
    with tempfile.TemporaryDirectory() as tmp:
        stamped(Path(tmp),18)
        with chdir(tmp),patch.dict(os.environ,CORNER_SLOT='episodes/part18'):
            yield


class CornerTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='corner-test-'))
        self.project = self.tmp / 'project'
        self.project.mkdir()
        (self.project / 'films').mkdir()
        shutil.copy(FIXTURES / 'fake_check.py', self.tmp / 'fake_check.py')
        self.cfg = self.tmp / 'corner.toml'
        self._write_config()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write_config(self):
        text = f'''[project]
root = "{self.project}"
venv_python = "{VENV_PY}"
checker = "{self.tmp / 'fake_check.py'}"
release_tool = "/workspace/archive/python-corner/tools/corner/release/corner-release"
repo_map = "repo_map.py"

[limits]
output_lines = 15
status_lines = 20
metrics_lines = 25
error_excerpt_lines = 20
error_excerpt_bytes = 2048
build_wait_seconds = 5
max_wait_seconds = 280
lock_dir = "{self.tmp / 'locks'}"
log_dir = "{self.tmp / 'logs'}"
cache_dir = "{self.tmp / 'cache'}"

[metrics]
baseline = "{self.tmp / 'baseline.json'}"
sessions = "{self.tmp / 'sessions.toml'}"
episodes_jsonl = "{self.tmp / 'episodes.jsonl'}"
goose_db = "{self.tmp / 'goose.db'}"
codex_dir = "{self.tmp / 'codex'}"
claude_dir = "{self.tmp / 'claude'}"
codex_index = "{self.tmp / 'codex_index.jsonl'}"
goose_cutoff = "2026-12-12 22:00"

[doctor]
blender = "{self.tmp / 'missing-blender'}"
pocket_tts = "{self.tmp / 'missing-pocket_tts'}"
phonon = "{self.tmp / 'missing-phonon'}"
nano = "{self.tmp / 'missing-nano'}"

[listen]
codex = "{self.tmp / 'codex/codex'}"
login = "{self.tmp / 'login/auth.json'}"
store = "{self.tmp / 'listening'}"
'''
        self.cfg.write_text(text)

    def run_cli(self, *args, timeout=30, env=None, input=None):
        runner=self.tmp/'tools/corner/corner'
        if not runner.exists():
            runner=CORNER
        full_env = dict(os.environ)
        full_env['CORNER_CONFIG'] = str(self.cfg)
        full_env['PYTHONDONTWRITEBYTECODE'] = '1'
        if env:
            full_env.update(env)
        return subprocess.run(
            [VENV_PY, '-B', str(runner), *[str(a) for a in args]],
            cwd=str(TOOLS), env=full_env, capture_output=True, text=True,
            timeout=timeout, input=input)

    def run_json(self, *args, timeout=30):
        proc = self.run_cli('--json', *args, timeout=timeout)
        try:
            data = json.loads(proc.stdout)
        except ValueError:
            self.fail(f'not one JSON object: {proc.stdout!r} stderr={proc.stderr!r}')
        return proc, data

    def fake_codex(self, **plan):
        """Install or replan the app-server double, signed in with a login that must stay untouched."""
        (self.tmp/'codex').mkdir(exist_ok=True)
        shutil.copy(FIXTURES/'fake_codex.py', self.tmp/'codex/codex')
        (self.tmp/'codex/plan.json').write_text(json.dumps(plan))
        login = self.tmp/'login/auth.json'
        if not login.exists():
            login.parent.mkdir()
            login.write_text('{"tokens": {"access_token": "test-secret"}}')
            login.chmod(0o600)

    def codex_log(self, event):
        path = self.tmp/'codex/log.jsonl'
        rows = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
        return [row for row in rows if row['event'] == event]

    def install_fake_build(self, episode=12):
        slot=stamped(self.project,episode)
        shutil.copytree(TOOLS.parents[1]/'corner/engine',self.project/'engine')
        shutil.copytree(TOOLS/'cornerctl',self.tmp/'tools/corner/cornerctl')
        shutil.copytree(TOOLS/'templates',self.tmp/'tools/corner/templates')
        (self.project/'engine/production.py').write_text(
            'import os,sys\nmode={"voices":"pass","models":"fail","review":"slow","screen":"slow"}[sys.argv[1]]\n'
            f'os.execl("/bin/bash","bash",{str(FIXTURES/"fake_build.sh")!r},mode)\n')
        return slot/'build.sh'

    def make_goose_db(self, sessions, messages):
        """sessions: list of (id, name, created_at, updated_at);
        messages: list of (session_id, role, content_json, created_timestamp), then the backend thread if there is one."""
        db = sqlite3.connect(self.tmp / 'goose.db')
        db.execute('create table sessions (id text primary key, name text, '
                   'created_at text, updated_at text)')
        db.execute('create table messages (id integer primary key autoincrement, '
                   'message_id text, session_id text, role text, content_json text, '
                   'created_timestamp integer, timestamp text, tokens integer, '
                   'metadata_json text)')
        db.execute('create table usage_ledger (id integer primary key autoincrement, '
                   'session_id text, created_timestamp integer, model text, '
                   'input_tokens integer, output_tokens integer, total_tokens integer, '
                   'cache_read_tokens integer, cache_write_tokens integer, cost real, '
                   'cost_source text, is_compaction integer)')
        for row in sessions:
            db.execute('insert into sessions values (?,?,?,?)', row)
        for sid, role, content_json, ts, *thread in messages:
            link = json.dumps({'inference': {'provider': 'codex-acp', 'providerSessionId': thread[0]}}) if thread else None
            db.execute('insert into messages (message_id, session_id, role, '
                       'content_json, created_timestamp, metadata_json) values (?,?,?,?,?,?)',
                       (None, sid, role, content_json, ts, link))
        db.commit()
        db.close()
        return self.tmp / 'goose.db'
