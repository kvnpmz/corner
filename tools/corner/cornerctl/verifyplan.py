"""The ordered check plan for corner verify N.

standard  forced video_check normal and deep, exactly as corner-release runs them for
          this episode, then the standard scripts ([verify] standard_tests) that exist.
episode   the episode's other next/test_*.py files, then the reviews its release
          config declares, run on next/candidate.mp4.
release   the read-only release preflight, then the release engine check on the
          candidate with the live engine.

Nothing here restricts what an episode contains: absent scripts are skipped, and the
episode decides its own tests and reviews.
"""

from .config import Layout

from pathlib import Path

from . import preflight as preflight_mod
from .errors import CornerError, UsageError

GROUPS = ('standard', 'episode', 'release')


def parse_groups(text):
    if text is None or text.strip() in ('', 'all'):
        return list(GROUPS)
    wanted = [token.strip() for token in text.replace('+', ',').split(',') if token.strip()]
    bad = [token for token in wanted if token not in GROUPS]
    if bad or not wanted:
        raise UsageError('--only takes standard, episode and/or release, comma separated'
                         + (f'; not {", ".join(bad)}' if bad else ''))
    return [group for group in GROUPS if group in wanted]


def _step(group, name, argv=None, kind='command', prefix=None, skip=None, blocked=None):
    return {'group': group, 'name': name, 'kind': kind, 'argv': [str(a) for a in (argv or [])],
            'prefix': prefix, 'skip': skip, 'blocked': blocked}


def _fill(template, values):
    text = str(template)
    for key, value in values.items():
        text = text.replace('{' + key + '}', str(value))
    return text


def build(cfg, root, n, groups):
    """Return {'steps': [...], 'notes': [...], 'candidate': rel, 'have_candidate': bool}."""
    root = Path(root).resolve()
    layout = Layout(root)
    part = layout.next.name
    candidate = str(layout.candidate.relative_to(root))
    have_candidate = (root / candidate).is_file()
    vcfg = cfg['verify']
    notes = []
    rcfg = None
    checker = None
    checker_block = None
    try:
        pf = preflight_mod.Preflight(cfg, root, n)
        pf.p_config()
        rcfg = pf.rcfg
        if rcfg is None:
            notes.append('release config does not parse; the release preflight reports it')
        else:
            checker, finding = pf.resolve_checker()
            if finding is not None:
                checker_block = finding.as_dict()
    except CornerError as exc:
        notes.append(f'release library unavailable ({exc}); using corner check commands')

    frames = ','.join(str(f) for f in (rcfg or {}).get('verify', {}).get('frames', []))
    values = {'n': n, 'ep': n, 'root': '.', 'master': candidate, 'checker': checker or '',
              'frames': frames}
    steps = []
    directed = n >= 18 and ((layout.next / 'cues.json').exists() or (layout.next / 'direction.json').exists())
    if directed:
        steps.append(_step(groups[0], 'direction-ready', ['sh', 'next/run', 'next/prepare.py', 'ready']))

    if 'standard' in groups:
        for name, key, deep in (('video-normal', 'video_check', False),
                                ('video-deep', 'video_check_deep', True)):
            if rcfg is not None:
                tokens = list(rcfg['verify'].get(key) or [])
                argv = [_fill(t, values) for t in tokens]
                prefix = _fill(rcfg['verify'].get('pass_prefix') or '', values) or None
                blocked = checker_block if any('{checker}' in t for t in tokens) else None
            else:
                argv = [cfg['project']['venv_python'], cfg['project']['checker'], part,
                        '--root', str(root)] + (['--deep'] if deep else []) + ['--force']
                prefix, blocked = f'PASS {part} ', None
            steps.append(_step('standard', name, argv, prefix=prefix, blocked=blocked))
        for test in vcfg.get('standard_tests', []):
            script = f'{part}/{test}.py'
            argv = [_fill(t, {'n': n, 'script': script}) for t in vcfg['script_command']]
            skip = None if (root / script).is_file() else 'absent'
            steps.append(_step('standard', test, argv, skip=skip))

    if 'episode' in groups:
        standard = set(vcfg.get('standard_tests', []))
        part_dir = root / part
        for path in sorted(part_dir.glob('test_*.py')) if part_dir.is_dir() else []:
            if path.stem in standard:
                continue
            script = f'{part}/{path.name}'
            argv = [_fill(t, {'n': n, 'script': script}) for t in vcfg['script_command']]
            steps.append(_step('episode', path.stem, argv))
        for review in (rcfg or {}).get('verify', {}).get('reviews', []):
            name = f"review-{review.get('name', 'unnamed')}"
            # An earlier candidate can still be on disk while checking new directions for a re-render.
            # Bind the movie during the full check and Tier 2, never waive a pre-existing review.
            if (directed and name == 'review-direction-candidate' and 'release' not in groups
                    and review.get('command') == ['sh', 'next/run', 'next/prepare.py', 'candidate', '{master}']):
                continue
            script = _fill(review.get('script') or '', values)
            tokens = list(review.get('command') or [])
            argv = [_fill(t, values) for t in tokens]
            skip = None
            if script and not (root / script).is_file():
                skip = 'absent'
            elif any('{master}' in t for t in tokens) and not have_candidate:
                skip = f'needs {candidate}'
            steps.append(_step('episode', name, argv, skip=skip))

    if 'release' in groups:
        if directed and have_candidate:
            steps.append(_step('release', 'direction-candidate',
                               ['sh', 'next/run', 'next/prepare.py', 'candidate', candidate]))
        steps.append(_step('release', 'preflight', kind='preflight'))
        tokens = list((rcfg or {}).get('verify', {}).get('engine_check') or
                      ['sh', 'next/run', 'engine/check.py', 'next', '{master}'])
        argv = [_fill(t, values) for t in tokens]
        skip = None if have_candidate else f'needs {candidate}'
        steps.append(_step('release', 'engine-check', argv, skip=skip))

    seen = {}
    unique = []
    for step in steps:
        key = tuple(step['argv']) if step['kind'] == 'command' else None
        if key and key in seen:
            notes.append(f"{step['group']}/{step['name']} runs the same command as {seen[key]}")
            continue
        if key:
            seen[key] = f"{step['group']}/{step['name']}"
        unique.append(step)
    for index, step in enumerate(unique, 1):
        step['index'] = index
    return {'steps': unique, 'notes': notes, 'candidate': candidate,
            'have_candidate': have_candidate, 'groups': list(groups)}


def compact(plan, width=150):
    """One line per group: names, with skipped ones in brackets."""
    lines = []
    for group in plan['groups']:
        names = []
        for step in plan['steps']:
            if step['group'] != group:
                continue
            label = step['name']
            if step['skip']:
                label = f"[{label}: {step['skip']}]"
            elif step['blocked']:
                label = f"[{label}: blocked {step['blocked']['key']}]"
            names.append(label)
        text = f"{group}: " + (', '.join(names) if names else 'nothing to run')
        lines.append(text if len(text) <= width else text[:width - 1] + '…')
    return lines
