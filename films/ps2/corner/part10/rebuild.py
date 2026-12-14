"""Extract and rebuild a locked package with the bundled checker and no voice generation."""
import os, sys, json, shutil, tempfile, subprocess as sp, hashlib, time, zipfile
from pathlib import Path
from release import APPROVED, F, S, V, O, M, C, R, require, read, sha, verify_sources, ROOT, artifacts, seal
from publication import inventory, MANIFEST, archive_path, valid_name
from storage import output

def unpack(arc,root):
    require(not any(root.iterdir()),'Restore needs an empty directory')
    with zipfile.ZipFile(arc) as z:
        data,record=inventory(z)
        (root/MANIFEST).write_bytes(data)
        for key,h in record.items():
            dest=root/valid_name(key)
            dest.parent.mkdir(parents=True,exist_ok=True)
            with z.open(key) as src,dest.open('xb') as f:
                shutil.copyfileobj(src,f,1024*1024)
            require(sha(dest)==h,'Extraction error '+key)
    require({str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}==set(record)|{MANIFEST},'Incomplete extraction')
    for p in (M,C,Path('engine'),Path('part9'),Path('shared'),Path('part10/core')):
        require(not (root/p).exists(),p)
    require(read(root/S)[str(M)]==APPROVED,'Wrong edition')
    seal(root/F)
    return data,record

def run():
    os.chdir(ROOT)
    require(len(sys.argv)==2,'Use python3 part10/rebuild.py out/part10/NAME.zip')
    archive=archive_path(sys.argv[1])
    verify_sources()
    archive_hash=sha(archive)
    require(Path(str(archive)+'.sha256').read_text()==f'{archive_hash}  {archive.name}\n','Archive checksum mismatch')
    require(not (O/'delivery').exists(),'A delivery already exists')
    work=Path(tempfile.mkdtemp(dir=output(O),prefix='corner-10-restore-'))
    print('Isolated root',work,flush=True)
    t0=time.monotonic()
    data,record=unpack(archive,work)
    print('Verified',len(record),'input files',flush=True)
    keys=set(artifacts())|{S,V/'framehash.txt',V/'master.csv',V/'speech.csv',V/'eyes.json',
            V/'encoded-dialogue.json',V/'sightlines.json',V/'opening.json',V/'opening.png',
            O/'contact_sheet.jpg',O/'comparisons/eyes.png',O/'detail/frames.json',V/'master.json',R/'frozen.json'}
    keys.update((O/'detail'/p.name) for p in (O/'detail').glob('run-*.jpg'))
    keys.update(O/'detail'/f'{i:04d}.png' for i in read(O/'detail/frames.json')['native'])
    orig={str(k):sha(k) for k in sorted(keys)}
    for k,h in orig.items():
        require(k==str(M) or record[k]==h,'Package disagrees with original '+k)
        (work/k).unlink(missing_ok=True)
    # Discard earlier proof outputs so all render, editorial, mix and asset products must be built.
    for folder in (O/'candidate',O/'detail',Path('media/cast_part10'),Path('media/part10'),Path('audio/part10')):
        shutil.rmtree(work/folder)
    for k in (V/'checks.json',V/'streams.json',V/'normal.log',V/'deep.log',V/'unit.log',V/'exhaustive.log',
            V/'smoke.log',R/'normal.log',R/'deep.log',R/'verify.log',V/'candidate-engine.json',O/'blender.log',
            V/'host.json',V/'models.log',V/'loudness.txt',Path('part10/storyboard/Illustrated.pdf'),O/'Picture-notes.pdf'):
        (work/k).unlink(missing_ok=True)
    require(not any((work/k).exists() for k in keys),'Derived inputs remain')
    temp=work/O/'tmp'
    temp.mkdir(exist_ok=True,parents=True)
    env={k:os.environ[k] for k in ['PATH','LANG','XDG_RUNTIME_DIR'] if k in os.environ}
    env.update(HOME=str(temp),TMPDIR=str(temp),XDG_CACHE_HOME=str(temp/'cache'),PYTHONNOUSERSITE='1',
               PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',HF_HUB_OFFLINE='1',UV_OFFLINE='1',
               PYTHONUNBUFFERED='1',PIP_NO_INDEX='1')
    env['PATH']='/workspace/venv/bin:'+env['PATH']
    logpath=work/'restore.log'
    with logpath.open('x') as log:
        print('Archive',archive.name,archive_hash,'verified',len(record),'inputs',file=log)
        print('Independent work directory',work,'cleared',len(keys),'deterministic targets',file=log)
        print('Environment',json.dumps(env),file=log)
        def invoke(*cmd):
            print('RUN',*cmd,flush=True)
            print('\nRUN',*cmd,file=log,flush=True)
            sp.run(cmd,cwd=work,env=env,stdout=log,stderr=sp.STDOUT,check=True)
        invoke('bash','build_part10.sh')
        rebuilt=sha(work/C)
        require((work/O/'candidate.sha256').read_text()==f'{rebuilt}  {C}\n','Incorrect candidate sidecar')
        print('Before isolated promotion',rebuilt,'approved',APPROVED,file=log,flush=True)
        require(rebuilt==APPROVED,'Rebuild differs. No isolated promotion.')
        invoke('bash','build_part10.sh','promote')
        invoke('bash','build_part10.sh','verify')
        checker=O/'checker/tools/video_check.py'
        proc=sp.run(['python3',str(checker),'part10','--root',str(work),'--force'],
                    cwd=work,env=env,capture_output=True,text=True)
        print(proc.stdout,proc.stderr,file=log)
        require(proc.returncode==0 and proc.stdout.startswith('PASS part10 '),'Bundled checker failed')
        preflights={str(q):(work/q).read_text().strip() for q in (V/'normal.log',V/'deep.log',R/'normal.log',R/'deep.log')}
        require(all(s.startswith('PASS part10 ') for s in preflights.values()),'Missing isolated pass')
        host=read(work/V/'host.json')
        require(all(Path(q).is_relative_to(work/F/'engine') for q in host['modules'].values()),'Foreign engine')
        require(not (work/'engine').exists() and read(work/V/'checks.json')['status']=='pass','Independence or checker failed')
        actual={k:sha(work/k) for k in orig}
        errors=[k for k in orig if actual[k]!=orig[k]]
        require(sha(archive)==archive_hash and sha(work/M)==sha(M)==APPROVED,'Locked bytes disagree')
        print('Compared',len(orig),'targets. Differences',errors,file=log,flush=True)
        require(not errors,errors)
    result=dict(status='identical',approved_sha256=APPROVED,candidate_sha256=rebuilt,
        archive=archive.name,archive_sha256=archive_hash,input_manifest_sha256=hashlib.sha256(data).hexdigest(),
        inputs_verified=len(record),workdir=str(work),preflight=proc.stdout.strip(),passes=preflights,
        engine_paths=host['modules'],artifact_count=len(orig),sha256=orig,isolated_sha256=actual,
        restore_log_sha256=sha(logpath),rebuilt_seconds=round(time.monotonic()-t0,2))
    (V/'restore.log').write_bytes(logpath.read_bytes())
    (V/'reproduction.json').write_text(json.dumps(result,indent=2)+'\n')
    print('IDENTICAL',APPROVED,len(orig),'artifacts',result['rebuilt_seconds'],'seconds')
if __name__=='__main__':run()
