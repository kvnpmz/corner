"""The commit that a released film was made from can be found, also after the Git history got new IDs."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from common import TOOLS
from cornerctl import contracts, durable, repository
from cornerctl.config import Layout
from cornerctl.errors import RefusedError

CORNER = TOOLS.parents[1]/'corner'
OLD = 'a'*40


class RenamedTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()/'corner'
        (self.root/'engine').mkdir(parents=True)
        (self.root/'engine/look.py').write_bytes(b'light = 1\n')
        self.git('init', '-q')
        self.git('add', '.')
        self.git('-c', 'user.name=test', '-c', 'user.email=test@localhost', 'commit', '-qm', 'Release')
        self.head = self.git('rev-parse', 'HEAD').strip()
        self.layout = Layout(self.root)

    def git(self, *args):
        return subprocess.run(['git', *args], cwd=self.root.parent, check=True, capture_output=True, text=True).stdout

    def rename(self):
        (self.root/'history').mkdir()
        (self.root/'history/commits.json').write_text(json.dumps({OLD: self.head}))

    def released(self, text):
        """The archive and record of a film whose engine file is kept in Git only, under a commit's old ID."""
        base, approval, verified = self.layout.archived(26), dict(commit=OLD), dict(master_sha256='0'*64)
        (base/'checks').mkdir(parents=True, exist_ok=True)
        (base/'candidate.srt').touch()
        data = dict(schema=2, episode=26, contract={}, source=OLD, master=verified['master_sha256'], approval=approval,
                    verified=verified, checks=dict(speech='pass'), captions=contracts.sha(b''),
                    files=[dict(path='engine/look.py', storage='git', size=len(text), sha256=contracts.sha(text))])
        content = json.dumps(data).encode()
        (base/durable.MANIFEST).write_bytes(content)
        return dict(schema=2, episode=26, contract={}, approval=approval, verified=verified, manifest_sha256=contracts.sha(content))

    def test_a_record_finds_its_commit_under_the_new_id(self):
        self.assertEqual(repository.source(self.root, self.head), self.head)
        with self.assertRaisesRegex(RefusedError, 'no commit aaaaaaaaaaaa, see history/README.md'):
            repository.source(self.root, OLD)
        self.rename()
        self.assertEqual(repository.source(self.root, OLD), self.head)
        self.assertEqual(repository.source(self.root, self.head), self.head)

    def test_an_archive_is_still_compared_with_the_exact_sources(self):
        with self.assertRaisesRegex(RefusedError, 'no commit aaaaaaaaaaaa'):
            durable.verify(self.layout, 26, self.released(b'light = 1\n'))
        self.rename()
        self.assertEqual(durable.verify(self.layout, 26, self.released(b'light = 1\n'))['source'], self.head)
        with self.assertRaisesRegex(RefusedError, 'source mismatch engine/look.py'):
            durable.verify(self.layout, 26, self.released(b'light = 2\n'))


class RecordTests(unittest.TestCase):
    def test_the_sources_of_every_released_film_are_in_this_repository(self):
        """If this fails after a cleanup of the Git history, bring history/commits.json up to date."""
        commits = {path.name: json.loads(path.read_bytes())['approval'].get('commit')
                   for path in (CORNER/'films').glob('part*.checks.json')}
        self.assertGreater(len(commits), 12)
        for name, commit in commits.items():
            with self.subTest(name):
                if commit:
                    repository.source(CORNER, commit)


if __name__ == '__main__':
    unittest.main()
