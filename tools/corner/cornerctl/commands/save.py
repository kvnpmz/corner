"""Retry a milestone save without rebuilding."""
from ..saves import save, STEPS
from ..contract import Result
from ..contracts import lock, read
from ..errors import RefusedError
from pathlib import Path
import json

NAME='save'
HELP='retry a failed local source milestone'
EXAMPLES=[('corner save 19 prep','retry a save without rebuilding')]


def add_arguments(parser):
    parser.add_argument('episode',type=int)
    parser.add_argument('step',choices=STEPS)
    return parser


def run(args,ctx):
    n=args.episode
    with lock(ctx.cfg['limits']['lock_dir'],f'part{n}'):
        record=Path(ctx.cfg['limits']['lock_dir'])/f'part{n}.job.json'
        job=json.loads(read(record)) if record.exists() else {}
        if not (job.get('save_error') and job['mode']==args.step and job['cwd']==str(ctx.project_root)):
            raise RefusedError(f'no {args.step} milestone of Part {n} failed to save',next_hint=f'corner status {n}')
        commit=save(ctx.project_root,n,args.step)
        return Result(NAME,n,summary=[f'Local milestone {commit}'],data=dict(milestone=commit))
