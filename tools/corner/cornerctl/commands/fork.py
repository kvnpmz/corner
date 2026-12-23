"""Install trusted wiring under the global claim lock, without copying a story."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from ..config import Layout
from ..contract import Result
from .. import contracts as c
from ..errors import RefusedError

NAME='fork'
HELP='claim exactly one episode and install directed-v1'
EXAMPLES=[('corner fork 19 --from 18 --dry-run','preview managed files and author tasks')]


def add_arguments(parser):
    parser.add_argument('episode',type=int)
    parser.add_argument('--from',dest='source',type=int)
    parser.add_argument('--dry-run',action='store_true')
    return parser


def occupied(root,n):
    path=c.slot(root,n)
    old=c.local(root,'next/EPISODE.md')
    taken=any(os.path.lexists(c.local(root,f'films/part{n}'+ext)) for ext in ('.mp4','.md','.checks.json'))
    return taken or os.path.lexists(c.local(root.parent,f'archive/corner/part{n}')) or (
        old.exists() and c.heading(old)==n) or path.exists()


def plan(n):
    bundle={name:(c.install(name,n),0o755 if executable else 0o644)
            for name,_,executable in c.template_rows()}
    stamp=''.join(f'{k} = {json.dumps(v)}\n' for k,v in c.identity(n).items())
    bundle['contract.toml']=(stamp.encode(),0o644)
    bundle['EPISODE.md']=(f'# Part {n}\n'.encode(),0o644)
    return bundle


def claim(args,ctx):
    root=ctx.project_root
    c.between(root)
    latest=Layout(root).latest()
    n=args.episode
    if n is None:
        n=latest+1
        while occupied(root,n):
            n+=1
    base=c.slot(root,n)
    prompt=base/'PROMPT.md'
    pending=base/'.fork.json'
    if occupied(root,n):
        if not base.is_dir():
            raise RefusedError(f'Part {n} already taken')
        existing=list(base.iterdir())
        c.insist(not any(p.is_symlink() for p in existing),'linked destination')
        if existing!=[prompt] and not pending.is_file():
            raise RefusedError(f'Part {n} already claimed, inspect corner status {n}')
        c.insist(not any(os.path.lexists(root/f'films/part{n}{ext}') for ext in ('.md','.mp4','.checks.json'))
                 and not os.path.lexists(root.parent/f'archive/corner/part{n}'),'released target')
        old=c.local(root,'next/EPISODE.md')
        c.insist(not old.exists() or c.heading(old)!=n,'legacy slot already taken')
        if prompt.exists():
            c.read(prompt)
    src=latest if args.source is None else args.source
    c.insist(src and src<n,'choose an earlier compatible source')
    extras=c.source_reviews(root,src)
    if not args.dry_run:
        c.insist(not extras,'inspect and port additional source reviews before forking: '+', '.join(extras))
    created=False
    if not args.dry_run and not base.exists():
        base.parent.mkdir(exist_ok=True)
        base.mkdir()
        created=True
    try:
        bundle=plan(n)
    except Exception:
        if created and not any(base.iterdir()):
            base.rmdir()
        raise
    manifest=json.dumps(dict(source=src,files={k:c.sha(data) for k,(data,_) in bundle.items()}),
                        sort_keys=True).encode()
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
        if not pending.exists():
            with pending.open('xb') as out:
                out.write(manifest)
                out.flush()
                os.fsync(out.fileno())
        for name in planned:
            data,mode=bundle[name]
            p=c.local(base,name)
            with tempfile.NamedTemporaryFile(dir=base) as tmp:
                tmp.write(data)
                tmp.flush()
                os.fchmod(tmp.fileno(),mode)
                os.fsync(tmp.fileno())
                os.link(tmp.name,p)
        c.validate(root,n)
        pending.unlink()
    msg='Preview' if args.dry_run else 'Installed'
    return Result(args.command,n,summary=[f'{msg} {c.CURRENT} in {rel} from Part {src}',
                  f'Write {rel}/SCRIPT.md, staging.py and episode tests.',
                  'Review additional checks: '+(', '.join(extras) or 'none')],
                  next=[f'corner fork {n} --from {src}'] if args.dry_run else [],
                  data=dict(contract=c.CURRENT,source=src,files=[rel+'/'+k for k in planned],reviews=extras,
                    dry_run=args.dry_run,todo=[rel+'/staging.py'],edit_points=[],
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
    # A preview never creates a live lock or directory.
    if args.dry_run:
        return claim(args,ctx)
    with c.lock(ctx.cfg['limits']['lock_dir'],'new'):
        return remap(ctx,claim(args,ctx))
