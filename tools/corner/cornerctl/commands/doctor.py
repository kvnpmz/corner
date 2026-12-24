"""doctor command: read-only environment and live-production check."""

import os
import platform
import re
import shutil
import stat
import subprocess
import time
from pathlib import Path

from ..contract import Result
from ..errors import EnvError
from ..listening import signed_in
from ..sources import codex
from ..util import human_bytes

NAME = 'doctor'
HELP = 'environment and live-production guard (read-only)'
EXAMPLES = [
    ('corner doctor', 'tools, disk, git and the live-production guard'),
]

GUARD_RE = re.compile(r'(?:next|episodes/part\d+)/build\.sh|/play\.py|/print\.py|video_check|blender -b')


def add_arguments(parser):
    return parser


def _run(cmd, timeout=15):
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout, stdin=subprocess.DEVNULL)
        return proc.returncode, (proc.stdout or '') + (proc.stderr or '')
    except (OSError, subprocess.SubprocessError) as exc:
        return None, str(exc)


def _first_line(text):
    for line in (text or '').splitlines():
        if line.strip():
            return line.strip()
    return ''


def _tool_version(path, args=('--version',)):
    if not path:
        return 'not found'
    code, out = _run([str(path), *args], timeout=10)
    if code is None:
        return f'{path} (failed: {_first_line(out)[:60]})'
    return f'{path} ({_first_line(out)[:80] or "no version output"})'


def _guard(cfg):
    procs = []
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit() or int(entry.name) == os.getpid():
            continue
        try:
            raw = (entry / 'cmdline').read_bytes()
        except OSError:
            continue
        cmd = raw.replace(b'\x00', b' ').decode('utf-8', 'replace').strip()
        if cmd and GUARD_RE.search(cmd):
            procs.append((int(entry.name), cmd))
    recent = codex.recent_rollout_paths(cfg['metrics']['codex_dir'], hours=0.5)
    ids = [codex.session_id_from_path(p)[:8] for p in recent[:3]]
    mode = 'additive-only' if (procs or recent) else 'clear'
    return mode, procs, recent, ids


def check_null(path=Path('/dev/null')):
    try:
        info = path.lstat()
    except OSError:
        info = None
    if not (info and stat.S_ISCHR(info.st_mode) and info.st_rdev == os.makedev(1, 3)):
        raise EnvError(f'{path} must be the 1:3 character device. Stop redirects and have the '
                       'host restore the device. Do not create a stand-in file.')


def run(args, ctx):
    check_null()
    cfg = ctx.cfg
    root = ctx.project_root
    summary = []
    venv = cfg['project']['venv_python']
    summary.append(
        f"python {platform.python_version()} venv={'yes' if os.path.exists(venv) else 'missing'} ({venv})")

    ffmpeg = shutil.which('ffmpeg')
    ffprobe = shutil.which('ffprobe')
    summary.append(f"ffmpeg {_tool_version(ffmpeg, ('-version',))}")
    summary.append(f"ffprobe {_tool_version(ffprobe, ('-version',))}")

    egl_code, egl_out = _run([
        venv, '-c',
        'import moderngl; c=moderngl.create_standalone_context(backend="egl"); '
        'print(c.info["GL_RENDERER"])'
    ], timeout=20)
    egl_line = _first_line(egl_out) if egl_code == 0 else _first_line(egl_out)[:100]
    summary.append(f"egl {egl_line or 'unavailable'}")

    blender = cfg['doctor']['blender']
    if not Path(blender).exists():
        blender = shutil.which('blender') or blender
    summary.append(f"blender {_tool_version(blender)}")

    for tool in ('pocket_tts', 'phonon', 'parakeet'):
        summary.append(f"{tool.replace('_', '-')} {_tool_version(cfg['doctor'][tool])}")
    summary.append(f"listen {signed_in(cfg)} (through {cfg['listen']['codex']})")

    try:
        usage = shutil.disk_usage(str(root))
        summary.append(
            f"disk {human_bytes(usage.free)} free of {human_bytes(usage.total)} ({root})")
    except OSError as exc:
        summary.append(f"disk unavailable: {exc}")

    code, out = _run(['git', '-C', str(root), 'status', '--short'], timeout=10)
    if code is None or code != 0:
        summary.append('git n/a')
    else:
        changed = [line for line in out.splitlines() if line.strip()]
        summary.append(f"git {len(changed)} changed/untracked entries")

    mode, procs, recent, ids = _guard(cfg)
    detail = []
    if procs:
        detail.append(f"{len(procs)} process(es): " + ', '.join(
            f"{pid}" for pid, _ in procs[:3]))
    if recent:
        detail.append(f"{len(recent)} recent Codex rollout(s): " + ', '.join(ids))
    summary.append(f"live guard {mode}" + ('; ' + '; '.join(detail) if detail else ''))

    data = {'mode': mode, 'processes': [{'pid': p, 'cmd': c[:160]} for p, c in procs],
            'recent_codex': ids}
    return Result(cmd=NAME, summary=summary, data=data)
