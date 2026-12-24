"""Install the starter files for one episode under the global claim lock, without copying a story."""
import json
import os
import subprocess
import sys
from .. import contracts as c
from .. import briefs, card, series
from ..contract import Result
from ..errors import RefusedError, UsageError
from ..util import owned, place

NAME='fork'
HELP='claim the episode number you name and install directed-v1'
EXAMPLES=[('corner fork 26 --dry-run','preview the managed files and author tasks'),
          ('corner fork 26','claim Part 26 and install its starter files'),
          ('corner fork 26 --from 24','also list the extra checks Part 24 used')]


def add_arguments(parser):
    parser.add_argument('episode',type=int,nargs='?',help='the number the owner assigned')
    parser.add_argument('--from',dest='source',type=int,metavar='M',
                        help='list the extra checks of released Part M, nothing is copied from it')
    parser.add_argument('--dry-run',action='store_true')
    return parser


def plan(n,title=None):
    bundle={name:(c.install(name,n),0o755 if executable else 0o644)
            for name,_,executable in c.template_rows()}
    stamp=''.join(f'{k} = {json.dumps(v)}\n' for k,v in c.identity(n).items())
    bundle['contract.toml']=(stamp.encode(),0o644)
    bundle['EPISODE.md']=(card.starter(n,title).encode(),0o644)
    return bundle


def missing(base):
    """Managed files a live production has lost. Everything else belongs to the episode."""
    names=(*json.loads(c.read(c.DEFINITION))['entries'],'storage.py')
    return [name for name in names if not os.path.lexists(c.local(base,name))]


def restore(args,ctx,base):
    """Put lost managed files back into a live production. An existing file is never touched."""
    n=args.episode
    lost=missing(base)
    if not args.dry_run:
        for name in lost:
            place(base,name,c.install(name,n),0o755 if (c.TEMPLATES/name).stat().st_mode&0o111 else 0o644)
        c.validate(ctx.project_root,n)
    return Result(args.command,n,summary=[f'{"Would restore" if args.dry_run else "Restored"} '+', '.join(lost)],
                  next=[f'corner status {n} --resume'],
                  data=dict(contract=c.CURRENT,source=None,files=[f'episodes/part{n}/{k}' for k in lost],
                            restored=True,dry_run=args.dry_run))


def claim(args,ctx):
    root=ctx.project_root
    n=args.episode
    if n is None:
        raise UsageError(f'name the episode number the owner assigned, corner {args.command} N')
    c.between(root)
    base=c.slot(root,n)
    pending=base/'.fork.json'
    word,why,hint=series.state(root,n)
    if word=='production' and missing(base):
        return restore(args,ctx,base)
    if word not in series.OPEN:
        raise RefusedError(why,next_hint=hint)
    if (base/'PROMPT.md').exists():
        c.read(base/'PROMPT.md')
    extras=[] if args.source is None else c.source_reviews(root,args.source)
    bundle=plan(n,briefs.title(root,n))
    manifest=json.dumps(dict(files={k:c.sha(data) for k,(data,_) in bundle.items()}),sort_keys=True).encode()
    if pending.exists():
        c.insist(c.read(pending)==manifest,'interrupted fork differs, inspect its files')
    planned=[]
    for name,(data,mode) in bundle.items():
        p=c.local(base,name)
        if p.exists():
            c.insist(pending.exists() and c.read(p)==data and p.stat().st_mode&0o777==mode,f'conflict {p}')
        else:
            planned.append(name)
    rel=str(base.relative_to(root))
    if not args.dry_run:
        for folder in (base.parent,base):
            if not folder.exists():
                folder.mkdir()
                owned(folder,folder.parent)
        if not pending.exists():
            place(base,pending.name,manifest)
        for name in planned:
            place(base,name,*bundle[name])
        c.validate(root,n)
        pending.unlink()
    summary=[f'{"Preview of" if args.dry_run else "Installed"} the {c.CURRENT} starter files in {rel}',
             f'Write {rel}/SCRIPT.md, staging.py and episode tests. Keep the story facts in {rel}/EPISODE.md.']
    if args.source is not None:
        summary.append(f'Extra checks in Part {args.source}, not copied: '+(', '.join(extras) or 'none'))
    return Result(args.command,n,summary=summary,next=[f'corner fork {n}'] if args.dry_run else [],
                  data=dict(contract=c.CURRENT,source=args.source,files=[rel+'/'+k for k in planned],reviews=extras,
                    dry_run=args.dry_run,resumed=word=='interrupted',todo=[rel+'/staging.py',rel+'/EPISODE.md'],edit_points=[],
                    plan=[dict(src=str(c.TEMPLATES/k) if (c.TEMPLATES/k).is_file() else None,
                               dst=rel+'/'+k,action='copy' if (c.TEMPLATES/k).is_file() else 'generate')
                          for k in planned]))


def remap(ctx,result):
    """Rebuild REPO_MAP.txt so it lists the new episode. A failure is reported and never undoes the claim."""
    root=ctx.project_root
    script=root/ctx.cfg['project'].get('repo_map','repo_map.py')
    if not script.is_file():
        return result
    try:
        proc=subprocess.run([sys.executable,'-B',script.name],cwd=script.parent,capture_output=True,
                            text=True,timeout=120,stdin=subprocess.DEVNULL)
        ok=proc.returncode==0
        lines=(proc.stdout if ok else proc.stderr or proc.stdout).strip().splitlines()
        detail=lines[-1] if lines else f'exit {proc.returncode}'
    except (OSError,subprocess.SubprocessError) as exc:
        ok,detail=False,str(exc)
    result.note(f'Map: {detail}, not committed' if ok else
                f'Map not rebuilt: {detail[:160]}. Run python3 -B {script.name}')
    result.data['repo_map']=dict(ok=ok,detail=detail)
    return result


def run(args,ctx):
    if args.dry_run:
        return claim(args,ctx)
    with c.lock(ctx.cfg['limits']['lock_dir'],'new'):
        return remap(ctx,claim(args,ctx))
