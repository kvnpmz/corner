"""One local file map and one ZIP validator for preparation, restore and delivery."""
import hashlib, json, os, re, stat, zipfile
from pathlib import Path, PurePosixPath
from release import APPROVED, F, S, V, O, M, C, R, require, read, sha, verify_sources, ROOT
from storage import output, local
MANIFEST='input-manifest.json'
GUIDES=('FILMMAKING.md','PLAN_NEXT.md')
OPTIONAL=('AGENTS.md','PROMPT_TEMPLATE.md')
DOCS=('README.md','INDEX.md','SCRIPT.md','EPISODE.md')
def valid_name(s):
    p=PurePosixPath(s)
    require(p.parts and not p.is_absolute() and p.as_posix()==s and '..' not in p.parts
            and not any(c in s for c in ('\\','\x00','\n','\r',':')),'Unsafe path '+repr(s))
    return Path(s)
def files(d):
    local(d)
    require(d.is_dir(),d)
    for p in sorted(d.rglob('*')):
        require(not p.is_symlink(),p)
        if p.is_file() and not {'__pycache__','.hypothesis','.ruff_cache'} & set(p.parts) and p.suffix not in ('.pyo','.pyc'):
            yield p
def archive_path(arg):
    p=output(arg)
    require(p.parent==ROOT/O and re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]*\.zip',p.name),'Use a fresh ZIP under out/part10/')
    return p
def plan(archive):
    mapping={}
    def add(src,name=None):
        p=Path(src)
        key=str(valid_name(str(name or p.name)))
        require(key not in mapping, key)
        mapping[key]=str(p)
    add(M)
    for name in DOCS:add(Path('part10')/name)
    add('part10/storyboard')
    for s in GUIDES:add(s)
    for s in OPTIONAL:
        if local(s).is_file():add(s)
    for name in ['captions.srt','production_report.md','Picture-notes.pdf','contact_sheet.jpg',
                 'ending.mp4','comparisons','detail','verification','early','mixcheck.json',
                 'blender_import.json','source_hashes.json',archive,archive+'.sha256']:
        add(O/name)
    for name in ['approved','animation','articulation','cameras','performance','shots']:
        add(Path('part10')/(name+'.json'),'editorial/'+name+'.json')
    for name in ['audition.json','audition.wav']:
        add(O/name,'auditions/'+name)
    for name in ['isolated.txt','pitches.txt','auditions.txt']:
        add(V/name,'auditions/'+name)
    for item in read(O/'audition.json'):
        require(sha(local(item['path']))==item['sha256'],item['path'])
        add(item['path'],'auditions/takes/'+item['take']+'.wav')
    add('audio/part10','audio')
    add('media/cast_part10','models/cast_part10')
    add('media/part10','models/part10')
    return mapping
def links(mapping):
    names=set(mapping)|{'SHA256SUMS'}
    def check(url):
        valid_name(url)
        if url in names:return
        top,sep,inner=url.partition('/')
        if top=='verification' and inner in ('reproduction.json','restore.log',MANIFEST):return
        require(any(url.startswith(k+'/') and local(Path(v)/url[len(k)+1:]).is_file() for k,v in mapping.items()),'Missing destination '+url)
    checked=[]
    for name,src in mapping.items():
        valid_name(src)
        if name.endswith('.md'):
            for url in re.findall(r'\]\(([^)]+)\)',local(src).read_text()):
                check(url)
                checked.append([name,url])
        if not name.endswith(('.zip','.zip.sha256')):
            require(local(src).exists(),src)
    return checked
def released():
    verify_sources()
    require(read(V/'master.json')['sha256']==read(V/'checks.json')['sha256']==APPROVED,'Unverified master')
    require(read(V/'checks.json')['status']==read(V/'master.json')['status']=='pass','Master checks')
    require(read(V/'master.json')['source_hashes_sha256']==sha(S),'Release inventory')
    require(read(R/'native.json')['master']==APPROVED and read(R/'native.json')['frames_compared']>=566,'Native review')
    require(APPROVED in Path(GUIDES[0]).read_text() and Path(GUIDES[1]).read_text().startswith('Plan The Corner Part 11.'),'Update both guides first')
    for line in (R/'guides-final.sha256').read_text().splitlines():
        require(sha(local(line[66:]))==line[:64],'Guide changed')
def pack_files():
    names={Path(p) for p in read(S) if Path(p)!=M}
    names.update(files(Path('part10')))
    names.update(Path(k) for k in (*GUIDES,*OPTIONAL) if local(k).is_file())
    names.update([S,O/'Picture-notes.pdf',O/'production_report.md',O/'ending.mp4',O/'contact_sheet.jpg',O/'blender.log'])
    for sub in ['detail','checker','early','comparisons','candidate','verification']:
        names.update(files(O/sub))
    # Keep the working comparisons and edit history. Superseded full movies stay in the local vault.
    for j in ('01','02'):
        folder=O/'iterations'/j
        for p in files(folder):
            rel=p.relative_to(folder)
            if rel.parts[0] in ('audio','detail','candidate','candidate.mp4','audition.wav'):continue
            names.add(p)
    for k in ['input-manifest.json','reproduction.json','restore.log']:
        names.discard(V/k)
    require(M not in names and C not in names,'Movie travels separately')
    require(not any(p.parts[0] in ('engine','part9','shared') for p in names),'Unpinned archive')
    for p in sorted(names):
        valid_name(str(p))
        require(local(p).is_file(),p)
        yield p
def unique(pairs):
    require(len(pairs)==len(dict(pairs)),'Duplicate manifest entries')
    return dict(pairs)
def inventory(z):
    names=z.namelist()
    require(len(set(names))==len(names) and MANIFEST in names,'Invalid ZIP inventory')
    for info in z.infolist():
        valid_name(info.filename)
        require(not info.is_dir() and stat.S_IFMT(info.external_attr>>16) in (0,stat.S_IFREG)
                and info.orig_filename==info.filename and not info.flag_bits&1,'Invalid ZIP member '+info.filename)
    data=z.read(MANIFEST)
    record=json.loads(data,object_pairs_hook=unique)
    require(isinstance(record,dict) and set(names)==set(record)|{MANIFEST} and MANIFEST not in record,'File list mismatch')
    require(all(re.fullmatch('[a-f0-9]{64}',val) for val in record.values()),'Invalid SHA-256')
    require(str(M) not in record and str(C) not in record and not any(s.startswith(('engine/','shared/','part9/')) for s in names),'Restore must be independent')
    return data,record
def verify_zip(z,compare=False):
    data,record=inventory(z)
    for k,h in record.items():
        with z.open(k) as stream:
            require(hashlib.file_digest(stream,'sha256').hexdigest()==h,k)
        if compare: require(sha(local(k))==h,'Stale package member '+k)
    return data,record
