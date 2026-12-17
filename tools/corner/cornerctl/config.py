"""Configuration loading for cornerctl."""

import copy
import os
import tomllib
from pathlib import Path

TOOL_ROOT = Path(__file__).resolve().parent.parent

DEFAULTS = {
    'project': {
        'root': '/workspace/films/ps2/corner',
        'venv_python': '/workspace/venv/bin/python3',
        'checker': '/workspace/tools/video_check.py',
        'release_tool': '/workspace/tools/corner/release/corner-release',
        'wrapper': 'build_part{n}.sh',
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
        'codex_index': '~/.codex/session_index.jsonl',
        'goose_cutoff': '2026-12-12 22:00',
    },
    'doctor': {
        'blender': '/workspace/tools/blender/current/blender',
        'raea': '/workspace/tools/raea-dist/raea',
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
        'script_command': ['sh', 'part{n}/run', '{script}'],
        'step_timeout_seconds': 1800,
        'excerpt_lines': 8,
    },
    'fork': {
        'files': [
            'build_part{n}.sh',
            'part{n}/run',
            'part{n}/storage.py',
            'part{n}/preserve.sh',
            'part{n}/requirements.txt',
        ],
        'dirs': ['part{n}/runtime'],
        'release_config': 'part{n}/release.toml',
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
