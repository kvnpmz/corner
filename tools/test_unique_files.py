import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("unique_files.py")


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


class UniqueTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(os.path.realpath(self.temp.name))
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.email", "test@example.com")
        git(self.root, "config", "user.name", "Test")
        self.write("code/old.py", "print('old')\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "base")
        self.write("code/old.py", "print('new')\n")
        self.write("media/cast.glb", "glb bytes")
        self.write("copy/code/old.py", "print('old')\n")
        self.write("copy/media/cast.glb", "glb bytes")
        self.write("copy/tmp/render.png", "render")
        self.write("copy/notes.md", "only here")
        self.write("copy/empty.txt", "")
        self.write("twin/notes.md", "only here")

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def run_tool(self, *args):
        command = [sys.executable, "-B", str(TOOL), "--root", str(self.root), *map(str, args)]
        return subprocess.run(command, capture_output=True, text=True)

    def test_finds_content_kept_in_git_or_elsewhere(self):
        result = self.run_tool(self.root / "copy", "--expect", "tmp/*")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("4 files, 1 in git, 2 elsewhere, 1 unique as expected", result.stdout)

    def test_targets_do_not_vouch_for_each_other(self):
        result = self.run_tool(self.root / "copy", self.root / "twin", "--expect", "tmp/*")
        self.assertEqual(result.returncode, 1)
        self.assertIn("unique", result.stdout)
        self.assertIn("notes.md", result.stdout)

    def test_a_copy_that_waits_to_be_deleted_vouches_for_nothing(self):
        self.write("twin/notes.md", "different")
        self.write("discard/notes.md", "only here")
        result = self.run_tool(self.root / "copy", "--expect", "tmp/*")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("1 other unique", result.stdout)
        for name in ("old", "new"):
            self.write(f"discard/{name}/a.txt", "waiting")
        self.assertIn("1 files, 0 in git, 0 elsewhere", self.run_tool(self.root / "discard/old").stdout)

    def test_saves_small_unique_files(self):
        self.write("twin/notes.md", "different")
        saved = self.root / "archive/saved"
        result = self.run_tool(self.root / "copy", self.root / "twin", "--expect", "*.png", "--save", saved)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((saved / "copy/notes.md").read_text(), "only here")
        self.assertEqual((saved / "twin/notes.md").read_text(), "different")
        self.write("solo/only.bin", "nowhere else")
        result = self.run_tool(self.root / "solo", "--save", self.root / "archive/none", "--max-save", "0")
        self.assertEqual(result.returncode, 1)
        self.assertFalse((self.root / "archive/none").exists())

    def test_reads_zips(self):
        bundle = self.root / "bundle.zip"
        with zipfile.ZipFile(bundle, "w") as archive:
            archive.writestr("code/old.py", "print('old')\n")
            archive.writestr("media/cast.glb", "glb bytes")
            archive.writestr("lost.txt", "lost")
        result = self.run_tool(bundle)
        self.assertEqual(result.returncode, 1)
        self.assertIn("3 files, 1 in git, 1 elsewhere, 0 unique as expected (0 B), 1 other unique", result.stdout)
        self.assertIn("lost.txt", result.stdout)


if __name__ == "__main__":
    unittest.main()
