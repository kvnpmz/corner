"""Write a new production ZIP, stream-verify it and publish by exclusive link."""
import tempfile, sys
from publication import *
from release import identity

def build():
    require(len(sys.argv)==2,'Use pack out/part10/NAME.zip')
    zpath=archive_path(sys.argv[1])
    side=output(str(zpath)+'.sha256')
    require(not zpath.exists() and not side.exists(),'Choose a fresh name')
    released()
    require(identity()==read(S),'Source inventory differs')
    mapping=plan(zpath.name)
    recorded=read(R/'delivery-map.json')
    require(recorded['files']==mapping and recorded['links']==links(mapping),'Update the delivery map before packing')
    require(read(R/'after-guides.json')['protected_releases']=='all match','Incomplete preservation')
    with tempfile.TemporaryDirectory(dir=O,prefix='.pack-') as td:
        tmp=Path(td)/'production.zip'
        with zipfile.ZipFile(tmp,'x',zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
            hashes={}
            for p in pack_files():
                hashes[str(p)]=sha(p)
                z.write(p,str(p),compress_type=zipfile.ZIP_STORED if p.suffix.lower() in ('.png','.jpg','.mp4','.pdf','.gz') else zipfile.ZIP_DEFLATED)
            z.writestr(MANIFEST,json.dumps(hashes,indent=1,sort_keys=True)+'\n')
        with zipfile.ZipFile(tmp) as z:
            data,record=verify_zip(z,compare=True)
            require(record==hashes,'Inventory mismatch')
        h=sha(tmp)
        tmp.chmod(0o444)
        os.link(tmp,zpath)
        with side.open('x') as out:
            out.write(f'{h}  {zpath.name}\n')
        side.chmod(0o444)
        print('PACKED',len(record),zpath,zpath.stat().st_size,h)
if __name__=='__main__':build()
