"""The catalogue, one command's usage, or an answer from the guides, the shared engine and earlier films."""

from .. import VERSION, catalog
from ..contract import Result
from ..errors import UsageError

NAME = 'help'
HELP = 'help WORDS searches guides and engine'
EXAMPLES = [
    ('corner help', 'every command, one line each'),
    ('corner help verify', 'usage and examples for one command'),
    ('corner help directing', 'section names for a focused lookup'),
    ('corner help helpers', 'common staging calls and choices on one page'),
    ('corner help carry a tray', 'guides, shared functions and earlier films that match'),
    ('corner help hands', 'what a shared module offers, one line each'),
    ('corner help hands.touching', 'one function: its source and films that call it'),
    ('corner help "Extra checks"', 'one section of a guide'),
    ('corner help --json', 'catalogue and output contract as JSON (<= 2 KB)'),
]


def add_arguments(parser):
    parser.add_argument('topic', nargs='*', metavar='COMMAND | WORDS',
                        help='a command, a module, a function, a guide heading or any words')
    return parser


def _usage(name):
    from ..cli import make_parser
    parser = make_parser(name)
    for action in parser._subparsers._group_actions:
        sub = action.choices.get(name)
        if sub is not None:
            return ' '.join(sub.format_usage().split())
    return f'corner {name}'


def _topic(ctx, name):
    module = ctx.registry[name]
    examples = list(getattr(module, 'EXAMPLES', []))
    usage = _usage(name)
    summary = [f'{name}: {module.HELP}', usage]
    width = min(48, max((len(cmd) for cmd, _ in examples), default=0))
    for cmd, does in examples:
        summary.append(f'  {cmd:<{width}}  {does}' if len(cmd) <= width else f'  {cmd}  {does}')
    data = {'command': name, 'help': module.HELP, 'usage': usage,
            'examples': [{'cmd': cmd, 'does': does} for cmd, does in examples]}
    return Result(cmd=NAME, summary=summary, data=data)


def _answer(ctx, topic):
    lines = catalog.look_up(ctx.project_root, ctx.registry, topic)
    if not lines:
        raise UsageError(f'no command, guide, shared function or earlier film matches {topic!r}; run corner help')
    return Result(cmd=NAME, summary=lines, data={'topic': topic, 'found': lines}, max_lines=len(lines) + 2)


def run(args, ctx):
    topic = ' '.join(args.topic)
    if topic:
        return _topic(ctx, topic) if topic in ctx.registry else _answer(ctx, topic)
    entries = ctx.registry
    summary = [f"corner {VERSION}, {len(entries)} commands; corner help COMMAND for examples, corner help ANY WORDS to search"]
    if not ctx.json_mode:
        pairs = {'build':'check','evidence':'review','help':'lint','metrics':'ratchet','fork':'direct',
                 'new':'save','reference':'doctor','look':'listen','prompt':'inspect','gate':'release','prepare':'status',
                 'verify':'stop'}
        for name in sorted(entries):
            if name in pairs.values():
                continue
            line = f"{name:8s} {entries[name].HELP}"
            if name in pairs:
                other = pairs[name]
                line += f"  |  {other}  {entries[other].HELP}"
            summary.append(line)
    data = {
        'version': VERSION,
        'commands': [{'name': name, 'help': entries[name].HELP}
                     for name in sorted(entries)],
        'output_contract': (
            'Last line RESULT <ok|fail|refused|error|running> cmd=<name> ep=<N> secs=<t> '
            '[log=<path>] [key=value...]'),
        'exit_codes': {'0': 'ok', '1': 'check or build failed', '2': 'usage',
                       '3': 'refused by guard', '4': 'environment', '5': 'running'},
    }
    return Result(cmd=NAME, summary=summary, data=data)
