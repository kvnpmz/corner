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
from cornerrelease.config import DEFAULTS, load
from cornerrelease.paths import Project
sys.path.insert(0, str(TOOL.parents[1] / "tests"))
from measurements import evidence

WRAPPER = """#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PATH=/workspace/venv/bin:$PATH
export PYTHONDONTWRITEBYTECODE=1
export CORNER_ENGINE="$PWD/engine"
export PYTHONPATH="$CORNER_ENGINE:$PWD/next"
exec python3 -B -P "$@"
"""

BUILD = """#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p next
cp episodes/part12/source.bin episodes/part12/candidate.mp4
sha256sum episodes/part12/candidate.mp4 > episodes/part12/candidate.sha256
"""

CONFIG = """[verify]
checker = "episodes/part12/fake_check.py"
checker_shared = ""
video_check = ["sh", "episodes/part12/run", "{checker}", "next", "--root", ".", "--force"]
video_check_deep = ["sh", "episodes/part12/run", "{checker}", "next", "--root", ".", "--force", "--deep"]
engine_check = ["sh", "episodes/part12/run", "engine/check.py", "next", "{master}"]
pass_prefix = "PASS next "

[[verify.reviews]]
name = "gates"
script = "episodes/part12/gates.py"
command = ["sh", "episodes/part12/run", "episodes/part12/gates.py"]
required = true

[[verify.reviews]]
name = "master"
script = "episodes/part12/review.py"
command = ["sh", "episodes/part12/run", "episodes/part12/review.py", "{master}"]
required = true
"""


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    return sha_bytes(Path(path).read_bytes())


def make_root():
    root = Path(tempfile.mkdtemp(dir="/var/tmp", prefix="corner-release-test-")) / "corner"
    root.mkdir()
    (root / "films").mkdir()
    (root / ".gitignore").write_text("episodes/part12/candidate.mp4\nepisodes/part12/candidate.sha256\nepisodes/part12/audio/\nepisodes/part12/checks/\nepisodes/part12/work/\nepisodes/part12/media/\n")
    engine = root / "engine"
    engine.mkdir()
    (engine / "registry.py").write_text("def lookup(key):\n    return key\n")
    (engine / "check.py").write_text(
        "import sys\n\ndef main():\n    print('PASS', sys.argv[1], 'fake engine check')\n\n"
        "if __name__ == '__main__':\n    main()\n"
    )
    part = root / "episodes/part12"
    from fixture_slot import prepare
    from common import TOOLS
    part = prepare(root,12)
    (part / "SCRIPT.md").write_text("# The Test Room\n\nA small synthetic episode.\n")
    (part / "approved.json").write_text("{}\n")
    (part / "requirements.txt").write_text("")
    (part / "source.bin").write_bytes(b"THE APPROVED MASTER BYTES\n")
    (part / "gates.py").write_text("print('PASS gates')\n")
    (part / "fake_check.py").write_text("print('PASS next fake video check')\n")
    (part / "review.py").write_text(
        "import sys\nfrom pathlib import Path\nassert Path(sys.argv[1]).is_file(), sys.argv[1]\n"
        "print('PASS review', sys.argv[1])\n"
    )
    # Isolate the checker dependency in this synthetic tool copy only.
    destination=root.parent/'tools'
    shutil.copy2(TOOLS/'tests/fixtures/fake_video_check.py',destination/'video_check.py')
    shutil.copy2(TOOLS/'release/corner-release',destination/'corner/release/corner-release')
    shutil.copy2(TOOLS/'corner.toml',destination/'corner/corner.toml')
    config = destination/'corner/corner.toml'
    config.write_text(config.read_text().replace('/workspace/tools/corner/release/corner-release',
                                                 str(destination/'corner/release/corner-release')))
    shutil.copytree(TOOLS/'tests',destination/'corner/tests')
    template=destination/'corner/templates/directed-v1/release.toml'
    old=template.read_text()
    checker=next(x for x in old.splitlines() if x.startswith('checker_shared = '))
    template.write_text(old.replace(checker,f'checker_shared = "{destination}/video_check.py"'))
    for path in (destination/'corner').rglob('*.py'):
        if 'tests' in path.parts:
            continue
        old=path.read_text()
        updated=old.replace('/workspace/tools/video_check.py',str(destination/'video_check.py'))
        updated=updated.replace('/dev/shm/corner-locks',str(root.parent/'locks'))
        if old!=updated:
            path.write_text(updated)

    out = root / "episodes/part12"
    (part / "EPISODE.md").write_text("# Part 12\n")
    master = b"THE APPROVED MASTER BYTES\n"
    (out / "candidate.mp4").write_bytes(master)
    digest = sha_bytes(master)
    (out / "candidate.sha256").write_text(f"{digest}  episodes/part12/candidate.mp4\n")
    (out / "captions.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nTest\n")
    verification = out / "checks"
    evidence(out, digest, master)
    manifest = {
        path.relative_to(engine).as_posix(): sha_file(path)
        for path in sorted(engine.rglob("*"))
        if path.is_file()
    }
    (verification / "candidate-engine.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    (root / "FILMMAKING.md").write_text("# The Corner guide\n\n## Continuity facts\n\nPart 11 was released.\n")
    (root / "PLAN_NEXT.md").write_text("Plan The Test Room Part 12. Then continue.\n")
    (root / "PROMPT_TEMPLATE.md").write_text("template\n")
    (verification/'guide-draft.md').write_text('Draft for synthetic slot\n')
    setup='from pathlib import Path; from fixture_slot import stamped,bound_reports; p=Path.cwd(); stamped(p,12); bound_reports(p,12)'
    env=dict(os.environ,PYTHONPATH=os.pathsep.join(str(x) for x in
             [destination/'corner/tests',destination/'corner']))
    subprocess.run([PY,'-B','-P','-c',setup],cwd=root,check=True,env=env)
    subprocess.run(["git", "init", "-q"], cwd=root.parent, check=True)
    subprocess.run(["git", "config", "user.name", "test"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.email", "test@localhost"], cwd=root, check=True)
    subprocess.run(["git", "add", ".gitignore", "engine", "episodes/part12"], cwd=root, check=True)
    subprocess.run(["git", "add", "--", "tools"],cwd=root.parent,check=True)
    subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@localhost",
                    "commit", "-qm", "episode"], cwd=root, check=True)
    return root, digest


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

    def release_to_guides(self):
        self.run_step("approve", "--sha", self.sha)
        self.run_step("promote", "--sha", self.sha)
        self.run_step("verify", "--sha", self.sha)
        output = self.run_step("guides", "--sha", self.sha, expect=10)
        self.assertIn("next: edit", output)
        self.finish_card()

    def finish_card(self):
        card = self.root / "episodes/part12/EPISODE.md"
        card.write_text(card.read_text().replace("TODO", "fact"))
        film = self.root / "FILMMAKING.md"
        film.write_text(
            film.read_text()
            + f"\nMaster SHA-256 {self.sha}.\nScript ../archive/corner/part12/SCRIPT.md, ending on frame 7.\n"
        )

    def test_full_release(self):
        (self.root/"repo_map.py").write_text(
            "from pathlib import Path\n"
            "assert not Path('episodes/part12').exists()\n"
            "assert Path('../archive/corner/part12/checks/delivery.json').exists()\n"
            "Path('REPO_MAP.txt').write_text('refreshed')\n")
        self.release_to_guides()
        checks = json.loads((self.root/"episodes/part12/checks/master.json").read_text())["checks"]
        self.assertIn("candidate verified", next(r["detail"] for r in checks if r["name"]=="engine-check"))
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.root, text=True).strip()
        self.assertIn(commit, (self.root / "episodes/part12/EPISODE.md").read_text())
        subprocess.run(["git", "add", "PROMPT_TEMPLATE.md"], cwd=self.root, check=True)
        for path in ("work/temp", "checks/still.jpg"):
            item = self.root / "episodes/part12" / path
            item.parent.mkdir(exist_ok=True)
            item.touch()
        self.assertIn("DELIVERED", self.run_tool("--sha", self.sha))
        self.assertEqual((self.root/"REPO_MAP.txt").read_text(), "refreshed")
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
        self.assertEqual(3, len(git("ls-files", "films").splitlines()))
        self.assertIn(commit, git("show", "HEAD:./films/part12.md"))
        # Verify with the same isolated tool definition that wrote this synthetic delivery.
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

    def test_guide_draft_card_is_bound_to_approval_and_never_overwrites_edits(self):
        base = self.root/"episodes/part12"
        draft = (f"## Continuity facts\n\nSomething new.\n\n# Part 12 • Title\n"
                 f"Master • films/part12.mp4\nSHA-256 • {self.sha}\nSource commit • SOURCE_COMMIT\n"
                 "Script • ../archive/corner/part12/SCRIPT.md\nFrames • 999\nDuration • pending\n"
                 "Cast • A\nWardrobe • tux\nObjects and owners • none\nEnding • cut\nContinuity • open\n")
        (base/"checks/guide-draft.md").write_text(draft)
        self.run_tool("--sha", self.sha, expect=10)
        card = base/"EPISODE.md"
        text = card.read_text()
        self.assertIn("Cast • A", text)
        self.assertNotIn("999", next(x for x in text.splitlines() if x.startswith("Frames")))
        self.assertIn(json.loads((base/"checks/release/approval.json").read_text())["commit"], text)
        card.write_text(text.replace("Cast • A", "Cast • Edited"))
        self.run_tool("--sha", self.sha, expect=10)
        self.assertIn("Cast • Edited", card.read_text())
        self.assertNotIn("Something new", (self.root/"FILMMAKING.md").read_text())

    def test_delivery_refuses_new_unverified_media(self):
        self.release_to_guides()
        path = self.root/"episodes/part12/media/texture.png"
        path.parent.mkdir(exist_ok=True)
        path.touch()
        self.assertIn("new input", self.run_tool("--sha", self.sha, expect=3))

    def test_ship_preserves_existing_files_and_episode(self):
        self.release_to_guides()
        card = self.root / "films/part12.md"
        card.write_text("mine")
        self.run_tool("--sha", self.sha, expect=3)
        self.assertEqual(card.read_text(), "mine")
        self.assertTrue((self.root / "episodes/part12/candidate.mp4").is_file())
        self.assertFalse((self.root / "films/part12.mp4").exists())

    def test_commit_failure_keeps_inputs(self):
        self.release_to_guides()
        hook = self.root.parent / ".git/hooks/pre-commit"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.run_tool("--sha", self.sha, expect=3)
        self.assertEqual([], list((self.root / "films").iterdir()))
        self.assertTrue((self.root / "episodes/part12/candidate.mp4").is_file())

    def test_ship_checks_episode_number_and_measurements(self):
        self.release_to_guides()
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
        self.release_to_guides()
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

    def test_defaults_use_the_episode_directory(self):
        self.assertIn("next", DEFAULTS["verify"]["video_check"])
        self.assertNotIn("{ep}", DEFAULTS["verify"]["video_check"])
        self.assertIn("next", DEFAULTS["verify"]["video_check_deep"])

    def test_resume_after_guides_requires_the_edits(self):
        self.run_step("approve", "--sha", self.sha)
        self.run_step("promote", "--sha", self.sha)
        self.run_step("verify", "--sha", self.sha)
        self.run_step("guides", "--sha", self.sha, expect=10)
        output = self.run_tool("--from", "deliver", "--until", "deliver", "--sha", self.sha, expect=1)
        self.assertIn("FILMMAKING.md does not mention", output)
        film = self.root / "FILMMAKING.md"
        film.write_text(film.read_text() + f"\n{self.sha}\n../archive/corner/part12/SCRIPT.md\n")
        self.finish_card()
        output = self.run_tool("--from", "deliver", "--until", "deliver", "--sha", self.sha)
        self.assertIn("DELIVERED", output)

    def test_dry_run_plans_and_writes_nothing(self):
        output = self.run_tool("--dry-run", "--sha", self.sha)
        self.assertIn("PLAN", output)
        self.assertIn("RESULT ok", output)
        self.assertFalse((self.root / "films/part12.mp4").exists())
        self.assertEqual("# Part 12\n", (self.root / "episodes/part12/EPISODE.md").read_text())
        self.assertFalse((self.root / "episodes/part12/checks/release" / "state.json").exists())

    def test_json_output_is_one_object(self):
        output = self.run_step("approve", "--sha", self.sha, "--json")
        payload = json.loads(output.strip())
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["episode"], 12)
        self.assertEqual(payload["step"], "approve")


if __name__ == "__main__":
    unittest.main()
