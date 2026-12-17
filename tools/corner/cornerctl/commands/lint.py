"""lint command: report-only fitness functions."""

import re
import subprocess
from pathlib import Path

from ..contract import Result

NAME = 'lint'
HELP = 'report-only fitness functions F1-F7'
EXAMPLES = [
    ('corner lint 14', 'report-only fitness functions and doc budgets'),
]

IMPORT_OTHER = re.compile(r'^\s*(?:from|import)\s+part(\d+)\b', re.M)


def add_arguments(parser):
    parser.add_argument('episode', nargs='?', type=int, default=None)
    return parser


def _latest_episode(project):
    nums = []
    for entry in project.glob('part*'):
        m = re.fullmatch(r'part(\d+)', entry.name)
        if m and entry.is_dir():
            nums.append(int(m.group(1)))
    return max(nums) if nums else 1


def run(args, ctx):
    n = args.episode if args.episode is not None else _latest_episode(ctx.project_root)
    project = ctx.project_root
    part_dir = project / f'part{n}'
    summary = [f"lint part {n} (report-only v1)"]
    warnings = 0

    f1 = []
    if part_dir.is_dir():
        for path in part_dir.glob('**/*.py'):
            if 'frozen' in path.parts or 'runtime' in path.parts:
                continue
            try:
                text = path.read_text(errors='replace')
            except OSError:
                continue
            for m in IMPORT_OTHER.finditer(text):
                other = int(m.group(1))
                if other != n and other != 5:
                    f1.append(f'{path.relative_to(project)} imports part{other}')
    if f1:
        warnings += 1
        summary.append(f"F1 other-episode imports WARN: {len(f1)} ({f1[0][:80]})")
    else:
        summary.append('F1 other-episode imports OK: 0')

    summary.append('F2 near-duplicate files: skipped in v1 (no library/ yet)')

    loc = 0
    if part_dir.is_dir():
        for path in part_dir.glob('**/*.py'):
            if 'frozen' in path.parts or 'runtime' in path.parts:
                continue
            try:
                loc += sum(1 for line in path.read_text(errors='replace').splitlines()
                           if line.strip())
            except OSError:
                pass
    if loc > 3000:
        warnings += 1
        summary.append(f'F3 episode-local Python FAIL: {loc} lines (>3000)')
    elif loc > 1500:
        warnings += 1
        summary.append(f'F3 episode-local Python WARN: {loc} lines (>1500)')
    else:
        summary.append(f'F3 episode-local Python OK: {loc} lines (limit 1500)')

    over = []
    checks = [
        (project / 'FILMMAKING.md', 12 * 1024, 'FILMMAKING'),
        (part_dir / 'PROMPT.md', 10 * 1024, 'PROMPT'),
        (project / 'PLAN_NEXT.md', 4 * 1024, 'PLAN_NEXT'),
    ]
    for path, limit, label in checks:
        try:
            size = path.stat().st_size
        except OSError:
            continue
        if size > limit:
            over.append(f'{label} {size}>{limit}')
    map_result = 'repo_map missing'
    repo_map = project / ctx.cfg['project']['repo_map']
    if repo_map.is_file():
        try:
            proc = subprocess.run([ctx.cfg['project']['venv_python'], str(repo_map), '--check'],
                                  cwd=str(project), capture_output=True, text=True, timeout=20)
            map_result = 'repo_map pass' if proc.returncode == 0 else 'repo_map FAIL'
        except (OSError, subprocess.SubprocessError):
            map_result = 'repo_map error'
    if over or map_result in ('repo_map FAIL', 'repo_map error'):
        warnings += 1
        summary.append('F4 docs WARN: ' + ', '.join(over + [map_result]))
    else:
        summary.append('F4 docs OK: ' + map_result)

    summary.append('F5 registry IDs: not checked (needs live engine import)')
    summary.append('F6 CLI budgets: checked by unit tests')
    summary.append('F7 protected manifests: not checked in v1')
    return Result(cmd=NAME, episode=n, summary=summary,
                  data={'warnings': warnings, 'loc': loc})
