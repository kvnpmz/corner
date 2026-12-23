"""prompt commands for planning, production, iteration and release."""

from ..config import Layout

import re
from pathlib import Path

from ..config import TOOL_ROOT
from ..contract import Result
from ..errors import RefusedError, UsageError
from ..util import SHA_RE, sidecar_parts

NAME = 'prompt'
HELP = 'templates: plan | produce | iterate | release N'
EXAMPLES = [
    ('corner prompt plan 14', 'planning kickoff'),
    ('corner prompt produce 14', 'production kickoff'),
    ('corner prompt iterate 14 --notes @notes.txt', 'one more Tier 1 iteration'),
    ('corner prompt release 14 --sha <sha>', 'release approval (checks the sidecar)'),
]

TEMPLATES = {
    'plan': 'Plan The Corner Part {N}, following {ROOT}/PLAN_NEXT.md to the letter.',
    'produce': (
        'Make The Corner Part {N} by following {ROOT}/next/PROMPT.md to the '
        'letter, working autonomously until the checked full-resolution review '
        'candidate is ready, then stop for my explicit SHA-256 approval.'),
    'iterate': (
        'Continue Part {N} as one more Tier 1 iteration only. Apply these notes: '
        '{NOTES} Then re-render the candidate, refresh candidate.sha256, record '
        'findings in next/checks/review-notes.txt and stop at the '
        'gate. Do not promote, deliver or edit FILMMAKING.md or '
        'PLAN_NEXT.md.'),
    'release': (
        'I approve Part {N} for release, SHA-256 {SHA}. Verify it, then complete '
        'Tier 2 exactly as next/PROMPT.md specifies.'),
}


def _template(name):
    path = TOOL_ROOT / 'templates' / f'{name}.txt'
    try:
        return path.read_text().strip()
    except OSError:
        return TEMPLATES[name]


def add_arguments(parser):
    sub = parser.add_subparsers(dest='kind', required=True)

    keep = sub.add_parser('keep', help='review a released film between productions')
    keep.add_argument('episode', type=int)
    plan = sub.add_parser('plan', help='planning prompt')
    plan.add_argument('episode', type=int)
    plan.add_argument('--decision', action='append', default=[],
                      help='fixed decision paragraph')

    produce = sub.add_parser('produce', help='production kickoff prompt')
    produce.add_argument('episode', type=int)

    iterate = sub.add_parser('iterate', help='one more Tier 1 iteration prompt')
    iterate.add_argument('episode', type=int)
    iterate.add_argument('--notes', required=True,
                         help='notes text or @file')

    release = sub.add_parser('release', help='release approval prompt')
    release.add_argument('episode', type=int)
    release.add_argument('--sha', required=True, help='approved 64 hex SHA-256')
    return parser


def _notes_text(raw):
    if raw.startswith('@'):
        path = Path(raw[1:]).expanduser()
        try:
            return path.read_text().strip()
        except OSError as exc:
            raise UsageError(f'cannot read notes file {path}: {exc}')
    return raw.strip()


def run(args, ctx):
    n = args.episode
    kind = args.kind
    root = str(ctx.project_root)
    notes = ''
    sha = ''
    if kind == 'keep':
        from ..contracts import released
        released(ctx.project_root,n)
        text = (f'Review films/part{n}.md, the archived review notes and corner ratchet {n}. '
                'Choose one reusable improvement. Test it between films. Use corner reference render '
                'and corner reference compare on the same shots. Describe differences and monitoring limits. '
                'Propose a named version or keep the current style. Wait for explicit owner acceptance. '
                'No film approval or planning in this session.')
    elif kind == 'plan':
        text = _template('plan').format(N=n, ROOT=root)
        if args.decision:
            text = text + '\n\n' + '\n\n'.join(args.decision)
    elif kind == 'produce':
        text = _template('produce').format(N=n, ROOT=root)
    elif kind == 'iterate':
        notes = _notes_text(args.notes)
        text = _template('iterate').format(N=n, NOTES=notes)
    elif kind == 'release':
        sha = (args.sha or '').strip().lower()
        if not SHA_RE.match(sha):
            raise RefusedError('--sha must be exactly 64 hex characters',
                               next_hint=f"corner prompt release {n} --sha <sha>")
        sidecar = Layout(ctx.project_root).sidecar
        if not sidecar.is_file():
            raise RefusedError(f'candidate sidecar is missing: episodes/part{n}/candidate.sha256',
                               next_hint=f"corner build {n} candidate")
        recorded, _rel = sidecar_parts(sidecar)
        if sha != recorded:
            raise RefusedError(
                f'--sha {sha[:12]}… does not match episodes/part{n}/candidate.sha256 '
                f'({(recorded or "missing")[:12]}…)')
        from ..production import proof
        proof(ctx.project_root)
        from ..durable import editorial
        editorial(Layout(ctx.project_root))
        text = _template('release').format(N=n, SHA=sha)
    else:
        raise UsageError(f'unknown prompt kind: {kind}')

    if kind in ('produce', 'iterate') :
        setup = f'run corner fork {n} and ' if kind == 'produce' else ''
        text += (f' After the required reads and Git check, {setup}follow DIRECTING.md. '
                 f'Use next/cues.json from the first shot, corner build {n} prep after '
                 f'take lock and corner direct {n} preview ID for changes. '
                 'Follow PRODUCTION.md for the shared cast, voices.json, mix.py and craft.py. '
                 f'Run corner status {n} --brief for the next step. Keep the shared checks and '
                 'parallel movie pipeline. Inspect the workprint and the candidate evidence. '
                 'Use episode hooks for custom staging, sound and tests.')
        if kind == 'iterate':
            text += ' Stop for my explicit approval naming the exact full candidate SHA-256.'
    if kind in ('produce', 'iterate'):
        previous = Layout(ctx.project_root).film(n - 1)
        if previous.is_file():
            text += (f' Run corner ratchet {n} on the checked candidate. Include any useful '
                     'comparison in the existing review notes. Stop for explicit approval '
                     'of the exact SHA-256.')
    text = text.replace('next/', f'episodes/part{n}/')
    summary = [text]
    extra_fields = []
    brief = Layout(ctx.project_root).next / 'PROMPT.md'
    if kind in ('produce', 'iterate') and not brief.is_file():
        summary.append(f"WARNING brief missing: episodes/part{n}/PROMPT.md does not exist yet")
        extra_fields.append(('brief', 'missing'))
    data = {'kind': kind, 'prompt': text}
    if kind == 'release':
        data['sha'] = sha
    return Result(cmd=NAME, episode=n, summary=summary,
                  extra_fields=extra_fields, data=data)
