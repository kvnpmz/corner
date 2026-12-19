"""Disposable acceptance checkout. No live outputs, approvals or publication."""
from pathlib import Path
import os
import json
import subprocess
import sys


def cli(root,env,args,ok=True):
    assert root.is_relative_to('/tmp') and root.resolve()==root
    proc=subprocess.run([sys.executable,'-B',root/'tools/corner/corner','--json',*args.split()],
                         cwd=root/'corner',env=env,text=True,capture_output=True,timeout=1500)
    if (proc.returncode==0)!=ok:
        raise ValueError(f'{args} rc {proc.returncode}: {proc.stdout[-900:]} {proc.stderr[-550:]}')
    return json.loads(proc.stdout)


def smoke(root,env,inspect,args):
    checks=inspect(root,env)
    (root.parent/'checks.json').write_text(json.dumps(checks,indent=2))
    project=root/'corner'
    target=project/'episodes/part19'
    assert not target.exists()
    cli(root,env,'fork 19 --from 17',False)
    assert not target.exists()
    target.mkdir(parents=True)
    (target/'PROMPT.md').write_bytes(b'private test\n')
    cli(root,env,'fork 19 --from 18')
    assert (target/'PROMPT.md').read_bytes()==b'private test\n'
    assert not (target/'SCRIPT.md').exists()
    original={p.name:p.read_bytes() for p in target.iterdir()}
    cli(root,env,'fork 19 --from 18',False)
    assert original=={p.name:p.read_bytes() for p in target.iterdir()}
    assert cli(root,env,'status 19 --brief')['contract']=='directed-v1'
    plan=cli(root,env,'verify 19 --dry-run')
    assert len([s for s in plan['plan'] if s['name'].startswith('review-')])==6
    for name in ('contract.toml','play.py','release.toml','EPISODE.md','storage.py'):
        p=target/name
        p.write_bytes(b'bad\n')
        cli(root,env,'build 19 prep --dry-run',False)
        p.write_bytes(original[name])
    cli(root,env,'build 19 prep --dry-run')
    print('Passed released CLI, fork, wiring, dry verification, and mutation checks',flush=True)
    if '--prep' in args:
        adapt(root,env,target)
        print('Part 18 scratch adaptation prepared',flush=True)
        if '--movie' in args:
            screening(root,env)
        if '--probes' in args:
            print(cli(root,env,'verify 19 --only standard,episode --wait 270')['summary'],flush=True)


def screening(root,env):
    target=root/'corner/episodes/part19'
    for op in ('build 19 workprint --wait 270','build 19 candidate --wait 270',
               'evidence 19 --check-audio','ratchet 19'):
        while True:
            r=cli(root,env,op)
            print(r['summary'][:3],flush=True)
            if ' running ' not in r['summary'][0]:
                break
    import hashlib
    sha=hashlib.sha256((target/'candidate.mp4').read_bytes()).hexdigest()
    cli(root,env,'gate 19 --sha '+sha,False)
    (target/'checks/guide-draft.md').write_text('# Private Part 18 rehearsal\nNo guide changes or release.\n')
    (target/'checks/review-notes.txt').write_text('Rehearsal only. PCM and timing match. No human review or approval.\n')
    cli(root,env,'gate 19 --sha '+sha)
    cli(root,env,'gate 19 --sha '+'0'*64,False)
    print('Read-only gate passed and rejected wrong SHA',flush=True)


def adapt(root,env,target):
    import shutil
    import hashlib
    assert root.is_relative_to('/tmp') and target.is_relative_to(root/'corner/episodes')
    source=root/'archive/corner/part18'
    rel=target.relative_to(root/'corner').as_posix()
    names=('SCRIPT.md','approved.json','voices.json','take-decisions.json','checks/night/options.json',
           'cues.json','afternoon.glsl','acting.py','blocking.py','bus.py','craft.py','grove.py','gun.py',
           'layout.py','mix.py','preflight.py','props.py','staging.py','story.py','street.py','test_hard_boiled.py')
    for name in names:
        dest=target/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source/name,dest)
    shutil.copytree(source/'characters',target/'characters')
    for name in ('blocking.py','acting.py','test_hard_boiled.py'):
        p=target/name
        p.write_text(p.read_text().replace('from cabin import ','from pink_coupe.cabin import ')
                     .replace('import cabin\n','from pink_coupe import cabin\n'))
    (target/'assets.json').write_text('{"pink_coupe":"v1"}\n')
    for name in ('preflight.py','test_hard_boiled.py'):
        p=target/name
        p.write_text(p.read_text().replace('next/audio/foley.wav',rel+'/audio/foley.wav'))
    p=target/'staging.py'
    s=p.read_text().replace('import coupe','import pink_coupe as coupe')
    s=s.replace('(HERE / f).read_text() for f in ("media/coupe.glsl", "media/actors.glsl", "afternoon.glsl")',
                'f.read_text() for f in (coupe.HERE/"coupe.glsl",coupe.HERE/"actors.glsl",HERE/"afternoon.glsl")')
    p.write_text(s)
    n=int(target.name.removeprefix('part'))
    if n==19:
        from .restore import source as fixture_source
        fixture_source(root,env,target)
    result=cli(root,env,f'build {n} prep --wait 270')
    assert ' running ' not in result['summary'][0]
    for name in ('performance.json','shots.json','articulation.json','animation.json','cameras.json',
                 'candidate.srt','audio/mix.wav'):
        assert (target/name).read_bytes()==(source/name).read_bytes(),f'Part 18 mismatch {name}'
