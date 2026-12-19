"""Report production fitness, including checks which are not due yet."""
from ..config import Layout
from ..contract import Result
from ..fitness import inspect

NAME='lint'
HELP='report fitness or enforce --strict'
EXAMPLES=[('corner lint','compact report'),('corner lint 19 --strict --json','enforce active rules')]


def add_arguments(parser):
    parser.add_argument('episode',type=int,nargs='?')
    parser.add_argument('--strict',action='store_true')
    return parser


def run(args,ctx):
    layout=Layout(ctx.project_root)
    n=args.episode or layout.latest()+1
    data=inspect(ctx.project_root,n)
    lines=[f'Part {n} • {data["loc"]} authored, {data["lines"]["raw"]} total Python lines']
    errors=[]
    for key,row in data['checks'].items():
        first=(row['reasons'] or [{}])[0].get('message','')
        lines.append(f'{key} {row["state"]} {first}'[:180])
        errors.extend(key+' '+r['message'] for r in row['reasons'] if r['level']=='failure')
    return Result(NAME,n,summary=lines,data=data,errors=errors if args.strict else [],
                  code=int(args.strict and bool(errors)))
