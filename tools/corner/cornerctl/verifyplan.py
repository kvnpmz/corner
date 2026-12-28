"""The ordered check plan for corner verify N.

standard  forced video_check normal and deep, exactly as corner-release runs them for
          this episode, then the standard scripts ([verify] standard_tests) that exist.
episode   the episode's other next/test_*.py files, then the reviews its release
          config declares, run on next/candidate.mp4. A test under any other name or
          in another folder never runs, and strays names it.
release   the read-only release preflight, then the release engine check on the
          candidate with the live engine.

Directed builds run the engine decode before screening and the preflight last.
Episodes can extend the required shared checks with tests and additional reviews.
"""

from .config import Layout

import ast
from pathlib import Path
import re

from . import preflight as preflight_mod
from .errors import CornerError, UsageError

GROUPS = ('standard', 'episode', 'release')
HOOKS = ('check', 'check_stems', 'crossings', 'floor', 'review', 'landmarks', 'check_eyes', 'check_mouth')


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


def own(folder):
    """The film's own checks as they really run: its tests, its rule files and its craft.py hooks."""
    craft, hooks = folder/'craft.py', []
    if craft.is_file():
        try:
            names = {node.name for node in ast.parse(craft.read_bytes()).body if isinstance(node, ast.FunctionDef)}
            hooks = [name for name in HOOKS if name in names]
        except (SyntaxError, ValueError):
            pass
    return dict(tests=sorted(path.stem for path in folder.glob('test_*.py')),
                rules=[name for name in ('preflight.py', 'gates.py') if (folder/name).is_file()], hooks=hooks)


def strays(folder):
    """One line for each file that is named like a test and that no check ever runs."""
    lines = []
    for path in sorted(p for where in ('*.py', 'tests/**/*.py', 'test/**/*.py', 'checks/*.py') for p in folder.glob(where)):
        name = path.relative_to(folder).as_posix()
        word = re.fullmatch(r'(?:tests?_?)?(.*?)(?:_?tests?)?', path.stem)[1]
        if not re.fullmatch(r'tests?(?:_.*)?|.*_tests?', path.stem) or name == path.name and name.startswith('test_'):
            continue
        lines.append(f'{name} looks like a test and never runs. To run it, call it test_{word or "scene"}.py '
                     'and put it beside craft.py.')
    return lines


def build(cfg, root, n, groups, *, candidate_build=False):
    """Return {'steps': [...], 'notes': [...], 'candidate': rel, 'have_candidate': bool}."""
    root = Path(root).resolve()
    layout = Layout(root)
    part = layout.relative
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
            checker = pf.checker()
            if not checker:
                pf.p_checker()
                checker_block = pf.findings[-1].as_dict()
    except CornerError as exc:
        notes.append(f'release library unavailable ({exc}); using corner check commands')

    frames = ','.join(str(f) for f in (rcfg or {}).get('verify', {}).get('frames', []))
    values = {'n': n, 'ep': n, 'root': '.', 'master': candidate, 'checker': checker or '',
              'frames': frames}
    steps = []
    from .contracts import paths, validate
    directed = validate(root,n)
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
            if not (directed and skip):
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
            script = _fill(review.get('script') or '', values)
            tokens = list(review.get('command') or [])
            missing = bool(script and not (root / script).is_file())
            required = directed and review.get('required')
            movie_review = any('{master}' in t or 'candidate.mp4' in t for t in tokens)
            if (directed and 'release' not in groups and movie_review
                    and not (missing and required)):
                continue
            argv = [_fill(t, values) for t in tokens]
            skip = None
            blocked = None
            if missing:
                if required:
                    blocked = dict(key='review-missing', level='fail',
                                   message=f'restore required review {script}')
                else:
                    skip = 'absent'
            elif movie_review and not have_candidate:
                skip = f'needs {candidate}'
            steps.append(dict(_step('episode', name, argv, skip=skip, blocked=blocked),
                              movie_review=movie_review))

    if directed and 'episode' not in groups and 'standard' in groups:
        from .production import REVIEWS
        for name in ('direction-verify', 'production-gates', 'production-models'):
            steps.append(_step('standard', 'review-'+name, REVIEWS[name]))

    if 'release' in groups:
        if directed and have_candidate and 'episode' not in groups:
            steps.append(_step('release', 'direction-candidate',
                               ['sh', 'next/run', 'next/prepare.py', 'candidate', candidate]))
        steps.append(_step('release', 'preflight', kind='preflight'))
        tokens = list((rcfg or {}).get('verify', {}).get('engine_check') or
                      ['sh', 'next/run', 'engine/check.py', 'next', '{master}'])
        argv = [_fill(t, values) for t in tokens]
        skip = None if have_candidate else f'needs {candidate}'
        steps.append(_step('release', 'engine-check', argv, skip=skip))

    if directed and 'release' in groups and 'episode' in groups:
        engine = steps.pop()
        steps.insert(next((i for i,s in enumerate(steps) if s['name']=='review-delivery-encode'), 1), engine)
        if candidate_build:
            steps.insert(-1, _step('release','candidate-sidecar',
                                  ['sh','next/run','engine/production.py','sidecar']))
    seen = {}
    unique = []
    for step in steps:
        key = tuple(step['argv']) if step['kind'] == 'command' else None
        if key and key in seen and not step['blocked']:
            notes.append(f"{step['group']}/{step['name']} runs the same command as {seen[key]}")
            continue
        if key:
            seen[key] = f"{step['group']}/{step['name']}"
        unique.append(step)
    early = ('direction-ready', 'review-direction-verify', 'review-direction-candidate')
    from .scene_reuse import CHECKS
    if directed and {s['name'] for s in unique} == CHECKS:
        # A bad grip or a missing actor can fail before the two long retiming suites.
        early += ('review-production-gates', 'review-production-models')
    unique.sort(key=lambda s: -1 if s['blocked'] else
                early.index(s['name']) if s['name'] in early else len(early))
    for index, step in enumerate(unique, 1):
        step['index'] = index
        step['argv'] = paths(n,step['argv'])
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
