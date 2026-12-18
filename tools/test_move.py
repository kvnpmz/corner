import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("move.py")


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


class MoveTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.lists = tempfile.TemporaryDirectory()
        self.root = Path(os.path.realpath(self.temp.name))
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.email", "test@example.com")
        git(self.root, "config", "user.name", "Test")
        self.write(".gitignore", "/archive/\nout/\n")
        self.write("keep/a.txt", "a\n")
        self.write("old/b.txt", "b\n")
        self.write("old/sub/c.txt", "c\n")
        self.write("out/big.bin", "x" * 1000)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "base")
        self.base = git(self.root, "rev-parse", "HEAD").strip()

    def tearDown(self):
        self.temp.cleanup()
        self.lists.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def listing(self, text):
        path = Path(self.lists.name) / f"list{len(os.listdir(self.lists.name))}.txt"
        path.write_text(text)
        return str(path)

    def run_tool(self, *args):
        command = [sys.executable, "-B", str(TOOL), "--root", str(self.root), *args]
        return subprocess.run(command, cwd=self.root, capture_output=True, text=True)

    def commit_phase(self, *folders):
        git(self.root, "add", "-A", "--", *folders)
        git(self.root, "add", "-f", "--", "archive/moves/phase.tsv")
        git(self.root, "commit", "-q", "-m", "phase")
        return git(self.root, "rev-parse", "HEAD").strip()

    def test_move_commit_and_undo_return_everything(self):
        old_inode = (self.root / "old").lstat().st_ino
        big_inode = (self.root / "out/big.bin").lstat().st_ino
        listing = self.listing("old\tarchive/stuff/old\nout/big.bin\tarchive/stuff/big.bin\n")
        result = self.run_tool(listing, "--log", "phase")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "old").exists())
        self.assertTrue((self.root / "archive/stuff/old/sub/c.txt").exists())
        self.assertEqual(stat.S_IMODE((self.root / "archive/stuff").stat().st_mode), 0o755)
        self.assertEqual(stat.S_IMODE((self.root / "archive/moves/phase.tsv").stat().st_mode), 0o644)
        self.write("keep/a.txt", "changed\n")
        self.write("films/new.md", "new\n")
        self.commit_phase("old", "keep", "films")
        result = self.run_tool("--undo", "archive/moves/phase.tsv", "--commit", "HEAD")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.root / "old").lstat().st_ino, old_inode)
        self.assertEqual((self.root / "out/big.bin").lstat().st_ino, big_inode)
        self.assertEqual((self.root / "keep/a.txt").read_text(), "a\n")
        self.assertFalse((self.root / "films/new.md").exists())
        self.assertFalse((self.root / "archive/stuff").exists())
        self.assertFalse((self.root / "archive/moves/phase.tsv").exists())
        git(self.root, "commit", "-q", "-m", "undo")
        changed = git(self.root, "diff", "--name-only", self.base, "HEAD").split()
        self.assertEqual(len(changed), 1)
        self.assertTrue(changed[0].startswith("archive/moves/phase.undone-"))
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_undo_refuses_when_a_later_commit_changed_the_files(self):
        result = self.run_tool(self.listing("old\tarchive/old\n"), "--log", "phase")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.write("keep/a.txt", "phase\n")
        phase = self.commit_phase("old", "keep")
        self.write("keep/a.txt", "later\n")
        git(self.root, "commit", "-q", "-am", "later")
        result = self.run_tool("--undo", "archive/moves/phase.tsv", "--commit", phase)
        self.assertEqual(result.returncode, 1)
        self.assertIn("keep/a.txt", result.stderr)
        self.assertTrue((self.root / "archive/old/b.txt").exists())
        self.assertTrue((self.root / "archive/moves/phase.tsv").exists())

    def test_undo_refuses_uncommitted_changes_to_the_files(self):
        result = self.run_tool(self.listing("old\tarchive/old\n"), "--log", "phase")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.write("keep/a.txt", "phase\n")
        self.commit_phase("old", "keep")
        self.write("keep/a.txt", "unsaved\n")
        result = self.run_tool("--undo", "archive/moves/phase.tsv", "--commit", "HEAD")
        self.assertEqual(result.returncode, 1)
        self.assertEqual((self.root / "keep/a.txt").read_text(), "unsaved\n")

    def test_dry_run_and_refusals_move_nothing(self):
        self.write("taken/b.txt", "other\n")
        result = self.run_tool(self.listing("old/b.txt\ttaken/b.txt\n"), "--log", "x")
        self.assertEqual(result.returncode, 1)
        self.assertEqual((self.root / "old/b.txt").read_text(), "b\n")
        self.assertEqual((self.root / "taken/b.txt").read_text(), "other\n")
        for text in ("missing\tarchive/missing\n", "old\told/inner\n", "old\tarchive/x\nold/b.txt\tarchive/y\n",
                     "keep\tarchive/z\nold\tarchive/z/old\n", "../outside\tarchive/o\n", "old\t.git/old\n"):
            result = self.run_tool(self.listing(text), "--log", "x")
            self.assertEqual(result.returncode, 1, text)
        result = self.run_tool(self.listing("old\tarchive/old\n"), "--log", "x", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / "old/b.txt").exists())
        self.assertFalse((self.root / "archive").exists())

    def test_undo_without_commit_moves_back(self):
        listing = self.listing("out/big.bin\tarchive/big.bin\nold\tarchive/deep/old\n")
        result = self.run_tool(listing, "--log", "unfinished")
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_tool("--undo", "archive/moves/unfinished.tsv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / "out/big.bin").exists())
        self.assertTrue((self.root / "old/sub/c.txt").exists())
        self.assertFalse((self.root / "archive/deep").exists())
        self.assertEqual(git(self.root, "status", "--porcelain"), "")

    def test_undo_refuses_a_replaced_untracked_file(self):
        result = self.run_tool(self.listing("out/big.bin\tarchive/big.bin\n"), "--log", "m")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.write("archive/big.new", "other")
        os.replace(self.root / "archive/big.new", self.root / "archive/big.bin")
        result = self.run_tool("--undo", "archive/moves/m.tsv")
        self.assertEqual(result.returncode, 1)
        self.assertIn("not the item", result.stderr)
        self.assertTrue((self.root / "archive/big.bin").exists())

    def test_a_replaced_tracked_file_comes_back_from_git(self):
        result = self.run_tool(self.listing("old/b.txt\tarchive/b.txt\n"), "--log", "phase")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.write("archive/b.new", "edited\n")
        os.replace(self.root / "archive/b.new", self.root / "archive/b.txt")
        self.commit_phase("old")
        result = self.run_tool("--undo", "archive/moves/phase.tsv", "--commit", "HEAD")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.root / "old/b.txt").read_text(), "b\n")

    def test_delete_needs_yes_and_refuses_tracked_files(self):
        self.write("out/stills/a.png", "p")
        self.write("out/stills/b.png", "q")
        listing = self.listing("out/stills\nout/big.bin\n")
        result = self.run_tool("--delete", listing, "--log", "clean")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / "out/stills/a.png").exists())
        self.assertIn("2 paths, 3 files, 1002 B", result.stdout)
        result = self.run_tool("--delete", listing, "--log", "clean", "--yes")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "out/stills").exists())
        self.assertFalse((self.root / "out/big.bin").exists())
        self.assertIn("out/stills\t2\t2", (self.root / "archive/moves/clean-deleted.tsv").read_text())
        for text in ("keep/a.txt\n", "keep\n", "out\nout/x\n", "nothing-here\n"):
            result = self.run_tool("--delete", self.listing(text), "--log", "clean", "--yes")
            self.assertEqual(result.returncode, 1, text)
        self.assertTrue((self.root / "keep/a.txt").exists())


if __name__ == "__main__":
    unittest.main()
