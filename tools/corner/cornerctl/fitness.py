"""Static source and bound proof checks. Never import story modules here."""
import ast
import difflib
import json
from pathlib import Path
import re
import subprocess
import sys

from . import contracts
from .errors import RefusedError
from .config import Layout


def shape(tree):
    """Equal normalized modules must have the same top-level statements."""
    return tuple((type(node), getattr(node, "name", None)) for node in tree.body)


def static(root,n, *, warnings=True):
    base=contracts.slot(root,n)
    findings=[]
    raw=authored=0
    exclusions=[]
    modules={}
    seen=set()
    managed=set(json.loads(contracts.read(contracts.DEFINITION))['entries'])|{'storage.py'}
    for p in sorted(base.rglob('*')):
        rel=p.relative_to(base).as_posix()
        if p.is_symlink():
            findings.append(('F1','failure',f'linked {rel}'))
            continue
        if not p.is_file():
            continue
        if p.is_relative_to(base/'media') and (p.suffix in {'.py','.pyc','.so','.sh','.glsl'}
                                               or p.stat().st_mode&0o111):
            findings.append(('F1','failure',f'executable media {rel}'))
        if p.suffix!='.py':
            continue
        s=p.stat()
        if (s.st_dev,s.st_ino) in seen:
            findings.append(('F1','failure',f'alias {rel}'))
            continue
        seen.add((s.st_dev,s.st_ino))
        src=p.read_text()
        count=sum(bool(line.strip()) for line in src.splitlines())
        raw+=count
        if rel in managed and p.read_bytes()==contracts.install(rel,n):
            exclusions.append(dict(path=rel,lines=count,reason='managed template'))
            continue
        if re.match(r'^work/early/night(?:-previous-\d+)?/inputs/', rel):
            suffix=rel.split('/inputs/', 1)[1]
            original=root/suffix if suffix.startswith('engine/') else base/suffix
            if original.is_file() and original.read_bytes()==p.read_bytes():
                exclusions.append(dict(path=rel,lines=count,reason='verified workprint snapshot'))
                continue
        authored+=count
        try:
            tree=ast.parse(src,filename=rel)
        except SyntaxError as exc:
            findings.append(('F1','failure',f'{rel} {exc}'))
            continue
        for node in ast.walk(tree):
            mods=[]
            if isinstance(node,ast.Import):
                mods=[x.name for x in node.names]
            elif isinstance(node,ast.ImportFrom):
                mods=[node.module or '']
                if node.level>len(p.relative_to(base).parts):
                    findings.append(('F1','failure',f'{rel} escapes episode'))
            for mod in mods:
                if re.search(r'(^|\.)(archive|discard|episodes|part\d+|media)(\.|$)',mod):
                    findings.append(('F1','failure',f'{rel} imports {mod}'))
        modules.setdefault(shape(tree), []).append((rel, ast.dump(tree, include_attributes=False)))
    all_modules = [item for group in modules.values() for item in group]
    for shared_path in (p for d in (root/'engine', root/'library') for p in d.rglob('*.py')):
        if not shared_path.is_file() or shared_path.is_symlink():
            continue
        tree = ast.parse(shared_path.read_text(), filename=str(shared_path))
        candidates = all_modules if warnings else modules.get(shape(tree))
        if not candidates:
            continue
        other = ast.dump(tree, include_attributes=False)
        for rel, source in candidates:
            if source == other:
                findings.append(('F2', 'failure', f'{rel} resembles {shared_path.relative_to(root)} (1.000)'))
                continue
            if not warnings:
                continue
            if not source or 2*min(len(source),len(other)) < .95*(len(source)+len(other)):
                continue
            compare=difflib.SequenceMatcher(None,source,other)
            if compare.quick_ratio()<.95:
                continue
            ratio=compare.ratio()
            if ratio>=.95:
                findings.append(('F2','warning',
                                 f'{rel} resembles {shared_path.relative_to(root)} ({ratio:.3f})'))
    if authored>1500:
        findings.append(('F3','failure' if authored>3000 else 'warning',f'{authored} authored lines'))
    return findings,dict(raw=raw,authored=authored,exclusions=exclusions)


def structural(root,n):
    value=contracts.validate(root,n)
    findings,_=static(root,n,warnings=False)
    for key,level,message in findings:
        if key!='F3' and level=='failure':
            raise RefusedError(f'{key} {message}')
    return value


def inspect(root,n):
    """Fitness of Part n, or of the shared guides and map alone when n is None."""
    base=contracts.slot(root,n) if n else root/'episodes/none'
    findings,counts=static(root,n) if n else ([],dict(raw=0,authored=0,exclusions=[]))
    pending=set()
    sizes={}
    guides=[(root/'FILMMAKING.md',28000),(root/'PLAN_NEXT.md',4096)]
    if n:
        guides.insert(1,(base/'PROMPT.md',10240))
    for path,limit in guides:
        if path.is_file():
            sizes[path.name]=path.stat().st_size
            if sizes[path.name]>limit:
                findings.append(('F4','warning',f'{path.name} {sizes[path.name]} > {limit} bytes'))
        elif path.parent==root or base.exists():
            findings.append(('F4','failure',f'missing {path.name}'))
    if not (root/'repo_map.py').is_file() or subprocess.run(
            [sys.executable,'-B','repo_map.py','--check'],cwd=root,capture_output=True,timeout=30).returncode:
        findings.append(('F4','failure','REPO_MAP.txt is out of date, run python3 -B repo_map.py'))
    if base.is_dir():
        try:
            contracts.validate(root,n)
            from .production import sources, proof
            if (base/'prepared.json').is_file():
                sources(root)
            if (base/'candidate.mp4').is_file():
                proof(root)
        except (RefusedError,ValueError,OSError,KeyError,TypeError) as exc:
            findings.append(('F7','failure',str(exc)))
        if (base/'direction.json').exists():
            try:
                receipt=json.loads(contracts.read(base/'direction.json'))
                cast=json.loads(contracts.read(base/'cues.json'))['actors']
                contracts.insist(receipt['actors']==sorted(cast) and
                    receipt['operations']==dict(paint=1,cast=2,pose=2,build=3,dress=3)
                    and receipt['inputs'][str((base/'cues.json').relative_to(root))]==contracts.sha(
                    contracts.read(base/'cues.json')), 'registry receipt stale')
            except (RefusedError,ValueError,KeyError,TypeError,OSError) as exc:
                findings.append(('F5','failure',str(exc)))
        elif (base/'prepared.json').exists():
            findings.append(('F5','failure','missing registry result'))
        else:
            pending.add('F5')
    else:
        pending.update(('F1','F2','F3','F5','F7'))
    pending.add('F6')
    checks={}
    for i in range(1,8):
        key=f'F{i}'
        issues=[dict(level=level,message=m) for k,level,m in findings if k==key]
        state='pending' if key in pending else 'pass'
        if issues:
            state='failure' if any(x['level']=='failure' for x in issues) else 'warning'
        checks[key]=dict(state=state,reasons=issues)
    return dict(checks=checks,lines=counts,bytes=sizes,loc=counts['authored'],
                warnings=sum(level=='warning' for _,level,_ in findings))
