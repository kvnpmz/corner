"""Publish a single immutable local directory after the isolated reproduction succeeds."""
from publication import *
from release import seal, protect
import subprocess, sys, shutil, tempfile

def assemble():
    require(len(sys.argv)==1,'Use the fixed delivery location')
    dest=output(O/'delivery')
    require(not dest.exists() and dest.parent==ROOT/O,'Preserve the released delivery')
    released()
    rep=read(V/'reproduction.json')
    require(rep['status']=='identical' and rep['sha256']==rep['isolated_sha256'],'Rebuild first')
    require(sha(V/'restore.log')==rep['restore_log_sha256'],'Stale restore log')
    require(rep['approved_sha256']==rep['candidate_sha256']==sha(M)==APPROVED,'Wrong release proof')
    for k,h in rep['sha256'].items():require(sha(local(k))==h,k)
    archive=archive_path(O/rep['archive'])
    require(sha(archive)==rep['archive_sha256'],'Changed archive')
    require(Path(str(archive)+'.sha256').read_text()==f"{rep['archive_sha256']}  {archive.name}\n",'Wrong sidecar')
    protect()
    with zipfile.ZipFile(archive) as z:
        data,record=verify_zip(z,compare=True)
        require(hashlib.sha256(data).hexdigest()==rep['input_manifest_sha256'] and len(record)==rep['inputs_verified'],'Package differs from restoration')
        for k in (*GUIDES,*OPTIONAL):
            require((k in record)==local(k).is_file(),'Guide availability changed')
            if k in record:require(z.read(k)==local(k).read_bytes(),'Guide differs '+k)
        require(set(record)==set(map(str,pack_files())),'Release input list drift')
    (V/MANIFEST).write_bytes(data)
    for k in (V/MANIFEST,V/'restore.log',V/'reproduction.json'):k.chmod(0o444)
    mapping=plan(archive.name)
    recorded=read(R/'delivery-map.json')
    require(mapping==recorded['files'] and links(mapping)==recorded['links'],'Outdated delivery map')
    with tempfile.TemporaryDirectory(dir=O,prefix='.delivery-') as job:
        folder=output(Path(job)/'delivery')
        folder.mkdir()
        hashes={}
        for name,src in mapping.items():
            source=local(src)
            items=files(source) if source.is_dir() else [source]
            for p in items:
                local(p)
                rel=valid_name(name)
                if p!=source:rel=rel/p.relative_to(source)
                dst=output(folder/rel)
                require(dst.is_relative_to(folder) and not dst.exists(),dst)
                dst.parent.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(p,dst)
                h=sha(dst)
                require(h==sha(p),'Copy error '+str(p))
                hashes[rel.as_posix()]=h
        for k in GUIDES:
            require(hashes[k]==record[k]==sha(k),k)
        require(hashes[archive.name]==rep['archive_sha256'] and hashes[M.name]==APPROVED,'Final copy mismatch')
        with (folder/'SHA256SUMS').open('x') as out:
            for k in sorted(hashes):out.write(hashes[k]+'  '+k+'\n')
        for name,url in recorded['links']:
            link=folder/valid_name(url)
            require(link.resolve().is_relative_to(folder) and link.is_file(),(name,url))
        require(set(hashes)|{'SHA256SUMS'}=={str(f.relative_to(folder)) for f in files(folder)},'Unlisted files')
        subprocess.run(['sha256sum','--check','--quiet','SHA256SUMS'],cwd=folder,check=True)
        seal(folder)
        require(not dest.exists(),'Concurrent release')
        folder.rename(dest)
    print('DELIVERED',len(hashes),'files and',len(recorded['links']),'checked links',dest)
if __name__=='__main__':assemble()
