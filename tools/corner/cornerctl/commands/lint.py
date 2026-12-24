"""Report production fitness, including checks which are not due yet."""
from .. import series
from ..contract import Result
from ..errors import UsageError
from ..fitness import inspect

NAME='lint'
HELP='report fitness or enforce --strict'
EXAMPLES=[('corner lint','the production in progress, or the shared guides and map'),
          ('corner lint 19 --strict --json','enforce active rules')]


def add_arguments(parser):
    parser.add_argument('episode',type=int,nargs='?')
    parser.add_argument('--strict',action='store_true')
    return parser


def run(args,ctx):
    n=args.episode
    if n is None:
        slots=series.live(ctx.project_root)
        if len(slots)>1:
            raise UsageError(f'several episodes in progress, use corner lint N for {", ".join(map(str,slots))}')
        n=slots[0] if slots else None
    data=inspect(ctx.project_root,n)
    lines=[f'Part {n} • {data["loc"]} authored, {data["lines"]["raw"]} total Python lines' if n else
           'No episode in progress • shared guides and map']
    errors=[]
    for key,row in data['checks'].items():
        first=(row['reasons'] or [{}])[0].get('message','')
        lines.append(f'{key} {row["state"]} {first}'[:180])
        errors.extend(key+' '+r['message'] for r in row['reasons'] if r['level']=='failure')
    return Result(NAME,n,summary=lines,data=data,errors=errors if args.strict else [],
                  code=int(args.strict and bool(errors)))
