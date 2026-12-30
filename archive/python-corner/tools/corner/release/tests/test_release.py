"""End-to-end tests on a synthetic mini-episode, plus the fail-closed guards."""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "corner-release"
PY = sys.executable
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cornerrelease import selection
from cornerrelease.config import DEFAULTS, load
from cornerrelease.errors import GuardError
from cornerrelease.paths import Project
sys.path.insert(0, str(TOOL.parents[1] / "tests"))
from measurements import evidence

GUIDES = ("FILMMAKING.md", "PLAN_NEXT.md", "PROMPT_TEMPLATE.md")


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    return sha_bytes(Path(path).read_bytes())


def make_root():
    root = Path(tempfile.mkdtemp(dir="/var/tmp", prefix="corner-release-test-")) / "corner"
    root.mkdir()
    (root / "films").mkdir()
    (root / ".gitignore").write_text("*.mp4\n" + "".join(f"episodes/part*/{name}\n" for name in (
        "candidate.mp4", "candidate.sha256", "audio/", "checks/", "work/", "media/", "versions/")) + "__pycache__/\n")
    engine = root / "engine"
    engine.mkdir()
    (engine / "registry.py").write_text("def lookup(key):\n    return key\n")
    (engine / "check.py").write_text(
        "import sys\n\ndef main():\n    print('PASS', sys.argv[1], 'fake engine check')\n\n"
        "if __name__ == '__main__':\n    main()\n"
    )
    from fixture_slot import prepare
    from common import TOOLS
    prepare(root,12)
    destination=root.parent/'tools'
    shutil.copy2(TOOLS/'tests/fixtures/fake_video_check.py',destination/'video_check.py')
    shutil.copy2(TOOLS/'release/corner-release',destination/'corner/release/corner-release')
    config = destination/'corner/corner.toml'
    config.write_text((TOOLS/'corner.toml').read_text()
                      .replace('/workspace/archive/python-corner/tools/corner/release/corner-release',
                               str(destination/'corner/release/corner-release'))
                      .replace('/dev/shm/corner-', str(root.parent)+'/'))
    shutil.copytree(TOOLS/'tests',destination/'corner/tests')
    template=destination/'corner/templates/directed-v1/release.toml'
    old=template.read_text()
    checker=next(x for x in old.splitlines() if x.startswith('checker_shared = '))
    template.write_text(old.replace(checker,f'checker_shared = "{destination}/video_check.py"'))
    for path in (destination/'corner').rglob('*.py'):
        if 'tests' in path.parts:
            continue
        old=path.read_text()
        updated=old.replace('/workspace/archive/python-corner/tools/video_check.py',str(destination/'video_check.py'))
        if old!=updated:
            path.write_text(updated)
    for name in GUIDES:
        (root / name).write_text(f"# {name}\n\nNo release edits this file.\n")
    subprocess.run(["git", "init", "-q"], cwd=root.parent, check=True)
    subprocess.run(["git", "config", "user.name", "test"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.email", "test@localhost"], cwd=root, check=True)
    subprocess.run(["git", "add", ".gitignore", "engine"], cwd=root, check=True)
    subprocess.run(["git", "add", "--", "tools"],cwd=root.parent,check=True)
    return root, add_part(root, 12)


def add_part(root, n):
    """A synthetic candidate with bound evidence, committed and waiting for its own approval."""
    part = root / f"episodes/part{n}"
    part.mkdir(parents=True, exist_ok=True)
    master = f"THE APPROVED MASTER BYTES OF PART {n}\n".encode()
    for name, text in {
        "SCRIPT.md": "# The Test Room\n\nA small synthetic episode.\n",
        "approved.json": "{}\n",
        "requirements.txt": "",
        "gates.py": "print('PASS gates')\n",
        "fake_check.py": "print('PASS next fake video check')\n",
        "review.py": "import sys\nfrom pathlib import Path\nassert Path(sys.argv[1]).is_file(), sys.argv[1]\n"
                     "print('PASS review', sys.argv[1])\n",
        "captions.srt": "1\n00:00:00,000 --> 00:00:01,000\nTest\n",
    }.items():
        (part / name).write_text(text)
    (part / "source.bin").write_bytes(master)
    (part / "candidate.mp4").write_bytes(master)
    digest = sha_bytes(master)
    (part / "candidate.sha256").write_text(f"{digest}  episodes/part{n}/candidate.mp4\n")
    evidence(part, digest, master)
    engine = root / "engine"
    manifest = {path.relative_to(engine).as_posix(): sha_file(path)
                for path in sorted(engine.rglob("*")) if path.is_file()}
    (part / "checks/candidate-engine.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    tool = root.parent / "tools/corner"
    setup = ("import sys; from pathlib import Path; from fixture_slot import stamped,bound_reports; "
             "p=Path.cwd(); n=int(sys.argv[1]); stamped(p,n); bound_reports(p,n)")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(tool / "tests"), str(tool)]))
    subprocess.run([PY, "-B", "-P", "-c", setup, str(n)], cwd=root, check=True, env=env)
    subprocess.run(["git", "add", f"episodes/part{n}"], cwd=root, check=True)
    subprocess.run(["git", "commit", "-qm", f"episode {n}"], cwd=root, check=True)
    return digest


def cleanup(root):
    for base, folders, files in os.walk(root):
        for name in folders:
            try:
                os.chmod(Path(base) / name, 0o755)
            except OSError:
                pass
        for name in files:
            try:
                os.chmod(Path(base) / name, 0o644)
            except OSError:
                pass
    shutil.rmtree(root.parent, ignore_errors=True)


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.root, self.sha = make_root()

    def tearDown(self):
        cleanup(self.root)

    def run_tool(self, *args, expect=0):
        command = [PY, "-B", str(self.root.parent/"tools/corner/release/corner-release"), "12", *args, "--project", str(self.root)]
        proc = subprocess.run(command, cwd=str(self.root), capture_output=True, text=True)
        output = proc.stdout + proc.stderr
        self.assertEqual(proc.returncode, expect, output)
        return output

    def run_step(self, step, *args, expect=0):
        return self.run_tool("--from", step, "--until", step, *args, expect=expect)

    def release_to_card(self):
        for step in ("approve", "promote", "verify", "card"):
            self.run_step(step, "--sha", self.sha)

    def test_full_release(self):
        (self.root/"repo_map.py").write_text("raise SystemExit('a release never needs the map')\n")
        (self.root/"REPO_MAP.txt").write_text("the map of the shared code")
        guides = {name: (self.root/name).read_bytes() for name in GUIDES}
        self.release_to_card()
        checks = json.loads((self.root/"episodes/part12/checks/master.json").read_text())["checks"]
        self.assertIn("candidate verified", next(r["detail"] for r in checks if r["name"]=="engine-check"))
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.root, text=True).strip()
        self.assertIn(commit, (self.root / "episodes/part12/EPISODE.md").read_text())
        subprocess.run(["git", "add", "PROMPT_TEMPLATE.md"], cwd=self.root, check=True)
        for path in ("work/temp", "checks/still.jpg"):
            item = self.root / "episodes/part12" / path
            item.parent.mkdir(exist_ok=True)
            item.touch()
        output = self.run_tool("--sha", self.sha)
        self.assertIn("DELIVERED", output)
        self.assertTrue(Path(re.search(r" log=(\S+)", output)[1]).is_file(), output)
        self.assertEqual((self.root/"REPO_MAP.txt").read_text(), "the map of the shared code")
        self.assertEqual(guides, {name: (self.root/name).read_bytes() for name in GUIDES})
        self.assertEqual(sha_file(self.root / "films/part12.mp4"), self.sha)
        archive = self.root.parent / "archive/corner/part12"
        self.assertFalse((self.root / "episodes/part12").exists())
        self.assertTrue((archive / 'checks/still.jpg').exists())
        for name in ("work", "candidate.mp4", "EPISODE.md"):
            self.assertFalse((archive / name).exists())
        self.assertIn("released", self.run_tool("--status"))
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()
        self.assertEqual("PROMPT_TEMPLATE.md", git("diff", "--cached", "--relative", "--name-only"))
        self.assertEqual("", git("status", "--porcelain", "--", "episodes/part12", "films"))
        expected = ["films/part12.checks.json", "films/part12.md"]
        self.assertEqual(expected, git("ls-files", "films").splitlines())
        self.assertEqual(expected, git("ls-tree", "-r", "--name-only", "part12", "--", "films").splitlines())
        self.assertEqual("films/part12.mp4", git("check-ignore", "films/part12.mp4"))
        self.assertIn(commit, git("show", "HEAD:./films/part12.md"))
        check = ('from pathlib import Path; from cornerctl.ratchet import baseline; '
                 'from cornerctl.durable import verify; from cornerctl.config import Layout; import json; '
                 'root=Path.cwd(); layout=Layout(root); '
                 'verify(layout,12,json.loads(layout.record(12).read_bytes())); '
                 'print(baseline(root,12)["sha256"])')
        digest=subprocess.check_output([PY,'-B','-P','-c',check],cwd=self.root,text=True,
            env=dict(os.environ,PYTHONPATH=str(self.root.parent/'tools/corner'))).strip()
        self.assertEqual(self.sha,digest)
        self.assertIn("DELIVERED", self.run_tool("--sha", self.sha))
        self.run_tool("--sha", "0"*64, expect=3)

    def test_a_release_archives_the_record_and_sets_the_rest_aside(self):
        base = self.root/"episodes/part12"
        movie = (base/"candidate.mp4").read_bytes()
        spare = {f"versions/{self.sha}.mp4": movie, "versions/final.mp4": movie, "work/takes/a.wav": b"a take",
                 "work/study/22:28.png": b"a frame named after its time", "__pycache__/play.cpython-314.pyc": b"bytecode"}
        kept = {"versions/cut1.mp4": b"an earlier cut", "checks/study/notes.txt": b"what the audition showed"}
        for name, data in {**spare, **kept}.items():
            (base/name).parent.mkdir(parents=True, exist_ok=True)
            (base/name).write_bytes(data)
        (base/"work/empty").mkdir()
        spare["checks/poses/one.glb"] = (base/"checks/poses/one.glb").read_bytes()
        output = self.run_tool("--sha", self.sha)
        home, aside = (self.root.parent/place/"corner/part12" for place in ("archive", "discard"))
        said = r"ARCHIVED \S+ \w+ in archive/corner/part12, set aside \S+ \w+ in discard/corner/part12"
        self.assertRegex(output, said)
        for name, data in kept.items():
            self.assertEqual(data, (home/name).read_bytes())
        for name, data in spare.items():
            self.assertEqual(data, (aside/name).read_bytes(), name)
            self.assertFalse((home/name).exists(), name)
        self.assertTrue((home/"checks/poses/validation.json").is_file())
        self.assertFalse(any((home/name).exists() for name in ("work", "__pycache__")))
        manifest = json.loads((home/"checks/delivery.json").read_text())
        self.assertEqual("discard/corner/part12", manifest["discard"])
        self.assertEqual({p.relative_to(aside).as_posix(): sha_file(p) for p in aside.rglob("*") if p.is_file()},
                         {row["path"]: row["sha256"] for row in manifest["discarded"]})
        shutil.rmtree(self.root.parent/"discard")
        self.assertRegex(self.run_tool("--sha", self.sha), said)

    def test_a_folder_that_cannot_take_the_files_stops_before_anything_is_published(self):
        self.release_to_card()
        (self.root.parent/"elsewhere").mkdir()
        (self.root.parent/"discard").symlink_to(self.root.parent/"elsewhere")
        output = self.run_tool("--sha", self.sha, expect=3)
        self.assertIn("discard/corner has to be a plain folder on the same disk as the film", output)
        self.assertEqual([], list((self.root/"films").iterdir()))
        self.assertFalse((self.root.parent/"archive/corner-releases").exists())
        (self.root.parent/"discard").unlink()
        self.assertIn("DELIVERED", self.run_tool("--sha", self.sha))

    def test_final_card_adds_movie_facts_and_keeps_the_filmmakers_words(self):
        base = self.root/"episodes/part12"
        card = base/"EPISODE.md"
        card.write_text("# Part 12 • Test Room\nSHA-256 • copied from another cut\nFrames • 999\n"
                        "Story • A: one room, one lamp.\ncast: Marv • Gus\nWardrobe • Tux\nProps • A lamp\n"
                        "Ending • Hard cut on the lamp\nworth copying: room, chamber (staging.py room); lamp, light (staging.py lamp)\n")
        self.release_to_card()
        commit = json.loads((base/"checks/release/approval.json").read_text())["commit"]
        final = ["# Part 12 • The Corner • Test Room", "Master • films/part12.mp4", f"SHA-256 • {self.sha}",
                 f"Source commit • {commit}", "Script • ../archive/corner/part12/SCRIPT.md",
                 "Frames • 3 at 30 fps", "Duration • 0:00.100", "Story • A: one room, one lamp.",
                 "Cast • Marv • Gus", "Wardrobe • Tux", "Props • A lamp", "Ending • Hard cut on the lamp",
                 "Worth copying • room, chamber (staging.py room); lamp, light (staging.py lamp)"]
        self.assertEqual(final, card.read_text().splitlines())
        card.write_text(card.read_text().replace("Wardrobe • Tux", "Wardrobe • Midnight tux").replace(self.sha, "0"*64))
        self.assertIn("DELIVERED", self.run_tool("--sha", self.sha))
        released = (self.root/"films/part12.md").read_text().splitlines()
        self.assertEqual([s.replace("Tux", "Midnight tux") for s in final], released)

    def test_unfinished_card_stops_before_delivery_and_the_same_command_resumes(self):
        card = self.root/"episodes/part12/EPISODE.md"
        text = card.read_text()
        card.write_text(text.replace("Ending • a fact", "Ending • TODO"))
        self.assertIn("Ending is unfinished", self.run_step("approve", "--sha", self.sha, expect=3))
        card.write_text(text)
        for step in ("approve", "promote", "verify"):
            self.run_step(step, "--sha", self.sha)
        card.write_text("\n".join(s for s in text.splitlines() if not s.startswith("Cast")))
        output = self.run_tool("--sha", self.sha, expect=1)
        self.assertIn("nothing says Cast", output)
        self.assertIn(f"corner release 12 --sha {self.sha}", output)
        self.assertEqual([], list((self.root/"films").iterdir()))
        card.write_text(text)
        self.assertIn("DELIVERED", self.run_tool("--sha", self.sha))

    def test_approval_needs_notes_about_this_exact_movie(self):
        notes = self.root/"episodes/part12/checks/review-notes.txt"
        text = notes.read_text()
        self.assertIn("## Candidate " + self.sha, text)
        notes.write_text(text.replace(self.sha, "a"*64))
        self.assertIn("review-notes.txt has nothing under", self.run_step("approve", "--sha", self.sha, expect=3))
        notes.write_text(text)
        self.run_step("approve", "--sha", self.sha)

    def test_two_episodes_release_at_the_same_time(self):
        """Part 13 finishes its preparation first and neither release waits for, or touches, the other."""
        other = add_part(self.root, 13)
        def start(n, sha):
            tool = self.root.parent/"tools/corner/release/corner-release"
            return subprocess.Popen([PY, "-B", str(tool), str(n), "--sha", sha, "--project", str(self.root)],
                                    cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        jobs = [start(13, other), start(12, self.sha)]
        for job in jobs:
            output = job.communicate(timeout=120)[0]
            self.assertEqual(0, job.returncode, output)
            self.assertIn("DELIVERED", output)
        for n, sha in ((12, self.sha), (13, other)):
            record = json.loads((self.root/f"films/part{n}.checks.json").read_text())
            self.assertEqual((n, sha), (record["episode"], record["approval"]["approved_sha256"]))
            self.assertIn(sha, (self.root/f"films/part{n}.md").read_text())
            self.assertEqual(sha, sha_file(self.root/f"films/part{n}.mp4"))
            commit = subprocess.check_output(["git", "rev-parse", f"refs/tags/part{n}"], cwd=self.root, text=True).strip()
            names = subprocess.check_output(["git", "diff-tree", "--no-commit-id", "--name-only", "-r", commit],
                                            cwd=self.root, text=True).splitlines()
            self.assertTrue(all(f"part{n}" in name for name in names), names)
            journal = self.root.parent/f"archive/corner-releases/part{n}.jsonl"
            self.assertEqual("verified", json.loads(journal.read_text().splitlines()[-1])["step"])

    def test_delivery_refuses_new_unverified_media(self):
        self.release_to_card()
        path = self.root/"episodes/part12/media/texture.png"
        path.parent.mkdir(exist_ok=True)
        path.touch()
        self.assertIn("new input", self.run_tool("--sha", self.sha, expect=3))

    def test_ship_preserves_existing_files_and_episode(self):
        self.release_to_card()
        card = self.root / "films/part12.md"
        card.write_text("mine")
        self.run_tool("--sha", self.sha, expect=3)
        self.assertEqual(card.read_text(), "mine")
        self.assertTrue((self.root / "episodes/part12/candidate.mp4").is_file())
        self.assertFalse((self.root / "films/part12.mp4").exists())

    def test_sources_changed_after_the_approval_stop_the_release(self):
        self.release_to_card()
        script = self.root / "episodes/part12/SCRIPT.md"
        script.write_text(script.read_text() + "One more line.\n")
        project = Project(self.root, 12)
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.root, text=True).strip()
        with self.assertRaisesRegex(GuardError, "changed since the approval: episodes/part12/SCRIPT.md. Stop and report"):
            selection.revision(project, head)
        with self.assertRaisesRegex(GuardError, "run corner prepare 12, which commits episodes/part12/SCRIPT.md"):
            selection.revision(project)
        self.run_tool("--sha", self.sha, expect=3)
        self.assertEqual([], list((self.root / "films").iterdir()))

    def test_commit_failure_keeps_inputs(self):
        self.release_to_card()
        hook = self.root.parent / ".git/hooks/pre-commit"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.run_tool("--sha", self.sha, expect=3)
        self.assertEqual([], list((self.root / "films").iterdir()))
        self.assertTrue((self.root / "episodes/part12/candidate.mp4").is_file())

    def test_ship_checks_episode_number_and_measurements(self):
        self.release_to_card()
        card = self.root / "episodes/part12/EPISODE.md"
        text = card.read_text()
        card.write_text("# Part 13")
        self.run_tool("--sha", self.sha, expect=3)
        card.write_text(text)
        (self.root / "episodes/part12/checks/checks.json").write_text("{}")
        self.run_tool("--sha", self.sha, expect=3)
        self.assertEqual([], list((self.root / "films").iterdir()))

    def test_promote_needs_approval(self):
        self.run_step("promote", "--sha", self.sha, expect=3)

    def test_engine_source_change_still_refuses(self):
        self.run_step("approve", "--sha", self.sha)
        (self.root / "engine/check.py").write_text("raise ValueError")
        self.run_step("promote", "--sha", self.sha, expect=3)

    def test_modified_candidate_blocks_delivery(self):
        self.release_to_card()
        (self.root / "episodes/part12/candidate.mp4").write_bytes(b"changed")
        self.run_tool("--sha", self.sha, expect=3)

    def test_detach_start_failure_is_an_environment_error(self):
        logs = self.root / "episodes/part12/checks/release" / "logs"
        logs.parent.mkdir(parents=True)
        logs.write_text("not a directory\n")
        output = self.run_tool("--sha", self.sha, "--detach", expect=4)
        self.assertIn("ERROR cannot start a detached release", output)
        self.assertIn("RESULT error", output)
        self.assertNotIn("Traceback", output)

    def test_wrong_sha_refuses(self):
        output = self.run_step("approve", "--sha", "0" * 64, expect=3)
        self.assertIn("refused", output.lower())

    def test_existing_different_master_refuses(self):
        (self.root / "films/part12.mp4").write_bytes(b"A DIFFERENT MASTER\n")
        output = self.run_step("promote", "--sha", self.sha, expect=3)
        self.assertIn("already released", output)

    def test_second_release_refuses_while_locked(self):
        import fcntl

        folder = self.root.parent/'locks'
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / "part12.lock", "w+") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            handle.write("999999")
            handle.flush()
            output = self.run_step("approve", "--sha", self.sha, expect=3)
        self.assertIn("another corner-release is running for part 12", output)
        self.assertIn("pid 999999", output)

    def test_detach_runs_and_status_reports(self):
        output = self.run_tool("--sha", self.sha, "--detach", "--until", "approve")
        self.assertIn("DETACHED part 12", output)
        match = re.search(r"^LOG (.+)$", output, re.MULTILINE)
        self.assertIsNotNone(match, output)
        log = Path(match.group(1).strip())
        self.assertTrue(log.is_file(), log)

        deadline = time.time() + 20
        while time.time() < deadline:
            payload = json.loads(self.run_tool("--status", "--json"))
            if payload["running"] is None and payload["steps"].get("approve", {}).get("status") == "ok":
                break
            time.sleep(0.1)
        else:
            self.fail("the detached approve did not finish")

        self.assertEqual(payload["result"], "incomplete")
        self.assertEqual(payload["next_step"], "promote")
        self.assertEqual(payload["steps"]["approve"]["status"], "ok")
        body = log.read_text()
        self.assertIn("APPROVE", body)
        self.assertIn("RESULT ok", body)

    def test_detach_failure_is_visible_in_status(self):
        output = self.run_tool("--sha", "0" * 64, "--detach", "--until", "approve")
        self.assertIn("DETACHED", output)
        match = re.search(r"^LOG (.+)$", output, re.MULTILINE)
        log = Path(match.group(1).strip())
        deadline = time.time() + 20
        while time.time() < deadline:
            payload = json.loads(self.run_tool("--status", "--json"))
            if payload["running"] is None and payload["last_error"]:
                break
            time.sleep(0.1)
        else:
            self.fail("the detached failure did not surface")
        self.assertEqual(payload["result"], "incomplete")
        self.assertEqual(payload["next_step"], "approve")
        self.assertIn("ERROR", payload["last_error"])
        self.assertIn("RESULT refused", log.read_text())

    def test_detach_refuses_while_locked(self):
        import fcntl

        folder = self.root.parent/'locks'
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / "part12.lock", "w+") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            handle.write("777")
            handle.flush()
            output = self.run_tool("--sha", self.sha, "--detach", expect=3)
        self.assertIn("another corner-release is running for part 12", output)

    def test_status_reports_a_running_process(self):
        import fcntl

        folder = self.root.parent/'locks'
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / "part12.lock", "w+") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            handle.write("424242")
            handle.flush()
            payload = json.loads(self.run_tool("--status", "--json"))
        self.assertEqual(payload["result"], "running")
        self.assertEqual(payload["running"], {"pid": "424242"})
        self.assertEqual(payload["next_step"], "approve")
        self.assertEqual(payload["steps"], {})

    def test_status_and_detach_conflicts(self):
        self.run_tool("--status", "--detach", expect=2)
        self.run_tool("--sha", self.sha, "--detach", "--dry-run", expect=2)

    def test_status_before_a_release(self):
        payload = json.loads(self.run_tool("--status", "--json"))
        self.assertEqual(payload["result"], "incomplete")
        self.assertEqual(payload["next_step"], "approve")
        self.assertIsNone(payload["running"])
        self.assertEqual(payload["steps"], {})

    def test_checks_come_from_the_managed_episode_file(self):
        """Nothing falls back to a command from the retired next/ layout."""
        self.assertNotIn("next", json.dumps(DEFAULTS))
        cfg = load(Project(self.root, 12))
        self.assertIn("episodes/part12/run", cfg["verify"]["video_check"])
        self.assertEqual(6, len(cfg["verify"]["reviews"]))

    def test_dry_run_plans_and_writes_nothing(self):
        card = (self.root / "episodes/part12/EPISODE.md").read_text()
        output = self.run_tool("--dry-run", "--sha", self.sha)
        self.assertIn("PLAN", output)
        self.assertIn("RESULT ok", output)
        self.assertFalse((self.root / "films/part12.mp4").exists())
        self.assertEqual(card, (self.root / "episodes/part12/EPISODE.md").read_text())
        self.assertFalse((self.root / "episodes/part12/checks/release" / "state.json").exists())

    def test_json_output_is_one_object(self):
        output = self.run_step("approve", "--sha", self.sha, "--json")
        payload = json.loads(output.strip())
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["episode"], 12)
        self.assertEqual(payload["step"], "approve")


if __name__ == "__main__":
    unittest.main()
