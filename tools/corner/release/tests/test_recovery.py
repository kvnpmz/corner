"""Interrupt only a test-local synthetic delivery. No external jobs or films."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
import test_release as fixture


class Recovery(unittest.TestCase):
    setUp=fixture.ReleaseTest.setUp
    tearDown=fixture.ReleaseTest.tearDown
    run_tool=fixture.ReleaseTest.run_tool
    run_step=fixture.ReleaseTest.run_step
    release_to_card=fixture.ReleaseTest.release_to_card

    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.root,text=True).strip()

    def interrupt(self,step):
        self.release_to_card()
        self.finish_until(step)

    def finish_until(self,step,code="""
import sys
from cornerrelease import cli,selection
step=sys.argv.pop(1)
old=selection.boundary
def interrupt(project,name,record):
    old(project,name,record)
    if name==step:
        raise SystemExit(77)
selection.boundary=interrupt
raise SystemExit(cli.main())
"""):
        tool=self.root.parent/'tools/corner'
        self.assertTrue(self.root.parent.name.startswith('corner-release-test-'))
        env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(tool),str(tool/'release')]))
        result=subprocess.run([sys.executable,'-B','-P','-c',code,step,'12','--sha',self.sha,'--project',
                               str(self.root)],env=env,cwd=self.root,capture_output=True,text=True,timeout=120)
        self.assertEqual(result.returncode,77,result.stdout+result.stderr)

    def restart(self,step):
        other=self.root/'episodes/part13'
        other.mkdir()
        (other/'untouched').write_bytes(b'second production')
        (self.root/'REPO_MAP.txt').write_text('local edits')
        (self.root/'LOCK_IN_PLAN.md').write_text('untracked plan')
        self.interrupt(step)
        commit=self.git('rev-parse','HEAD')
        movie=self.root/'films/part12.mp4'
        before=(fixture.sha_file(movie),movie.stat().st_ino)
        self.assertIn('incomplete',self.run_tool('--status',expect=3))
        self.run_tool('--sha','0'*64,expect=3)
        self.run_tool('--sha',self.sha)
        self.assertEqual(before,(fixture.sha_file(movie),movie.stat().st_ino))
        self.assertEqual(self.git('rev-parse','HEAD'),commit)
        self.assertEqual(self.git('rev-parse','refs/tags/part12'),commit)
        self.assertEqual((other/'untouched').read_bytes(),b'second production')
        self.assertEqual((self.root/'REPO_MAP.txt').read_text(),'local edits')
        self.assertTrue((self.root/'LOCK_IN_PLAN.md').exists())
        paths=self.git('diff-tree','--no-commit-id','--name-only','--no-renames','-r',commit).splitlines()
        self.assertNotIn('corner/films/part12.mp4',paths)
        self.assertTrue(paths and all(p.startswith(('corner/episodes/part12/','corner/films/part12.'))
                                      for p in paths),paths)
        self.assertFalse((self.root/'episodes/part12').exists())
        self.assertTrue((self.root.parent/'archive/corner/part12/checks/delivery.json').is_file())
        self.run_tool('--sha',self.sha)
        self.assertEqual(self.git('rev-parse','HEAD'),commit)

    def test_interrupted_before_commit(self):
        self.interrupt('published')
        self.run_tool('--sha', self.sha)
        self.assertEqual(self.git('rev-parse','HEAD'), self.git('rev-parse','refs/tags/part12'))

    def test_resume_after_unrelated_commit(self):
        self.interrupt('commit')
        self.git('commit', '--allow-empty', '-qm', 'parallel work')
        self.run_tool('--sha', self.sha)
        self.assertEqual(self.git('rev-parse','HEAD^'), self.git('rev-parse','refs/tags/part12'))

    def test_committed_records_await_archive(self):
        self.restart('commit')

    def test_resume_checks_the_local_movie_against_the_committed_record(self):
        self.interrupt('commit')
        movie=self.root/'films/part12.mp4'
        original=movie.read_bytes()
        movie.write_bytes(b'changed after commit')
        self.assertIn('approval, film and checks disagree',self.run_tool('--sha',self.sha,expect=3))
        self.assertEqual('',self.git('tag','-l','part12'))
        movie.write_bytes(original)
        self.run_tool('--sha',self.sha)
        self.assertEqual('',self.git('ls-files','films/part12.mp4'))

    def steps(self):
        rows=(self.root.parent/'archive/corner-releases/part12.jsonl').read_text().splitlines()
        return [json.loads(row)['step'] for row in rows]

    def test_only_the_approved_movie_can_be_withdrawn_and_its_record_is_kept(self):
        base=self.root/'episodes/part12'
        self.assertIn('no movie of this part is approved',self.run_tool('--withdraw','--sha',self.sha,expect=3))
        self.release_to_card()
        record={p.name:p.read_bytes() for p in (base/'checks/release').glob('*.json')}
        self.assertEqual({'state.json','approval.json'},set(record))
        self.assertIn(f'the approved movie is {self.sha}',self.run_tool('--withdraw','--sha','a'*64,expect=3))
        self.run_tool('--withdraw',expect=2)
        self.run_tool('--withdraw','--sha',self.sha,'--dry-run',expect=2)
        self.assertEqual(record,{p.name:p.read_bytes() for p in (base/'checks/release').glob('*.json')})
        self.assertIn('needs a new yes from the owner',self.run_tool('--withdraw','--sha',self.sha))
        kept,=(base/'checks/withdrawn').iterdir()
        self.assertEqual(record,{p.name:p.read_bytes() for p in (kept/'release').glob('*.json')})
        self.assertFalse((base/'checks/release/state.json').exists())
        self.assertFalse((self.root.parent/'archive/corner-releases').exists())
        self.assertEqual(self.sha,fixture.sha_file(base/'candidate.mp4'))
        self.assertIn('no movie of this part is approved',self.run_tool('--withdraw','--sha',self.sha,expect=3))
        self.assertIn('DELIVERED',self.run_tool('--sha',self.sha))
        self.assertEqual(self.steps()[-1],'verified')

    def test_withdrawal_after_an_undone_delivery_closes_its_journal(self):
        base=self.root/'episodes/part12'
        self.interrupt('prepared')
        self.assertTrue((base/'checks/delivery.json').is_file())
        self.run_tool('--withdraw','--sha',self.sha)
        kept,=(base/'checks/withdrawn').iterdir()
        self.assertTrue((kept/'delivery.json').is_file() and not (base/'checks/delivery.json').exists())
        self.assertEqual(self.steps(),['prepared','withdrawn'])
        self.assertIn('DELIVERED',self.run_tool('--sha',self.sha))
        self.assertEqual(self.steps()[-1],'verified')

    def test_a_published_film_keeps_its_approval(self):
        for step in ('published','commit'):
            with self.subTest(step):
                if step=='published':
                    self.interrupt(step)
                else:
                    self.finish_until(step)
                before=self.steps()
                output=self.run_tool('--withdraw','--sha',self.sha,expect=3)
                self.assertIn('already published, so its approval stands',output)
                self.assertNotIn('DELIVERED',output)
                self.assertEqual(self.steps(),before)
        self.run_tool('--sha',self.sha)
        self.assertIn('already published',self.run_tool('--withdraw','--sha',self.sha,expect=3))
        self.assertEqual(self.steps()[-1],'verified')

    def test_cleanup_recovery(self):
        self.restart('cleanup')

    def test_a_move_to_discard_stops_halfway_and_goes_on_without_replacing_anything(self):
        takes,aside=self.root/'episodes/part12/work/takes',self.root.parent/'discard/corner/part12/work/takes'
        for folder,names in ((takes,'abcd'),(aside,'c')):
            folder.mkdir(parents=True)
            for name in names:
                (folder/f'{name}.txt').write_text(f'{name} from {folder.parents[1].parent.name}')
        self.release_to_card()
        self.finish_until('/work/takes/b.txt',"""
import sys
from cornerrelease import cli,selection
name=sys.argv.pop(1)
old=selection.Path.unlink
def interrupt(path,*rest,**more):
    if str(path).endswith(name):
        raise SystemExit(77)
    return old(path,*rest,**more)
selection.Path.unlink=interrupt
raise SystemExit(cli.main())
""")
        self.assertEqual(self.steps()[-1],'cleanup')
        self.assertTrue((takes/'b.txt').samefile(aside/'b.txt'))
        self.assertTrue((aside/'a.txt').is_file() and not (takes/'a.txt').exists() and (takes/'d.txt').is_file())
        self.assertIn('set aside',self.run_tool('--sha',self.sha))
        self.assertEqual({p.name:p.read_text() for p in aside.iterdir()},
                         {'a.txt':'a from episodes','b.txt':'b from episodes','c.txt':'c from corner',
                          'c-2.txt':'c from episodes','d.txt':'d from episodes'})
        self.assertEqual((aside/'b.txt').stat().st_nlink,1)
        self.assertEqual(self.steps()[-1],'verified')

    def test_rename_recovery(self):
        self.restart('rename')

    def test_tag_recovery(self):
        self.restart('tag')

    def test_missing_durable_file_is_fatal(self):
        self.interrupt('tag')
        script=self.root.parent/'archive/corner/part12/SCRIPT.md'
        data=script.read_bytes()
        script.unlink()
        self.run_tool('--sha',self.sha,expect=3)
        self.assertEqual(self.git('tag','-l','part12'),'')
        script.write_bytes(data)
        self.run_tool('--sha',self.sha)

    def test_foreign_release_tag_is_preserved(self):
        self.interrupt('tag')
        self.git('tag','part12','HEAD^')
        self.run_tool('--sha',self.sha,expect=3)
        self.assertEqual(self.git('rev-parse','refs/tags/part12'),self.git('rev-parse','HEAD^'))
