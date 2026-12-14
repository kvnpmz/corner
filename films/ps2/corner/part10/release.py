"""Approval for this edition only. Fail closed on changed bytes or a missing snapshot."""
import os, sys, json, shutil, tempfile, hashlib, subprocess
from pathlib import Path
from storage import output, local, ROOT

APPROVED = "95df0b345d82a5a6d42dc4ee152ba9c6a6c66299fc0c571b4ef33b92933f1dac"
ENGINE_LIST = "49c630256d4ff6362f88fbe877d6ca3304a6974e58824b759c190e8d85f771f1"
PRIMARY = Path('/workspace/films/ps2/corner')
O=Path('out/part10')
V=O/'verification'
R=V/'release'
F=Path('part10/frozen')
C=O/'candidate.mp4'
M=Path('out/part10.mp4')
S=O/'source_hashes.json'
def sha(p):
    with open(p,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
    return json.loads(Path(p).read_text())
def new(p,data):
    with open(p,'x') as f:
        json.dump(data,f,indent=2,sort_keys=True)
        f.write('\n')
def require(test,reason):
    if not test:
        raise ValueError(reason)
def tree(d):
    local(d)
    require(d.is_dir(),'Missing directory '+str(d))
    files={}
    for p in sorted(d.rglob('*')):
        require(not p.is_symlink() and (p.is_file() or p.is_dir()),str(p))
        if p.is_file():
            files[p.relative_to(d).as_posix()]=sha(p)
    return files
def engine_manifest():
    p=V/'candidate-engine.json'
    require(sha(p)==ENGINE_LIST,'Unrecognized candidate engine manifest')
    return read(p)
def verify_snapshot():
    require(sha(F/'manifest.json')==ENGINE_LIST,'Changed engine inventory')
    require(tree(F/'engine')==engine_manifest(),'Frozen engine differs from candidate')
    require(not any(p.stat().st_mode & 0o222 for p in [F,*F.rglob('*')]),'Snapshot must be read only')
def seal(root):
    for p in [*root.rglob('*'),root]:
        p.chmod(0o555 if p.is_dir() else 0o444)
def selected():
    report=read(O/'candidate/checks.json')
    require(report['status']=='pass' and report['sha256']==APPROVED and report['frames']==1702,'Unchecked candidate')
    require((O/'candidate.sha256').read_bytes()==f'{APPROVED}  {C}\n'.encode() and sha(local(C))==APPROVED,'Candidate does not match approval')
    require(read(V/'opening.json')['movie']==APPROVED and read(O/'detail/frames.json')['sha256']==APPROVED,'Stale review evidence')
    require(read(V/'review-checks.json')['candidate']==APPROVED,'Stale approval input')
def artifacts():
    paths=[M,O/'candidate.sha256',O/'blender_import.json',V/'blender_food.json',O/'captions.srt',O/'mixcheck.json',V/'captions.json']
    paths += [Path('part10')/(k+'.json') for k in ('shots','performance','articulation','animation','cameras')]
    paths += sorted(Path('part10/storyboard').glob('STORYBOARD.*'))
    for folder in ('media/part10','media/cast_part10','audio/part10'):
        paths.extend(sorted(p for p in Path(folder).glob('*') if p.suffix in ('.glb','.json','.wav')))
    return sorted(set(paths))
def identity():
    from prepare import inputs
    require(Path(os.environ['CORNER_ENGINE'])==ROOT/F/'engine','Production must use the sealed snapshot')
    # Distribution scripts, guides and evidence are covered by the final ZIP inventory.
    files=set(p for p in inputs() if p.name not in {'package.py','rebuild.py','deliver.py','publication.py'})
    files.update(artifacts())
    files.update(Path('part10/storyboard').glob('initial.*'))
    files.update([V/'candidate-engine.json',F/'manifest.json',O/'audition.wav'])
    return {str(p):sha(local(p)) for p in sorted(files)}
def verify_sources():
    require(sha(output(M))==APPROVED,'Wrong master')
    verify_snapshot()
    expected=read(S)
    for k,h in expected.items():
        require(sha(local(k))==h,k)
    require(expected[str(M)]==APPROVED,'Unapproved release inventory')
def promote():
    selected()
    require(not output(M).exists() and not output(S).exists(),'No clobber')
    engine_manifest()
    if ROOT==PRIMARY:
        require(not local(F).exists(),'A snapshot already exists')
        require(tree(Path('engine'))==engine_manifest(),'Live engine changed after review')
        require(read(R/'live.json')['paths']['registry']=='engine/registry.py','Missing live proof')
        # Preserve the reviewed versions of the five adapters updated for the master.
        for k,h in read(R/'before-promotion.json').items():
            q=R/'review-tools'/Path(k).name
            require(sha(q if q.exists() else local(k))==h,k)
        with tempfile.TemporaryDirectory(dir='part10',prefix='.seal-') as job:
            d=Path(job)/'snapshot'
            d.mkdir()
            shutil.copytree('engine',d/'engine',copy_function=shutil.copyfile)
            shutil.copyfile(V/'candidate-engine.json',d/'manifest.json')
            require(tree(d/'engine')==tree(Path('engine'))==engine_manifest(),'Snapshot mismatch')
            seal(d)
            d.rename(F)
    else:
        require(Path('input-manifest.json').is_file() and not Path('engine').exists(),'Restore only from the isolated package')
    verify_snapshot()
    selected()
    with tempfile.TemporaryDirectory(dir=O,prefix='.promote-') as job:
        tmp=Path(job)/'movie'
        shutil.copyfile(C,tmp)
        require(sha(tmp)==APPROVED,'Promotion copy changed')
        tmp.chmod(0o444)
        os.link(tmp,M)
    require(sha(M)==sha(C)==APPROVED,'Promotion mismatch')
    print('PROMOTED',M,APPROVED,'sealed engine files',len(engine_manifest()),flush=True)
def record():
    selected()
    verify_snapshot()
    require(sha(M)==APPROVED,'Wrong master')
    new(S,identity())
    S.chmod(0o444)
    verify_sources()
    print('SOURCE IDENTITY',sha(S),len(read(S)))

def protect():
    """Only historical editions are required to remain fixed. Track both guides explicitly."""
    if ROOT!=PRIMARY:
        require(not any(Path(p).exists() for p in ['part9','engine','shared','out/part9.mp4']),'Historical/live tree present')
        print('Isolated tree contains no past releases or root engine')
        return
    matches=0
    diff={}
    old=read(V/'preservation.json')
    for line in (V/'protected.sha256').read_text().splitlines():
        h,k=line[:64],Path(line[66:]).as_posix()
        current=sha(k)
        if current!=h:
            diff[k]={'original':h,'observed':current}
        else:
            matches+=1
    allowed=old['mismatches']
    require(set(allowed)=={'PLAN_NEXT.md'},'Unexpected starting difference')
    require(sha('out/part9.mp4')==old['part9']=='172398039a25baa5296a5e92fd0718f263747edf73628d134f34b92c8c74b03d','Part 9 mismatch')
    guides=R/'guides-final.sha256'
    if guides.exists():
        subprocess.run(['sha256sum','-c',guides],check=True)
        require(set(diff)=={'PLAN_NEXT.md','FILMMAKING.md'},diff)
        name='after-guides'
    else:
        require(diff==allowed,diff)
        name='at-promotion'
    proof=dict(approved=APPROVED,matches=matches,baseline_count=old['baseline_files'],differences=diff,
               part9=old['part9'],protected_releases='all match')
    (R/(name+'.json')).write_text(json.dumps(proof,indent=2)+'\n')
    print('HISTORY',matches,'matches. Recorded guide differences',list(diff))
def final():
    verify_sources()
    require(identity()==read(S),'Source file set changed')
    check=read(V/'checks.json')
    require(check['file']==str(M) and check['status']=='pass' and check['sha256']==APPROVED,'Unverified master')
    for filename,key in [('eyes','movie_sha256'),('encoded-dialogue','movie_sha256'),('opening','movie'),('sightlines','sha256')]:
        require(read(V/(filename+'.json'))[key]==APPROVED,filename)
    require(read(O/'detail/frames.json')['sha256']==APPROVED,'Decode from another cut')
    require(read(R/'live.json')['rgb']==read(R/'frozen.json')['rgb'],'Raw render comparison')
    require(read('part10/shots.json')==read('part10/storyboard/STORYBOARD.json'),'Edit')
    for f in ('framehash.txt','master.csv','speech.csv','contact_sheet.jpg'):
        require(sha(V/f if f!='contact_sheet.jpg' else O/f)==sha(O/'candidate'/f),'Candidate to master comparison '+f)
    for k in ('normal','deep'):
        require((R/(k+'.log')).read_text().startswith('PASS part10 '),k)
    data={'file':str(M),'sha256':APPROVED,'source_hashes_sha256':sha(S),'engine_manifest_sha256':ENGINE_LIST,
          'compared_frames':len(read(R/'frozen.json')['rgb']),'decoded_frames':check['frames'],
          'engine':str(F/'engine'),'status':'pass','guide_state':'See release/guides-before.sha256 and guides-final.sha256'}
    (V/'master.json').write_text(json.dumps(data,indent=2)+'\n')
    print('PASS master',APPROVED,flush=True)
if __name__=='__main__':
    require(__debug__ and Path.cwd()==ROOT,'Run with part10/run from project')
    {'promote':promote,'record':record,'validate':verify_sources,'protect':protect,'final':final}[sys.argv[1]]()
