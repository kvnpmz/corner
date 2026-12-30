"""Ask what a recording sounds like. Answers advise the filmmaker and never pass or fail a cut."""

from pathlib import Path
from textwrap import shorten, wrap

from .. import contracts, hearing, listening, packet
from ..config import Layout
from ..contract import Result
from ..errors import EnvError, UsageError

NAME = 'listen'
HELP = 'ask about audio'
EXAMPLES = [
    ('corner listen take.wav --ask "Is there a long pause? After which word?"', 'one answer in words'),
    ('corner listen old.wav new.wav --ask "Which ends more like ee than oo?"', 'every order must agree'),
    ('corner listen hook.wav --ask "Which word opens it?" --choices mayday,maybe', 'asked both ways round'),
    ('corner listen old.mp4@12:14.5 new.mp4@12:14.5 --ask "Which has a dropout?"', 'seconds within a file'),
    ('corner listen films/part25.mp4 --ask "Where does music cover speech?"', 'a complete soundtrack'),
    ('corner listen /tmp/line.wav --ours --ask "Which word is unclear?"', 'Corner made it, though the path cannot say so'),
]


def add_arguments(parser):
    parser.add_argument('files', nargs='+', metavar='FILE[@START:END]')
    parser.add_argument('--ask', required=True, help='name the word, sound or moment to judge')
    parser.add_argument('--choices', help='comma-separated answers for one recording')
    parser.add_argument('--effort', choices=listening.EFFORTS, default='medium')
    parser.add_argument('--fresh', action='store_true', help='ask again instead of reusing answers')
    parser.add_argument('--ours', action='store_true', help='Corner made this sound, so it may be sent to OpenAI')
    parser.add_argument('--wait', type=int, default=240)
    return parser


def run(args, ctx):
    limit = ctx.cfg['limits']['max_wait_seconds']
    if not 1 <= args.wait <= limit:
        raise UsageError(f'expected --wait 1..{limit}')
    clips = [listening.Clip(name, (Path.cwd(), ctx.project_root)) for name in args.files]
    options = [c.strip() for c in args.choices.split(',') if c.strip()] if args.choices is not None else None
    ears = listening.Listener(ctx.cfg, fresh=args.fresh, wait=args.wait, ours=args.ours)
    n = next(filter(None, (hearing.film(ctx.project_root, clip.path) for clip in clips)), None)
    slot = contracts.select(ctx.project_root, n)
    try:
        report = ears.ask(listening.Enquiry(args.ask, clips, options, args.effort))[0]
    except EnvError as exc:
        if slot:
            hearing.note(slot, clips, error=exc)
        raise
    if slot and hearing.note(slot, clips, [report]):
        packet.refresh(Layout(ctx.project_root))
    lines = [f"{t['id']} {shorten(t['source'], 150)} {t['seconds']:.2f}s" for t in report['takes']]
    verdict, tally = report['verdict'], report['tally']
    if verdict:
        lines.append(f'Verdict {verdict} • ' + ('same answer every time' if tally else 'nothing to ask'))
    elif tally:
        lines.append('Inconclusive • ' + ', '.join(f'{k} ×{v}' for k, v in tally.items()))
    for row in report['answers']:
        order = ' then '.join(row['order']) + ' • ' if len(clips) > 1 else ''
        lines += [part for line in (order + row['heard']).splitlines() for part in wrap(line, 180)]
    lines.append(listening.COMPARED if len(clips) > 1 else listening.ALONE)
    named = [('verdict', (verdict or 'inconclusive').replace(' ', '-'))] if verdict or tally else []
    return Result(NAME, summary=lines, data=dict(report, usage=dict(ears.fields())), extra_fields=named + ears.fields())
