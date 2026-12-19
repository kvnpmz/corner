"""help command: the catalogue, or one command's usage and examples."""

from .. import VERSION
from ..contract import Result
from ..errors import UsageError

NAME = 'help'
HELP = 'catalogue; help COMMAND shows examples'
EXAMPLES = [
    ('corner help', 'every command, one line each'),
    ('corner help verify', 'usage and examples for one command'),
    ('corner help --json', 'catalogue and output contract as JSON (<= 2 KB)'),
]


def add_arguments(parser):
    parser.add_argument('topic', nargs='?', default=None, metavar='COMMAND',
                        help='show usage and examples for this command')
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
    entries = ctx.registry
    if name not in entries:
        raise UsageError(f'unknown command {name!r}; run corner help')
    module = entries[name]
    examples = list(getattr(module, 'EXAMPLES', []))
    usage = _usage(name)
    summary = [f'{name}: {module.HELP}', usage]
    width = min(48, max((len(cmd) for cmd, _ in examples), default=0))
    for cmd, does in examples:
        summary.append(f'  {cmd:<{width}}  {does}' if len(cmd) <= width else f'  {cmd}  {does}')
    data = {'command': name, 'help': module.HELP, 'usage': usage,
            'examples': [{'cmd': cmd, 'does': does} for cmd, does in examples]}
    return Result(cmd=NAME, summary=summary, data=data)


def run(args, ctx):
    if getattr(args, 'topic', None):
        return _topic(ctx, args.topic)
    entries = ctx.registry
    summary = [f"corner {VERSION} — {len(entries)} commands; corner help COMMAND for examples"]
    if not ctx.json_mode:
        pairs = {'build': 'check', 'evidence': 'review', 'help': 'lint', 'metrics': 'ratchet', 'fork': 'direct'}
        pairs.update({'status':'doctor', 'gate':'inspect', 'prompt':'new'})
        if 'reference' in entries:
            pairs['release']='reference'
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
        'commands': [{'name': name, 'help': entries[name].HELP[:38]}
                     for name in sorted(entries)],
        'output_contract': (
            'default <=15 lines (status <=20, metrics <=25), last line '
            'RESULT <ok|fail|refused|error> cmd=<name> ep=<N> secs=<t> '
            '[log=<path>] [key=value...]; --json prints one object'),
        'exit_codes': {'0': 'ok', '1': 'check or build failed', '2': 'usage',
                       '3': 'refused by guard', '4': 'environment'},
    }
    return Result(cmd=NAME, summary=summary, data=data)
