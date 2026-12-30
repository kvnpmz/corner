"""prompt command: check and save briefs, and print the kickoff text for each kind of session.

A writing session leaves a chosen script in scripts/partN.md. Until Part N has a brief, plan and check point to it.
An audit takes a batch of released films, by default everything released since the last one.
"""

import re
from pathlib import Path

from .. import briefs, contracts, packet, series
from ..config import Layout, TOOL_ROOT
from ..contract import Result
from ..errors import RefusedError, UsageError
from ..util import SHA_RE, sidecar_parts

NAME = 'prompt'
HELP = 'write|plan|save|check|produce|iterate|release N, audit'
PLANNING = ('plan', 'save', 'check', 'produce')
EXAMPLES = [
    ('corner prompt write', 'writing kickoff, before any script has a number'),
    ('corner prompt plan 14', 'planning kickoff for the number the owner gave'),
    ('corner prompt save 14 film.md --title "Late Bus"', 'build PROMPT.md from the film section alone'),
    ('corner prompt save 14 film.md --replace <sha>', 'revise the brief that has this SHA-256, also mid-production'),
    ('corner prompt check 14', 'state of the number and every problem in its brief'),
    ('corner prompt produce 14', 'production kickoff, refused until the brief is finished'),
    ('corner prompt iterate 14 --notes @notes.txt', 'a fresh chat with the current cut, decisions and owner notes'),
    ('corner prompt release 14 --sha <sha>', 'approval text for the owner to send'),
    ('corner prompt audit 37-41', 'audit kickoff for a batch, by default all films since the last audit'),
]


def _template(name):
    path = TOOL_ROOT / 'templates' / f'{name}.txt'
    try:
        return path.read_text().strip()
    except OSError as exc:
        raise RefusedError(f'restore {path}: {exc.strerror}') from exc


def _fill(name, **values):
    """Fill {N}, {PARTS}, {ROOT}, {SHA} and {NOTES} once, so the owner's own braces and paths stay as written."""
    return re.sub(r'\{([A-Z]+)\}', lambda m: str(values[m[1]]), _template(name))


def _waiting(root, n):
    """The script picked in a writing session for a number that has no brief yet, or None."""
    path = Path(root)/f'scripts/part{n}.md'
    return path if path.is_file() and series.state(root, n)[0] == 'free' else None


def add_arguments(parser):
    sub = parser.add_subparsers(dest='kind', required=True)

    sub.add_parser('write', help='writing prompt, takes no number')

    keep = sub.add_parser('keep', help='review a released film between productions')
    keep.add_argument('episode', type=int)
    plan = sub.add_parser('plan', help='planning prompt')
    plan.add_argument('episode', type=int)
    plan.add_argument('--decision', action='append', default=[],
                      help='fixed decision paragraph')

    save = sub.add_parser('save', help='write episodes/partN/PROMPT.md from the film section')
    save.add_argument('episode', type=int)
    save.add_argument('file', help='text file with the title heading and the film section')
    save.add_argument('--title', help='film title, when the file has no title heading')
    save.add_argument('--replace', metavar='SHA', help='SHA-256 of the saved brief this revises')
    save.add_argument('--dry-run', action='store_true', help='check the file without writing')

    check = sub.add_parser('check', help='state of the number and problems in its brief')
    check.add_argument('episode', type=int)

    produce = sub.add_parser('produce', help='production kickoff prompt')
    produce.add_argument('episode', type=int)

    iterate = sub.add_parser('iterate', help='prompt for another round with notes')
    iterate.add_argument('episode', type=int)
    iterate.add_argument('--notes', required=True,
                         help='notes text or @file')

    release = sub.add_parser('release', help='approval text for the owner to send')
    release.add_argument('episode', type=int)
    release.add_argument('--sha', required=True, help='approved 64 hex SHA-256')

    audit = sub.add_parser('audit', help='audit prompt for a batch of released films')
    audit.add_argument('parts', nargs='?', metavar='A-B', help='by default everything released since the last audit')
    return parser


def _text(path):
    try:
        return Path(path).expanduser().read_bytes().decode()
    except (OSError, UnicodeDecodeError) as exc:
        raise UsageError(f'cannot read {path}: {exc}') from exc


def _save(args, ctx):
    n, root = args.episode, ctx.project_root
    text = _text(args.file).strip()
    if args.dry_run:
        word, old, _ = briefs.revisable(root, n, args.replace)
        brief = briefs.draft(root, n, text, args.title or briefs.named(text, old), old if word == 'production' else None)
        kind, path, digest = 'checked, not written', contracts.slot(root, n)/'PROMPT.md', contracts.sha(brief.encode())
    else:
        path, digest, kind = briefs.save(root, ctx.cfg['limits']['lock_dir'], n, text, args.title, args.replace)
        brief = path.read_text()
    summary = [f'Part {n} • {kind} • {path}', f'Brief SHA-256 {digest}']
    notes = briefs.cautions(root, n, brief)
    summary += ['Look at ' + note for note in notes]
    running = series.state(root, n)[0] == 'production'
    if running:
        summary.append(f'The earlier brief is kept in episodes/part{n}/checks/briefs/')
    hint = f'corner status {n} --resume' if running else f'corner prompt produce {n}'
    return Result(NAME, n, summary=[*summary, 'NEXT ' + hint], next=[hint], artifacts={'brief': str(path)},
                  data=dict(kind='save', state=kind, sha256=digest, cautions=notes, written=not args.dry_run))


def _check(args, ctx):
    n, root = args.episode, ctx.project_root
    word, why, hint = series.state(root, n)
    summary, wrong, notes = [why], [], []
    text, digest = briefs.saved(root, n) if word in ('planned', 'interrupted', 'production') else (None, None)
    if text is not None:
        wrong, notes = briefs.problems(text, n), briefs.cautions(root, n, text)
        summary.append(f'Brief SHA-256 {digest}')
        summary += ['FIX ' + line for line in wrong] + ['Look at ' + line for line in notes]
        if wrong and word == 'planned':
            hint = briefs.repair(n, digest)
    script = _waiting(root, n)
    if script:
        summary.append(f'A chosen script waits for planning in {script}')
    summary.append('NEXT ' + hint)
    return Result(NAME, n, summary=summary, next=[hint], code=int(bool(wrong)), errors=wrong,
                  data=dict(kind='check', state=word, sha256=digest, problems=wrong, cautions=notes))


def _ready(root, n):
    """Refuse a production kickoff until the saved brief is complete."""
    word, why, hint = series.state(root, n)
    if word not in ('planned', 'interrupted', 'production'):
        raise RefusedError(why if word != 'free' else f'Part {n} has no brief yet, episodes/part{n}/PROMPT.md',
                           next_hint=hint)
    text, digest = briefs.saved(root, n)
    if text is None:
        raise RefusedError(f'Part {n} has no brief, restore episodes/part{n}/PROMPT.md', next_hint=hint)
    wrong = briefs.problems(text, n)
    if wrong:
        raise RefusedError('the brief is not finished: ' + '. '.join(wrong), next_hint=f'corner prompt check {n}')
    return word, digest


def _approval(root, n, raw):
    sha = (raw or '').strip().lower()
    if not SHA_RE.match(sha):
        raise RefusedError('--sha must be exactly 64 hex characters',
                           next_hint=f"corner prompt release {n} --sha <sha>")
    sidecar = Layout(root).sidecar
    if not sidecar.is_file():
        raise RefusedError(f'candidate sidecar is missing: episodes/part{n}/candidate.sha256',
                           next_hint=f"corner prepare {n} --candidate")
    recorded, _rel = sidecar_parts(sidecar)
    if sha != recorded:
        raise RefusedError(
            f'--sha {sha[:12]}… does not match episodes/part{n}/candidate.sha256 '
            f'({(recorded or "missing")[:12]}…)')
    from ..production import proof
    proof(root)
    packet.insist(Layout(root), n, sha)
    return sha


def _audit(args, ctx):
    """The kickoff for auditing a batch. Refused while one of its films is unreleased, because a batch is measured whole."""
    from .. import auditreport
    from .metrics import parse_episodes
    root, layout, known = ctx.project_root, Layout(ctx.project_root), auditreport.reports(ctx.project_root)
    done = max((last for _, last, _ in known), default=0)
    parts = parse_episodes(args.parts, 'the batch') or list(range(done + 1, layout.latest() + 1))
    if not parts:
        raise RefusedError('no film has been released since the last audit',
                           next_hint=f'corner prompt audit {auditreport.span(known[0][:2])}' if known else None)
    waiting = [n for n in parts if not layout.film(n).exists()]
    if waiting:
        whole = parts[:parts.index(waiting[0])]
        raise RefusedError(f"{', '.join(f'Part {n}' for n in waiting)} not released yet",
                           next_hint=f'corner prompt audit {auditreport.span(whole)}' if whole else None)
    report = root/f'benchmarks/AUDIT-{auditreport.span(parts)}.md'
    marks = auditreport.unwritten(report)
    text = _fill('audit', PARTS=auditreport.named(parts), ROOT=root)
    extra = [] if marks is None else [f'{report} was started, {marks} WRITE marks are open' if marks else f'{report} is finished already']
    return Result(cmd=NAME, summary=[text, *extra],
                  data=dict(kind='audit', prompt=text, parts=parts, report=str(report), open=marks))


def run(args, ctx):
    kind = args.kind
    root = ctx.project_root
    if kind == 'write':
        text = _fill('write', ROOT=root)
        return Result(cmd=NAME, summary=[text], data=dict(kind=kind, prompt=text))
    if kind == 'audit':
        return _audit(args, ctx)
    n = args.episode
    if kind == 'save':
        return _save(args, ctx)
    if kind == 'check':
        return _check(args, ctx)
    data = {'kind': kind}
    extra = []
    if kind == 'keep':
        contracts.released(root, n)
        text = (f'Review films/part{n}.md, the archived review notes and corner ratchet {n}. '
                'Choose one reusable improvement and test it between films, on the same shots before and after. '
                'Describe the differences and what nobody could judge. Propose a named version or keep the current '
                'style, then wait for the owner to accept it in so many words. No film approval or planning in this '
                'session.')
    elif kind == 'plan':
        word, why, hint = series.state(root, n)
        if word not in ('free', 'planned'):
            raise RefusedError(why, next_hint=hint)
        script = _waiting(root, n)
        chosen = [f'Its draft script is saved in {script}.'] if script else []
        text = '\n\n'.join([_fill('plan', N=n, ROOT=root), *chosen, *args.decision])
        if word == 'planned':
            digest = briefs.saved(root, n)[1]
            extra = [f'This revises a saved brief. Read episodes/part{n}/PROMPT.md first, then save with '
                     f'--replace {digest}']
        data['state'] = word
    elif kind == 'produce':
        word, data['brief_sha256'] = _ready(root, n)
        text = _fill('produce', N=n, ROOT=root)
        if word == 'production':
            extra = [f'Production already started. An interrupted session recovers with corner status {n} --resume']
        data['state'] = word
    elif kind == 'iterate':
        from .. import recovery
        from .status import resume_lines
        word, why, hint = series.state(root, n)
        if word != 'production':
            raise RefusedError(f'{why}, there is no cut to continue', next_hint=hint)
        layout = Layout(root)
        series.insist_unapproved(layout, n)
        now = recovery.situation(ctx.cfg, root, n)
        if recovery.running(now) or now['delivery']:
            raise RefusedError('work still in progress', next_hint=f'corner status {n} --brief')
        notes = _text(args.notes[1:]) if args.notes.startswith('@') else args.notes
        lines, data['resume'] = resume_lines(root, n, layout.next, now, now['candidate'], True)
        text = '\n'.join([_fill('iterate', N=n, NOTES=notes, ROOT=root), '', *lines])
    elif kind == 'release':
        data['sha'] = _approval(root, n, args.sha)
        text = _fill('release', N=n, SHA=data['sha'], ROOT=root)
        extra = ['Text for the owner to send. Printing it approves nothing.']
    else:
        raise UsageError(f'unknown prompt kind: {kind}')
    data['prompt'] = text
    return Result(cmd=NAME, episode=n, summary=[text, *extra], data=data)
