"""doctor command: what this computer can do for a film right now (read-only)."""

import os
import shutil
import stat
import subprocess
from pathlib import Path

from .. import jobs, resources, series
from ..contract import Result
from ..errors import EnvError
from ..listening import signed_in
from ..repository import git_command
from ..util import human_bytes

NAME = 'doctor'
HELP = 'what this computer can do now'
EXAMPLES = [
    ('corner doctor', 'rendering, voices, listening, checks, disk, git and running jobs'),
]
LOW = 5 * 1024 ** 3
GPU = 'import moderngl; print(moderngl.create_standalone_context(backend="egl").info["GL_RENDERER"])'


def add_arguments(parser):
    return parser


def _run(cmd, cwd=None, timeout=20):
    """(exit code or None, first line of output)."""
    try:
        proc = subprocess.run([str(part) for part in cmd], cwd=cwd, capture_output=True, text=True, timeout=timeout,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError) as exc:
        return None, str(exc)
    lines = [line.strip() for line in (proc.stdout + '\n' + proc.stderr).splitlines() if line.strip()]
    return proc.returncode, lines[0] if lines else ''


def _version(tool, *args):
    path = shutil.which(str(tool))
    if not path:
        return None
    code, line = _run([path, *(args or ('--version',))])
    return line[:60] or path if code == 0 else None


def check_null(path=Path('/dev/null')):
    try:
        info = path.lstat()
    except OSError:
        info = None
    if not (info and stat.S_ISCHR(info.st_mode) and info.st_rdev == os.makedev(1, 3)):
        raise EnvError(f'{path} must be the 1:3 character device. Stop redirects and have the '
                       'host restore the device. Do not create a stand-in file.')


def _transcriber(cfg):
    """(the chip Nano has just loaded on, why it cannot be used)."""
    backend = cfg['limits']['transcribe_backend']
    chip, why = {'vulkan': ('the graphics chip', ''), 'cpu': ('the processor', ', as corner.toml asks')}[backend]
    code, line = _run([cfg['doctor']['nano'], '--backend', backend, '--chip'], timeout=60)
    return code == 0 and f'nano on {chip}, {line}{why}', f'no takes or movies can be checked. {line[:200]}'


def _jobs(cfg, root):
    """Films with something running, or with a job that was cut off."""
    rows = []
    for n in series.live(root):
        job = jobs.last(cfg, root, n)
        if job and job['state'] in ('running', 'cut off'):
            rows.append(dict(job, episode=n))
    return rows


def run(args, ctx):
    check_null()
    cfg, root, tools = ctx.cfg, ctx.project_root, ctx.cfg['doctor']
    plan, rows = resources.plan(cfg['limits']), []

    def row(name, found, missing, needed=False):
        rows.append(dict(name=name, ok=bool(found), needed=needed, detail=found or missing))

    python = cfg['project']['venv_python']
    row('python', _version(python), f'{python} does not run', True)
    code, line = _run([python, '-B', '-c', GPU])
    row('render', line if code == 0 else None, f'no drawing context: {line[:100]}', True)
    ffmpeg, ffprobe = _version('ffmpeg', '-version'), _version('ffprobe', '-version')
    row('movies', ffmpeg and ffprobe and ffmpeg.partition(' Copyright')[0], 'ffmpeg or ffprobe is missing', True)
    code, line = _run(git_command(root, 'rev-parse', '--short', 'HEAD'), root)
    row('commits', code == 0 and f'git at {line}', f'git does not work here: {line[:100]}')
    voices = [name for name in ('pocket_tts', 'phonon') if os.access(tools[name], os.X_OK)]
    row('voices', ', '.join(voices).replace('_', '-'), 'no voice tool is installed, so new lines cannot be recorded')
    row('transcripts', *_transcriber(cfg))
    row('poses', _version(tools['blender']) or _version('blender'), 'Blender is missing, so the pose check cannot run')
    login = signed_in(cfg)
    row('listening', login.startswith('Logged in') and login, f'{login}. It is optional')
    usage = shutil.disk_usage(root)
    row('disk', usage.free > LOW and f'{human_bytes(usage.free)} free',
        f'only {human_bytes(usage.free)} free, a film needs several GiB')

    lost = [item for item in rows if not item['ok'] and item['needed']]
    active = _jobs(cfg, root)
    summary = [f'{item["name"]} {"ok" if item["ok"] else "MISSING" if item["needed"] else "no"} • {item["detail"]}'
               for item in rows]
    summary += [f'Part {job["episode"]} • {jobs.describe(job)} • {job["command"]}' for job in active[:4]]
    if not active:
        summary.append('jobs none running')
    return Result(cmd=NAME, summary=summary, code=4 if lost else 0,
                  errors=[f'{item["name"]}: {item["detail"]}' for item in lost],
                  data=dict(capabilities=rows, jobs=active, resources=plan))
