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
release_tool = "/workspace/tools/corner/release/corner-release"
wrapper = "next/build.sh"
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
codex_index = "{self.tmp / 'codex_index.jsonl'}"
goose_cutoff = "2026-12-12 22:00"

[doctor]
blender = "{self.tmp / 'missing-blender'}"
raea = "{self.tmp / 'missing-raea'}"
pocket_tts = "{self.tmp / 'missing-pocket_tts'}"
phonon = "{self.tmp / 'missing-phonon'}"
parakeet = "{self.tmp / 'missing-parakeet'}"
'''
        self.cfg.write_text(text)

    def run_cli(self, *args, timeout=30, env=None, input=None):
        full_env = dict(os.environ)
        full_env['CORNER_CONFIG'] = str(self.cfg)
        full_env['PYTHONDONTWRITEBYTECODE'] = '1'
        if env:
            full_env.update(env)
        return subprocess.run(
            [VENV_PY, '-B', str(CORNER), *[str(a) for a in args]],
            cwd=str(TOOLS), env=full_env, capture_output=True, text=True,
            timeout=timeout, input=input)

    def run_json(self, *args, timeout=30):
        proc = self.run_cli('--json', *args, timeout=timeout)
        try:
            data = json.loads(proc.stdout)
        except ValueError:
            self.fail(f'not one JSON object: {proc.stdout!r} stderr={proc.stderr!r}')
        return proc, data

    def install_fake_build(self, episode=12):
        dest = self.project / f'next/build.sh'
        dest.parent.mkdir(exist_ok=True)
        (dest.parent / 'EPISODE.md').write_text(f'# Part {episode}\n')
        shutil.copy(FIXTURES / 'fake_build.sh' , dest)
        return dest

    def make_goose_db(self, sessions, messages):
        """sessions: list of (id, name, created_at, updated_at);
        messages: list of (session_id, role, content_json, created_timestamp)."""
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
        for sid, role, content_json, ts in messages:
            db.execute('insert into messages (message_id, session_id, role, '
                       'content_json, created_timestamp) values (?,?,?,?,?)',
                       (None, sid, role, content_json, ts))
        db.commit()
        db.close()
        return self.tmp / 'goose.db'
