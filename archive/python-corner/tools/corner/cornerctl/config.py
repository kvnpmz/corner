"""Configuration loading for cornerctl."""

import copy
import os
import re
import tomllib
from pathlib import Path

TOOL_ROOT = Path(__file__).resolve().parent.parent

DEFAULTS = {
    'project': {
        'root': '/workspace/archive/python-corner/corner',
        'venv_python': '/workspace/venv/bin/python3',
        'checker': '/workspace/archive/python-corner/tools/video_check.py',
        'release_tool': '/workspace/archive/python-corner/tools/corner/release/corner-release',
        'repo_map': 'repo_map.py',
    },
    'limits': {
        'output_lines': 15,
        'status_lines': 20,
        'metrics_lines': 25,
        'error_excerpt_lines': 20,
        'error_excerpt_bytes': 2048,
        'build_wait_seconds': 240,
        'max_wait_seconds': 280,
        'voice_slots': 1,
        'render_slots': 2,
        'transcribe_slots': 0,
        'transcribe_backend': 'vulkan',
        'cpu_threads': 0,
        'mesh_workers': 0,
        'sizing': 'current',
        'queue_timeout_seconds': 1800,
        'lock_dir': '/dev/shm/corner-locks',
        'log_dir': '/dev/shm/corner-logs',
        'cache_dir': '/dev/shm/corner-cache',
    },
    'metrics': {
        'baseline': str(TOOL_ROOT / 'baseline-2026-12-14.json'),
        'sessions': str(TOOL_ROOT / 'metrics' / 'sessions.toml'),
        'episodes_jsonl': str(TOOL_ROOT / 'metrics' / 'episodes.jsonl'),
        'goose_db': '~/.local/share/goose/sessions/sessions.db',
        'codex_dir': '~/.codex/sessions',
        'claude_dir': '~/.claude/projects/-workspace',
        'codex_index': '~/.codex/session_index.jsonl',
        'goose_cutoff': '2026-12-12 22:00',
    },
    'doctor': {
        'blender': '/workspace/tools/blender/current/blender',
        'pocket_tts': '/workspace/tools/pocket-tts/say',
        'phonon': '/workspace/tools/phonon/say',
        'nano': '/workspace/tools/nano/hear',
    },
    'listen': {
        'codex': 'codex',
        'login': '~/.codex/auth.json',
        'store': str(TOOL_ROOT / '.listening'),
    },
    'targets': {
        'poll_share': 0.10,
        'production_calls': 350,
        'production_input_M': 45.0,
        'human_msgs': 40,
        'prod_active_min': 50,
    },
    'verify': {
        'standard_tests': ['test_preflight', 'smoke', 'gates', 'exhaustive'],
        'script_command': ['sh', 'next/run', '{script}'],
        'step_timeout_seconds': 1800,
        'excerpt_lines': 8,
    },
}


def _merge(base, override):
    out = copy.deepcopy(base)
    for key, value in (override or {}).items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = copy.deepcopy(value) if isinstance(value, (dict, list)) else value
    return out


def _expand(value):
    if isinstance(value, str):
        return os.path.expanduser(value)
    if isinstance(value, dict):
        return {k: _expand(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_expand(v) for v in value]
    return value


def config_path():
    return Path(os.environ.get('CORNER_CONFIG') or (TOOL_ROOT / 'corner.toml'))


def load_config(project_override=None):
    path = config_path()
    data = {}
    if path.is_file():
        with open(path, 'rb') as handle:
            data = tomllib.load(handle)
    cfg = _merge(DEFAULTS, data)
    if project_override:
        cfg['project']['root'] = str(Path(project_override).resolve())
    cfg = _expand(cfg)
    return cfg


def project_root(cfg, override=None):
    raw = override or cfg['project']['root']
    return Path(raw).resolve()


class Layout:
    """Production, finished films and source archives for a single project."""

    def __init__(self, root):
        self.root = Path(root).resolve()
        from .contracts import selected, workspace
        self.next = selected(self.root)
        self.relative = self.next.relative_to(self.root).as_posix()
        self.card = self.next / 'EPISODE.md'
        self.build = self.next / 'build.sh'
        self.mix = self.next / 'mix.py'
        self.candidate = self.next / 'candidate.mp4'
        self.sidecar = self.next / 'candidate.sha256'
        self.checks = self.next / 'checks'
        self.work = self.next / 'work'
        self.versions = self.next / 'versions'
        self.release = self.checks / 'release'
        self.films = self.root / 'films'
        self.library = self.root / 'library'
        self.archive = workspace(self.root) / 'archive' / 'corner'
        self.discard = workspace(self.root) / 'discard' / 'corner'

    def number(self):
        if not self.card.exists():
            return None
        if self.next.is_symlink() or self.card.is_symlink():
            raise ValueError('refusing a linked episode or card')
        with self.card.open() as stream:
            heading = stream.readline().strip()
        match = re.match(r'^# Part ([1-9][0-9]*)\b', heading)
        if not match:
            raise ValueError(f'{self.relative}/EPISODE.md must start with # Part N')
        return int(match[1])

    def film(self, n):
        return self.films / f'part{int(n)}.mp4'

    def released_card(self, n):
        return self.film(n).with_suffix('.md')

    def record(self, n):
        return self.film(n).with_suffix('.checks.json')

    def archived(self, n):
        return self.archive / f'part{int(n)}'

    def discarded(self, n):
        return self.discard / f'part{int(n)}'

    def benchmark(self, n):
        return self.root / 'benchmarks' / f'part{int(n)}.json'

    def latest(self):
        return max((int(p.stem[4:]) for p in self.films.glob('part*.mp4')
                    if re.fullmatch(r'part[1-9][0-9]*', p.stem)), default=0)
