"""Only synthetic files, Git metadata and locks in newly allocated directories."""
import contextlib
import fcntl
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from lock_in import ENV, available, quiet, git
from .transaction import Transaction, publish, image, safe, check


class Interrupted(BaseException):
    pass


class Safety(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir='/tmp',prefix='lockin-fault-')
        self.addCleanup(self.tmp.cleanup)
        home = Path(self.tmp.name)
        self.repo,self.audit,self.locks = (home/p for p in ('repo','audit','locks'))
        for p in self.repo,self.audit,self.locks:
            p.mkdir()
        self.git('init','-q','-b','main')
        self.git('config','user.name','fixture')
        self.git('config','user.email','fixture@localhost')
        publish(self.repo/'base',b'base')
        publish(self.repo/'prompt',b'untouched')
        self.git('add','--','base')
        self.git('commit','-qm','root')
        self.head = self.git('rev-parse','HEAD')
        self.original = image(self.repo/'base')
        self.updated = self.store(b'updated')
        self.store(b'base')
        self.other = self.store(b'extra')

    def git(self,*args):
        return git(*args,root=self.repo)

    def store(self,data):
        import hashlib
        p = self.audit/'objects'/hashlib.sha256(data).hexdigest()
        publish(p,data)
        return image(p)

    def publish(self,where='',reverse=False):
        def crash(op):
            if op==where:
                raise Interrupted()
        t = Transaction(self.repo,self.audit,ENV,lambda:quiet(self.repo,self.locks),crash)
        parent=self.head
        for phase in ('one','undo') if reverse else ('one',):
            changes={'base':self.updated,'extra':self.other}
            original={'base':self.original,'extra':None}
            if phase=='undo':
                changes,original=original,changes
            commit=t.prepare(phase,parent,phase,changes,changes)
            for name,meta in changes.items():
                t.file(phase,name,original[name],meta)
            t.advance(phase,parent,commit,changes)
            old,new=(None,commit) if phase=='one' else (parent,None)
            t.ref(phase,'refs/tags/lockin-1',old,new)
            parent=commit
        self.assertEqual(t.index(),t.tree_index(parent))
        self.assertEqual(self.git('rev-parse','HEAD'),parent)
        self.assertEqual((self.repo/'prompt').read_bytes(),b'untouched')
        return parent

    def test_interrupted_and_repeated(self):
        for phase in ('one','undo'):
            for op in ('base','extra','refs/heads/main','index','refs/tags/lockin-1'):
                with self.assertRaises(Interrupted):
                    self.publish(phase+'/'+op,phase=='undo')
            self.assertEqual(self.publish(reverse=phase=='undo'),self.publish(reverse=phase=='undo'))
        self.assertEqual(image(self.repo/'base'),self.original)
        self.assertEqual(self.git('status','--porcelain'),'?? prompt')
        self.assertFalse(self.git('tag'))

    def test_conflict(self):
        with self.assertRaises(Interrupted):
            self.publish('one/base')
        (self.repo/'base').write_text('other')
        with self.assertRaises(ValueError):
            self.publish()
        self.assertEqual((self.repo/'base').read_text(),'other')

    def test_paths(self):
        (self.repo/'link').symlink_to(self.audit)
        for name in ('link/file','../prompt','/tmp','./base','.git/index','a//b'):
            with self.assertRaises(ValueError):
                safe(self.repo,name)
        os.link(self.repo/'base',self.repo/'alias')
        with self.assertRaises(ValueError):
            image(self.repo/'base')

    def test_busy(self):
        from lock_in import Stop
        with available(self.locks,True):
            with self.assertRaises(Stop),available(self.locks):
                pass
        (self.locks/'part19.job.json').write_text('{"status":"running"}')
        with self.assertRaises(Stop):
            quiet(self.repo,self.locks)

    def test_prompt(self):
        from lock_in import Stop
        p=self.repo/'corner/next'
        p.mkdir(parents=True)
        (p/'PROMPT.md').touch()
        quiet(self.repo,self.locks)
        (p/'ignored.mp4').touch()
        with self.assertRaises(Stop):
            quiet(self.repo,self.locks)

    def test_backup(self):
        (self.audit/'objects'/self.updated['sha256']).write_bytes(b'other')
        with self.assertRaises(ValueError):
            self.publish()
        self.assertEqual(self.git('rev-parse','HEAD'),self.head)

    def test_space(self):
        with patch('os.fsync',side_effect=OSError(28,'no space')):
            with self.assertRaises(OSError):
                publish(self.repo/'base',b'edit',self.original)
        self.assertEqual(image(self.repo/'base'),self.original)

    def test_existing_tag(self):
        self.git('tag','lockin-1')
        with self.assertRaises(ValueError):
            Transaction(self.repo,self.audit,ENV,lambda:None).ref('one','refs/tags/lockin-1',None,'f'*40)
        self.assertEqual(self.git('rev-parse','lockin-1'),self.head)

    def test_bad_digest(self):
        from .migration import retrieve
        for bad in ('../work','abc','f'*64):
            with self.assertRaises((OSError,ValueError)):
                retrieve(self.repo,bad)
        self.assertEqual(self.head,self.git('rev-parse','HEAD'))

    def test_stale_parent(self):
        t=Transaction(self.repo,self.audit,ENV,lambda:None)
        self.git('commit','-qm','independent','--allow-empty')
        other=self.git('rev-parse','HEAD')
        with self.assertRaises(ValueError):
            t.ref('one','refs/heads/main',self.head,'0'*40)
        self.assertEqual(self.git('rev-parse','HEAD'),other)

    def test_staged_edit(self):
        t=Transaction(self.repo,self.audit,ENV,lambda:None)
        self.git('add','--','prompt')
        before=t.index()
        self.assertNotEqual(t.tree_index(self.head),before)
        with self.assertRaises(ValueError):
            t.log.operation('one/index',t.tree_index(self.head),'other',t.index,
                            lambda:self.fail('should not publish'))
        self.assertEqual(t.index(),before)

    def test_partial_delivery(self):
        from lock_in import release
        for name in ('archive/corner/part18','corner/films'):
            (self.repo/name).mkdir(parents=True)
        with self.assertRaises(FileNotFoundError):
            release(self.repo)
        self.assertFalse(any((self.repo/'corner/films').iterdir()))

    def test_changed_prompt(self):
        from .migration import active
        before=active(self.repo)
        publish(self.repo/'corner/next/PROMPT.md',b'already written')
        t=Transaction(self.repo,self.audit,ENV,lambda:check(active(self.repo)==before,'new prompt'))
        with self.assertRaises(ValueError):
            t.file('one','base',self.original,self.updated)
        self.assertEqual(image(self.repo/'base'),self.original)
        self.assertEqual((self.repo/'corner/next/PROMPT.md').read_bytes(),b'already written')
