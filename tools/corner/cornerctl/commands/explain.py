"""explain command: the cause of a failure and what is safe to do about it in the film's present state."""

import sys

from .. import preflight, recovery, repairs
from ..contract import Result
from ..errors import CornerError

NAME = 'explain'
HELP = 'error text or key: cause and what is safe now'
EXAMPLES = [
    ('corner explain "the live engine changed after the candidate was reviewed" --episode 14',
     'match the text; check Part 14 live'),
    ('corner explain engine-stale --episode 14', 'a catalogue key, checked live'),
    ('corner explain "RESULT refused cmd=corner-release ep=14 step=promote"', 'episode read from the text'),
    ('corner release 14 --preflight | corner explain -', 'read the error text from stdin'),
    ('corner explain', 'list every known failure key'),
]
STDIN_LIMIT = 256 * 1024
FIRST = dict(production=('candidate',), review=('candidate', 'production'), engine=('candidate',))


def add_arguments(parser):
    parser.add_argument('error', nargs='*',
                        help='error text, a RESULT line or a catalogue key; - reads stdin')
    parser.add_argument('--episode', type=int, default=None,
                        help='episode to diagnose live (default: read from the text)')
    return parser


def _catalogue():
    keys = [entry.key for entry in repairs.CATALOGUE]
    summary = [f'{len(keys)} known failures; corner explain KEY --episode N says what is safe now']
    line = ''
    for key in keys:
        if len(line) + len(key) + 2 > 140:
            summary.append(line)
            line = ''
        line = f'{line}, {key}' if line else key
    if line:
        summary.append(line)
    data = {'catalogue': [{'key': e.key, 'title': repairs.fill(e.title, repairs.values())} for e in repairs.CATALOGUE]}
    return Result(cmd=NAME, summary=summary, data=data, extra_fields=[('known', len(keys))])


def _live(ctx, now, entry, named):
    """(still true, sentence, what is true instead) from the check that tests a film for this failure. It says
    (None, '', None) when no check does."""
    if now is None or now['state'] not in ('production', 'releasing') or recovery.running(now):
        return None, '', None
    broken = recovery.trouble(now)
    if broken and entry is not broken and not entry.anytime:
        commands, note, stop = recovery.advise(broken, now, ctx.project_root, live=True)
        return (False, f'not this now. First comes {broken.key}: {now["wiring"]}',
                dict(key=broken.key, fixes=commands, note=note, stop=stop))
    if entry.probe == 'wrapper':
        return (True, now['wiring'], None) if broken else (False, 'Corner accepts the files of this film now', None)
    if not entry.probe or not now['known'] or entry.key == 'sha-mismatch' and not named:
        return None, '', None
    checker = preflight.Preflight(ctx.cfg, ctx.project_root, now['episode'], named)
    report = checker.run([*FIRST.get(entry.probe, ()), entry.probe]).report()
    found = [f for f in report['findings'] if f['level'] == 'fail' or f['key'] == entry.key]
    ours = next((f for f in found if f['key'] == entry.key), None)
    if ours:
        return True, ours['message'], None
    if found:
        return False, f'not this now. The same check says {found[0]["key"]}: {found[0]["message"]}', found[0]
    return False, 'not the case now, that check passes', None


def run(args, ctx):
    words = list(args.error or [])
    text = sys.stdin.read(STDIN_LIMIT) if words == ['-'] else ' '.join(words)
    if not text.strip():
        return _catalogue()
    entries = repairs.lookup(text)
    n = args.episode if args.episode is not None else repairs.infer_episode(text)
    now, reason = None, ''
    if n is not None:
        try:
            now = recovery.situation(ctx.cfg, ctx.project_root, n)
        except (CornerError, OSError, ValueError) as exc:
            reason = f'the state of Part {n} cannot be read: {exc}'
    state = [f'now: {recovery.sentence(now)}'] if now else [reason] if reason else []
    if not entries:
        following = f'corner status {n if n is not None else "N"}'
        return Result(cmd=NAME, episode=n, extra_fields=[('match', 'none')], next=[following],
                      summary=['no known cause matches this text', *state, 'NEXT ' + following],
                      data={'match': None, 'fixes': [following], 'now': now})
    entry = entries[0]
    vals = repairs.values(n, ctx.project_root)
    try:
        true, live, instead = _live(ctx, now, entry, repairs.infer_sha(text))
    except CornerError as exc:
        true, live, instead = None, f'the live check is unavailable: {exc}', None
    commands, note, stop = recovery.advise(entry, now, ctx.project_root, live=bool(true))
    if instead:
        commands, note, stop = instead.get('fixes', []), instead.get('note'), instead.get('stop')
    elif true is False:
        commands, note, stop = [f'corner status {n}'], 'Nothing to repair here. Run the command that failed again.', ''
    title, cause = repairs.fill(entry.title, vals), repairs.fill(entry.cause, vals)
    summary = [f'{entry.key}: {title}', f'cause: {cause}', *state]
    summary += [f'live: {live}'] if live else []
    summary += ['fix: ' + command for command in commands]
    summary += [f'{word}: {line}' for word, line in (('stop', stop), ('note', note)) if line]
    if len(entries) > 1:
        summary.append('also matches: ' + ', '.join(e.key for e in entries[1:5]))
    if n is None:
        summary.append('note: --episode N checks the film and says what is safe in its present state')
    data = {'match': entry.key, 'title': title, 'cause': cause, 'now': now, 'live': dict(true=true, says=live, instead=instead and instead['key']),
            'fixes': commands, 'stop': stop or None, 'note': note or None, 'also': [e.key for e in entries[1:]]}
    extra = [('match', entry.key)] + ([('live', 'yes' if true else 'no')] if true is not None else [])
    return Result(cmd=NAME, episode=n, summary=summary[:int(ctx.cfg['limits']['output_lines']) - 1],
                  extra_fields=extra, next=commands[:2], data=data)
