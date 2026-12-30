"""Disposable CLI fixtures. Use only the synthetic files inside the caller's temporary directory."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from common import stamped, TOOLS, FIXTURES, contracts
from measurements import evidence, put


def prepare(root,n):
    assert root.is_relative_to(Path(os.environ.get('TMPDIR','/tmp'))) or root.is_relative_to('/var/tmp')
    base=stamped(root,n)
    dest=root.parent/'tools'
    shutil.copytree(TOOLS/'cornerctl',dest/'corner/cornerctl',dirs_exist_ok=True)
    shutil.copytree(TOOLS/'templates',dest/'corner/templates',dirs_exist_ok=True)
    shutil.copytree(TOOLS/'release/cornerrelease',dest/'corner/release/cornerrelease',dirs_exist_ok=True)
    shutil.copy2(TOOLS.parent/'video_check.py',dest/'video_check.py')
    shutil.copy2(TOOLS.parent/'video_check.requirements.txt',dest/'video_check.requirements.txt')
    engine=root/'engine'
    engine.mkdir(exist_ok=True)
    for module in ('production','movie','render_cut','voicebank','packed','soundstage','pose_checks',
                   'screening','import_poses','presets','directed','check'):
        path=engine/(module+'.py')
        if path.exists():
            continue
        if module=='directed':
            path.write_text('inputs=subtitles=tracks=None\ndef main(*args):\n    print("fixture",args)\n')
        else:
            path.write_text('import sys\nprint("fixture '+module+'",sys.argv[1:])\n')
    return base


def bound_reports(root,n):
    """Exercise the proof reader using tiny files. Full film proof is tested separately in the lab."""
    from cornerctl import card,inputs,packet,production,verifyplan,worth
    from cornerctl.config import load_config,Layout
    assert root.parent.name.startswith(('corner-test-','corner-release-test-'))
    base=contracts.select(root,n)
    rel=base.relative_to(root).as_posix()
    layout=Layout(root)
    def sha(p):
        return contracts.sha(p.read_bytes())
    def blob(p):
        p.parent.mkdir(exist_ok=True,parents=True)
        if not p.exists():
            p.write_bytes(('fixture '+p.name).encode())
        return sha(p)
    checks=base/'checks'
    movie=base/'candidate.mp4'
    if not movie.exists():
        return
    digest=sha(movie)
    evidence(base,digest,movie.read_bytes())
    info=json.loads((checks/'checks.json').read_bytes())
    put(checks/'checks.json',dict(info,file=rel+'/candidate.mp4'))
    put(checks/'render.json',dict(json.loads((checks/'render.json').read_bytes()),gpu='synthetic'))
    blob(base/'SCRIPT.md')
    put(checks/'night/options.json',{})
    put(base/'take-decisions.json',dict(options=sha(checks/'night/options.json'),choices={}))
    put(base/'voices.json',dict(lines={}))
    put(base/'approved.json',{})
    (base/'staging.py').write_text('# test staging\n\n\ndef room():\n    pass\n\n\ndef lamp():\n    pass\n')
    captions=blob(base/'candidate.srt')
    put(base/'shots.json',dict(frames=3,shots=[dict(id='fixture',start=0,end=3)]))
    put(checks/'captions.json',dict(sha256=captions))
    (base/'EPISODE.md').write_text(card.starter(n,'Test Room').replace(f'{worth.LABEL} • TODO',
        f'{worth.LABEL} • room, chamber (staging.py room); lamp, light (staging.py lamp)').replace('TODO','a fact'))
    paths=[p for d in (base,root/'engine') for p in d.rglob('*') if p.is_file() and
           ('checks' not in p.parts and 'work' not in p.parts and 'audio' not in p.parts
            and p.name not in ('candidate.mp4','candidate.sha256','EPISODE.md','direction.json','prepared.json'))]
    mapping={str(p.relative_to(root)):sha(p) for p in paths}
    entries={str(p.relative_to(root)):dict(size=p.stat().st_size,sha256=sha(p),storage='git') for p in paths}
    put(base/'direction.json',dict(version=2,inputs=mapping,tooling=inputs.tooling(),saved=[],
                                    recovery=entries,outputs={'candidate.srt':captions}))
    direction=sha(base/'direction.json')
    put(checks/'clearance.json',dict(direction=direction,findings=[],cases=[],declared=[],figures={},visible={},
                                    skipped={},floor=0.0,frames=3,pairs=0))
    stems={name:blob(base/f'audio/{name}.wav') for name in ('dialogue','atmosphere','foley','music','premix')}
    put(base/'prepared.json',dict(direction=direction,stems=stems,mix=blob(base/'audio/mix.wav')))
    put(checks/'render.json',dict(json.loads((checks/'render.json').read_bytes()),
        direction=direction,audio=sha(base/'audio/mix.wav'),pipeline=dict(renderer='engine/movie.py@1',
        encodedFrames=3,meshWorkers=3,readbacks=3,encoderThread=True,workerFallback=None)))
    put(checks/'pages.json',{})
    pose=checks/'poses/one.glb'
    put(checks/'poses/source.json',[dict(name='one.glb',sha256=blob(pose))])
    put(checks/'poses/blender.json',dict(checks=[dict(boundsOK=True,sha256=sha(pose))]))
    put(checks/'poses/validation.json',dict(poses=1,direction=direction,randomAccess=dict(exact=True)))
    for name in ('eyes','performance','sightlines','audio-review','matched','subtitles'):
        put(checks/(name+'.json'),dict(sha256=digest,edges=[0,2],frames={'1':{}},fastest=1,
                                      shots=[],lines=[],inspect=[],cues=[]))
    put(checks/'audio-review.json',dict(sha256=digest,inspect=[],lines=[dict(id='quiet',text='Well. No.',
        startSample=0,endSample=4800,wordsMatch=True,correlation=1,internalQuietMs=400)]))
    for name in ('pages.json','workprint-look.jpg','loudness.txt','master.csv','speech.csv',
                 'sequence-fixture.jpg','streams.json'):
        blob(checks/name)
    early=base/'work/early/night'
    early_sha=blob(early/'workprint.mp4')
    for name in ('candidate-engine.json','inputs/engine.json'):
        blob(early/name)
    put(early/'render.json',dict(movie=early_sha))
    for name in ('checks','audio-review'):
        put(early/f'checks/{name}.json',dict(sha256=early_sha))
    for i in range(3):
        blob(base/f'work/detail/full_{i:04}.png')
    cfg=load_config(root)
    cfg['verify']['script_command']=['sh',rel+'/run','{script}']
    plan=verifyplan.build(cfg,root,n,list(verifyplan.GROUPS))
    passed=[s['name'] for s in plan['steps'] if not s['skip']]
    index=dict(episode=n,sha256=digest,passed=passed,verified='synthetic fixture only',
               verification_inputs=production.verification_inputs(root,cfg,plan['steps']),
               sources=production.sources(root),evidence=production.evidence(root,digest))
    put(checks/'evidence-index.json',index)
    packet.write(root,n,cfg,production.proof(root))
    with (checks/packet.NOTES).open('a') as notes:
        notes.write('Watched and listened to twice.\n')


def install_cli(root):
    """Run CLI unit tests under a test-only checked template with a fixture checker."""
    tool=root.parent/'tools/corner'
    assert root.parent.name.startswith('corner-test-')
    for name in ('corner','corner.toml','release/corner-release'):
        shutil.copy2(TOOLS/name,tool/name)
    shutil.copytree(TOOLS/'tests',tool/'tests')
    checker=tool.parent/'video_check.py'
    shutil.copy2(TOOLS/'tests/fixtures/fake_video_check.py',checker)
    template=tool/'templates/directed-v1/release.toml'
    old=next(s for s in template.read_text().splitlines() if s.startswith('checker_shared = '))
    template.write_text(template.read_text().replace(old,f'checker_shared = "{checker}"'))
    for path in (tool/'cornerctl').rglob('*.py'):
        text=path.read_text()
        value=text.replace('/workspace/archive/python-corner/tools/video_check.py',str(checker))
        if value!=text:
            path.write_text(value)
    cfg=root.parent/'corner.toml'
    text=cfg.read_text()
    cfg.write_text(text.replace('/workspace/archive/python-corner/tools/corner/release/corner-release',str(tool/'release/corner-release')))


def bind_cli(root,n):
    dest=root.parent/'tools/corner'
    assert root.parent.name.startswith('corner-test-')
    env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(dest/'tests'),str(dest)]),CORNER_CONFIG=str(root.parent/'corner.toml'))
    code=('import sys; from pathlib import Path; from fixture_slot import stamped,bound_reports; '
          'n=int(sys.argv[1]); p=Path.cwd(); b=stamped(p,n); '
          'r=b/"release.toml"; r.write_text(r.read_text()+sys.argv[2]); bound_reports(p,n)')
    release=(root/f'episodes/part{n}/release.toml').read_text()
    extra='\n[[verify.reviews]]'+release.split('[[verify.reviews]]')[-1]
    subprocess.run([sys.executable,'-B','-P','-c',code,str(n),extra],cwd=root,check=True,env=env)
