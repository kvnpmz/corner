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
    finish_card=fixture.ReleaseTest.finish_card
    release_to_guides=fixture.ReleaseTest.release_to_guides

    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.root,text=True).strip()

    def interrupt(self,step):
        self.release_to_guides()
        tool=self.root.parent/'tools/corner'
        self.assertTrue(self.root.parent.name.startswith('corner-release-test-'))
        code="""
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
"""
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

    def test_committed_movie_awaits_archive(self):
        self.restart('commit')

    def test_map_failure_resumes_after_archive(self):
        script = self.root/"repo_map.py"
        script.write_text("raise SystemExit(4)\n")
        self.release_to_guides()
        self.assertIn("map refresh failed", self.run_tool("--sha", self.sha, expect=3))
        commit = self.git("rev-parse","HEAD")
        script.write_text("from pathlib import Path\nPath('REPO_MAP.txt').write_text('after archive')\n")
        self.run_tool("--sha", self.sha)
        self.assertEqual(self.git("rev-parse","HEAD"), commit)
        self.assertEqual((self.root/"REPO_MAP.txt").read_text(), "after archive")

    def test_cleanup_recovery(self):
        self.restart('cleanup')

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
