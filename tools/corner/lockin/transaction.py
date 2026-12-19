"""Journal exact before and after images, including Git trees and refs."""
from contextlib import contextmanager
from pathlib import Path
import hashlib
import json
import os
import stat
import subprocess
import tempfile
from .inventory import canonical, fingerprint


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def fsync(folder):
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def safe(root, name):
    p = root/name
    check(name and str(Path(name))==name and not Path(name).is_absolute()
          and not set(Path(name).parts).intersection({'.git','..'}) and p!=root
          and p.resolve()==p and p.is_relative_to(root), f'unsafe path {name}')
    for parent in p.parents:
        if parent.exists():
            check(parent.stat().st_dev==root.stat().st_dev, f'cross-device {name}')
            break
    return p


def image(path):
    if not os.path.lexists(path):
        return None
    s = path.lstat()
    check(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and path.resolve()==path, f'unsafe file {path}')
    with path.open('rb') as f:
        sha = hashlib.file_digest(f,'sha256').hexdigest()
    return dict(sha256=sha, mode=stat.S_IMODE(s.st_mode), uid=s.st_uid, gid=s.st_gid)


def publish(path, data, before=None, mode=0o600, owner=None):
    check(path.resolve()==path and image(path)==before, f'conflict {path}')
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp = tempfile.mkstemp(dir=path.parent,prefix='.lockin-')
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(data)
            f.flush()
            if owner:
                os.fchown(fd,*owner)
            os.fchmod(fd,mode)
            os.fsync(fd)
        check(image(path)==before, f'concurrent edit {path}')
        if before is None:
            os.link(tmp,path)
            os.unlink(tmp)
        else:
            os.replace(tmp,path)
        fsync(path.parent)
        check(image(path)['sha256']==hashlib.sha256(data).hexdigest(),f'failed write {path}')
    finally:
        Path(tmp).unlink(missing_ok=True)


def save(folder, name, value):
    path = safe(folder,name)
    data = canonical(value)+b'\n'
    if image(path) is None:
        publish(path,data)
    else:
        check(path.read_bytes()==data,f'changed record {name}')


class Log:
    def __init__(self, folder, crash=lambda op: None):
        self.file = safe(folder,'journal.jsonl')
        self.records = []
        self.crash = crash
        if image(self.file):
            for line in self.file.read_bytes().splitlines(keepends=True):
                row = json.loads(line)
                check(row['previous']==self.tail() and line==canonical(row)+b'\n','damaged journal')
                self.records.append(row)
        self.pos = 0

    def tail(self):
        return fingerprint(self.records[-1]) if self.records else None

    def record(self, **fields):
        row = dict(previous=self.tail(),**fields)
        fd = os.open(self.file,os.O_CREAT|os.O_APPEND|os.O_NOFOLLOW|os.O_WRONLY,0o600)
        with os.fdopen(fd,'ab') as f:
            f.write(canonical(row)+b'\n')
            f.flush()
            os.fsync(fd)
        fsync(self.file.parent)
        self.records.append(row)

    def operation(self, name, old, new, current, write):
        entry = dict(op=name,before=old,after=new)
        fresh = self.pos == len(self.records)
        if fresh:
            check(current()==old, f'unexpected initial state {name}')
            self.record(event='intent',**entry)
        row = self.records[self.pos]
        check(row==dict(previous=row['previous'],event='intent',**entry),f'wrong operation {name}')
        self.pos += 1
        if self.pos < len(self.records):
            done = self.records[self.pos]
            check(done==dict(previous=done['previous'],event='done',op=name),f'bad completion {name}')
            self.pos += 1
            return
        if current()!=new:
            check(current()==old, f'conflict {name}')
            write()
            self.crash(name)
        check(current()==new, f'postimage {name}')
        self.record(event='done',op=name)
        self.pos += 1


class Transaction:
    def __init__(self, root, folder, env, guard, crash=lambda op: None):
        self.root, self.home, self.env = root, folder, env
        self.log = Log(folder,crash)
        self.guard = guard

    def git(self,*args,**overrides):
        proc = subprocess.run(['git','-c','safe.directory='+str(self.root),'-c','core.hooksPath=/dev/null',
                               *args],cwd=self.root,env=dict(self.env,**overrides),capture_output=True)
        check(proc.returncode==0, f'git {args[0]}: {os.fsdecode(proc.stderr)[:250]}')
        return os.fsdecode(proc.stdout).rstrip('\n')

    def file(self, prefix, name, old, new):
        p = safe(self.root,name)
        def write():
            self.guard()
            check(image(p)==old,f'edit {name}')
            if new is None:
                p.unlink()
                fsync(p.parent)
            else:
                source = safe(self.home,'objects/'+new['sha256'])
                check(image(source)['sha256']==new['sha256'],f'bad recovery object {name}')
                publish(p,source.read_bytes(),old,new['mode'],(new['uid'],new['gid']))
        self.log.operation(prefix+'/'+name,old,new,lambda:image(p),write)

    def ref(self, prefix, name, old, new):
        check(name=='refs/heads/main' or name.startswith('refs/tags/'),name)
        check(name=='refs/heads/main' or not old or not new or old==new, f'tag collision {name}')
        def current():
            return self.git('for-each-ref','--format=%(objectname)', name) or None
        def write():
            self.guard()
            if new is None:
                self.git('update-ref','--no-deref','-d',name,old)
            else:
                self.git('update-ref','--no-deref',name,new,old or '0'*40)
        self.log.operation(prefix+'/'+name,old,new,current,write)

    def index(self):
        return self.git('ls-files','--stage','-z')

    def tree_index(self, tree):
        return ''.join(line.split(' ',1)[0]+' '+line.split(' ',2)[2].split('\t')[0]+' 0\t'
                       +line.split('\t',1)[1]+'\0' for line in self.git('ls-tree','-rz',tree).split('\0') if line)

    def prepare(self,prefix,parent,message,files,tracked):
        # Derive a reproducible child from its actual parent. Never stage the work tree.
        with tempfile.TemporaryDirectory(dir=self.home) as temp:
            env = dict(GIT_INDEX_FILE=str(Path(temp)/'index'))
            self.git('read-tree',parent,**env)
            changed = []
            for name,meta in sorted(files.items()):
                safe(self.root,name)
                if meta is None or name not in tracked:
                    self.git('update-index','--force-remove','--',name,**env)
                else:
                    blob = safe(self.home,'objects/'+meta['sha256'])
                    check(image(blob)['sha256']==meta['sha256'], f'bad object {name}')
                    oid = self.git('hash-object','-w','--',str(blob))
                    mode = '100755' if meta['mode']&0o111 else '100644'
                    self.git('update-index','--add','--cacheinfo',mode,oid,name,**env)
                changed.append(name)
            tree = self.git('write-tree',**env)
            names = self.git('diff','--cached','--no-renames','--name-only','-z',parent,**env)
            check(sorted(names.rstrip('\0').split('\0'))==sorted(changed),f'unexpected staged paths {prefix}')
            date = str(int(self.git('show','-s','--format=%ct',parent))+1)+' +0000'
            commit = self.git('commit-tree',tree,'-p',parent,'-m',message,
                              GIT_AUTHOR_DATE=date,GIT_COMMITTER_DATE=date,**env)
            check(self.git('rev-parse',commit+'^')==parent and self.git('rev-parse',commit+'^{tree}')==tree,
                  'wrong commit')
            return commit

    def advance(self,prefix,parent,commit,files):
        before = self.tree_index(parent)
        after = self.tree_index(commit)
        def refresh():
            self.guard()
            check(self.git('rev-parse','HEAD')==commit and self.index()==before,'index conflict')
            self.git('restore','--staged','--source='+commit,'--',*sorted(files))
        self.ref(prefix,'refs/heads/main',parent,commit)
        self.log.operation(prefix+'/index',fingerprint(before),fingerprint(after),
                           lambda:fingerprint(self.index()),refresh)
