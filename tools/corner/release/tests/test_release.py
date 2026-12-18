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

WRAPPER = """#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PATH=/workspace/venv/bin:$PATH
export PYTHONDONTWRITEBYTECODE=1
export CORNER_ENGINE="$PWD/engine"
export PYTHONPATH="$CORNER_ENGINE:$PWD/part12"
exec python3 -B -P "$@"
"""

BUILD = """#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out/part12
cp part12/source.bin out/part12/candidate.mp4
sha256sum out/part12/candidate.mp4 > out/part12/candidate.sha256
"""

CONFIG = """[verify]
checker = "part12/fake_check.py"
checker_shared = ""
video_check = ["sh", "part12/run", "{checker}", "{ep}", "--root", ".", "--force"]
video_check_deep = ["sh", "part12/run", "{checker}", "{ep}", "--root", ".", "--force", "--deep"]
engine_check = ["sh", "part12/run", "engine/check.py", "part12", "{master}"]
pass_prefix = "PASS part12 "

[[verify.reviews]]
name = "gates"
script = "part12/gates.py"
command = ["sh", "part12/run", "part12/gates.py"]
required = true

[[verify.reviews]]
name = "master"
script = "part12/review.py"
command = ["sh", "part12/run", "part12/review.py", "{master}"]
required = true
"""


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    return sha_bytes(Path(path).read_bytes())


def make_root():
    root = Path(tempfile.mkdtemp(dir="/var/tmp", prefix="corner-release-test-"))
    engine = root / "engine"
    engine.mkdir()
    (engine / "registry.py").write_text("def lookup(key):\n    return key\n")
    (engine / "check.py").write_text(
        "import sys\n\ndef main():\n    print('PASS', sys.argv[1], 'fake engine check')\n\n"
        "if __name__ == '__main__':\n    main()\n"
    )
    part = root / "part12"
    part.mkdir()
    (part / "SCRIPT.md").write_text("# The Test Room\n\nA small synthetic episode.\n")
    (part / "approved.json").write_text("{}\n")
    (part / "requirements.txt").write_text("")
    (part / "source.bin").write_bytes(b"THE APPROVED MASTER BYTES\n")
    (part / "gates.py").write_text("print('PASS gates')\n")
    (part / "fake_check.py").write_text("print('PASS part12 fake video check')\n")
    (part / "review.py").write_text(
        "import sys\nfrom pathlib import Path\nassert Path(sys.argv[1]).is_file(), sys.argv[1]\n"
        "print('PASS review', sys.argv[1])\n"
    )
    (part / "run").write_text(WRAPPER)
    (part / "run").chmod(0o755)
    (part / "release.toml").write_text(CONFIG)
    build = root / "build_part12.sh"
    build.write_text(BUILD)
    build.chmod(0o755)

    out = root / "out" / "part12"
    out.mkdir(parents=True)
    master = b"THE APPROVED MASTER BYTES\n"
    (out / "candidate.mp4").write_bytes(master)
    digest = sha_bytes(master)
    (out / "candidate.sha256").write_text(f"{digest}  out/part12/candidate.mp4\n")
    (out / "captions.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nTest\n")
    verification = out / "verification"
    verification.mkdir()
    manifest = {
        path.relative_to(engine).as_posix(): sha_file(path)
        for path in sorted(engine.rglob("*"))
        if path.is_file()
    }
    (verification / "candidate-engine.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    (root / "FILMMAKING.md").write_text("# The Corner guide\n\n## Continuity facts\n\nPart 11 was released.\n")
    (root / "PLAN_NEXT.md").write_text("Plan The Test Room Part 12. Then continue.\n")
    (root / "PROMPT_TEMPLATE.md").write_text("template\n")
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "engine", "part12", "build_part12.sh"], cwd=root, check=True)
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
    shutil.rmtree(root, ignore_errors=True)


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.root, self.sha = make_root()

    def tearDown(self):
        cleanup(self.root)

    def run_tool(self, *args, expect=0):
        command = [PY, "-B", str(TOOL), "12", *args, "--project", str(self.root)]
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
        film = self.root / "FILMMAKING.md"
        film.write_text(
            film.read_text()
            + f"\nMaster SHA-256 {self.sha}.\nScript part12/SCRIPT.md, ending on frame 7.\n"
        )

    def test_full_release(self):
        self.release_to_guides()
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.root, text=True).strip()
        self.assertIn(commit, (self.root / "part12/EPISODE.md").read_text())
        self.assertIn("DELIVERED", self.run_tool("--sha", self.sha))
        self.assertEqual(sha_file(self.root / "out/part12.mp4"), self.sha)
        self.run_tool("--sha", self.sha, expect=3)

    def test_promote_needs_approval(self):
        self.run_step("promote", "--sha", self.sha, expect=3)

    def test_engine_source_change_still_refuses(self):
        self.run_step("approve", "--sha", self.sha)
        (self.root / "engine/check.py").write_text("raise ValueError")
        self.run_step("promote", "--sha", self.sha, expect=3)

    def test_modified_candidate_blocks_delivery(self):
        self.release_to_guides()
        (self.root / "out/part12/candidate.mp4").write_bytes(b"changed")
        self.run_tool("--sha", self.sha, expect=3)

    def test_detach_start_failure_is_an_environment_error(self):
        logs = self.root / "out" / "part12" / "release" / "logs"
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
        (self.root / "out" / "part12.mp4").write_bytes(b"A DIFFERENT MASTER\n")
        output = self.run_step("promote", "--sha", self.sha, expect=3)
        self.assertIn("already exists", output)

    def test_second_release_refuses_while_locked(self):
        import fcntl

        folder = Path("/dev/shm/corner-locks")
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

        folder = Path("/dev/shm/corner-locks")
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / "part12.lock", "w+") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            handle.write("777")
            handle.flush()
            output = self.run_tool("--sha", self.sha, "--detach", expect=3)
        self.assertIn("another corner-release is running for part 12", output)

    def test_status_reports_a_running_process(self):
        import fcntl

        folder = Path("/dev/shm/corner-locks")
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
        self.assertIn("part{n}", DEFAULTS["verify"]["video_check"])
        self.assertNotIn("{ep}", DEFAULTS["verify"]["video_check"])
        self.assertIn("part{n}", DEFAULTS["verify"]["video_check_deep"])

    def test_resume_after_guides_requires_the_edits(self):
        self.run_step("approve", "--sha", self.sha)
        self.run_step("promote", "--sha", self.sha)
        self.run_step("verify", "--sha", self.sha)
        self.run_step("guides", "--sha", self.sha, expect=10)
        output = self.run_tool("--from", "deliver", "--until", "deliver", "--sha", self.sha, expect=1)
        self.assertIn("FILMMAKING.md does not mention", output)
        film = self.root / "FILMMAKING.md"
        film.write_text(film.read_text() + f"\n{self.sha}\npart12/SCRIPT.md\n")
        output = self.run_tool("--from", "deliver", "--until", "deliver", "--sha", self.sha)
        self.assertIn("DELIVERED", output)

    def test_dry_run_plans_and_writes_nothing(self):
        output = self.run_tool("--dry-run", "--sha", self.sha)
        self.assertIn("PLAN", output)
        self.assertIn("RESULT ok", output)
        self.assertFalse((self.root / "out" / "part12.mp4").exists())
        self.assertFalse((self.root / "part12" / "EPISODE.md").exists())
        self.assertFalse((self.root / "out" / "part12" / "release" / "state.json").exists())

    def test_json_output_is_one_object(self):
        output = self.run_step("approve", "--sha", self.sha, "--json")
        payload = json.loads(output.strip())
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["episode"], 12)
        self.assertEqual(payload["step"], "approve")


if __name__ == "__main__":
    unittest.main()
