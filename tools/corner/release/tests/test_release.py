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
import zipfile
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
if test -e part12/frozen; then
  export CORNER_ENGINE="$PWD/part12/frozen/engine"
else
  export CORNER_ENGINE="$PWD/engine"
fi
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

PROOF = """import hashlib, json, os, sys
from pathlib import Path
mode = sys.argv[1]
base = Path(os.environ["CORNER_ENGINE"]).resolve()
if mode == "live":
    assert base == (Path.cwd() / "engine").resolve(), base
else:
    assert base == (Path.cwd() / "part12/frozen/engine").resolve(), base
frames = [0, 3, 7]
payload = Path("part12/source.bin").read_bytes()
rgb = {str(frame): hashlib.sha256(payload + b":" + str(frame).encode()).hexdigest() for frame in frames}
out = Path(f"out/part12/verification/release/{mode}.json")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({"frames": frames, "rgb": rgb, "renderer": "fake", "msaa": 0, "width": 64}))
print("PASS proof", mode, len(frames))
"""

CONFIG = """[verify]
checker = "part12/fake_check.py"
checker_shared = ""
video_check = ["sh", "part12/run", "{checker}", "{ep}", "--root", ".", "--force"]
video_check_deep = ["sh", "part12/run", "{checker}", "{ep}", "--root", ".", "--force", "--deep"]
engine_check = ["sh", "part12/run", "part12/frozen/engine/check.py", "part12", "{master}"]
pass_prefix = "PASS part12 "
render_proof = ["sh", "part12/run", "part12/proof.py", "{mode}"]
proof_script = "part12/proof.py"
proof_outputs = ["out/part12/verification/release/{mode}.json"]
proof_required = true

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
    (part / "proof.py").write_text(PROOF)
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
    payload = (part / "source.bin").read_bytes()
    frames = [0, 3, 7]
    rgb = {
        str(frame): hashlib.sha256(payload + b":" + str(frame).encode()).hexdigest()
        for frame in frames
    }
    release = verification / "release"
    release.mkdir()
    (release / "live.json").write_text(
        json.dumps(
            {"frames": frames, "rgb": rgb, "renderer": "fake", "msaa": 0, "width": 64},
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )

    earlier = root / "out" / "part11"
    earlier.mkdir()
    (earlier / "Part-11-production.zip").write_bytes(b"EARLIER PACKAGE\n")
    (root / "out" / "part11.mp4").write_bytes(b"EARLIER MASTER\n")
    (root / "FILMMAKING.md").write_text("# The Corner guide\n\n## Continuity facts\n\nPart 11 was released.\n")
    (root / "PLAN_NEXT.md").write_text("Plan The Test Room Part 12. Then continue.\n")
    (root / "PROMPT_TEMPLATE.md").write_text("template\n")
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
        self.scratch_dirs = []

    def tearDown(self):
        cleanup(self.root)
        for path in self.scratch_dirs:
            cleanup(path)

    def make_scratch(self):
        path = Path(tempfile.mkdtemp(dir="/var/tmp", prefix="corner-release-restore-"))
        self.scratch_dirs.append(path)
        return path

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
        plan = (self.root / "PLAN_NEXT.md").read_text()
        self.assertTrue(plan.startswith("Plan The Test Room Part 13."), plan)
        card = (self.root / "part12" / "EPISODE.md").read_text()
        self.assertIn(self.sha, card)
        self.assertLessEqual(len(card.splitlines()), 15)
        self.assertIn("Master: out/part12.mp4", card)

        output = self.run_tool("--from", "pack", "--until", "pack", "--sha", self.sha)
        self.assertIn("PACKED", output)
        archive = self.root / "out" / "part12" / "Part-12-production.zip"
        self.assertTrue(archive.is_file())
        self.assertTrue(Path(str(archive) + ".sha256").is_file())
        with zipfile.ZipFile(archive) as bundle:
            record = json.loads(bundle.read("input-manifest.json"))
            self.assertIn("part12/frozen/engine/registry.py", record)
            self.assertIn("part12/frozen/release/corner-release", record)
            self.assertIn("part12/EPISODE.md", record)
            self.assertIn("out/part12/verification/master.json", record)
            self.assertNotIn("out/part12.mp4", record)
            self.assertEqual(bundle.read("FILMMAKING.md"), (self.root / "FILMMAKING.md").read_bytes())

        scratch = self.make_scratch()
        output = self.run_tool("--from", "rebuild", "--until", "rebuild", "--sha", self.sha, "--scratch", str(scratch))
        self.assertIn("REBUILD identical", output)
        reproduction = json.loads(
            (self.root / "out" / "part12" / "verification" / "reproduction.json").read_text()
        )
        self.assertEqual(reproduction["status"], "identical")
        self.assertEqual(reproduction["rebuilt_sha256"], self.sha)

        output = self.run_tool("--from", "deliver", "--sha", self.sha)
        self.assertIn("DELIVERED", output)
        delivery = self.root / "out" / "part12" / "delivery"
        sums = delivery / "SHA256SUMS"
        self.assertTrue(sums.is_file())
        checked = subprocess.run(
            ["sha256sum", "--check", "--quiet", "SHA256SUMS"],
            cwd=delivery,
            capture_output=True,
            text=True,
        )
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertEqual((delivery / "part12.mp4").read_bytes(), (self.root / "out" / "part12.mp4").read_bytes())

        payload = json.loads(self.run_tool("--status", "--json"))
        self.assertEqual(payload["result"], "released")
        self.assertIsNone(payload["next_step"])
        self.assertEqual(len(payload["steps"]), 7)
        self.assertIsNone(payload["running"])

    def test_bytecode_never_blocks_or_enters_the_seal(self):
        cache = self.root / "engine" / "__pycache__"
        cache.mkdir()
        (cache / "check.cpython-314.pyc").write_bytes(b"\x00bytecode")
        record_path = self.root / "out" / "part12" / "verification" / "candidate-engine.json"
        record = json.loads(record_path.read_text())
        record["__pycache__/check.cpython-314.pyc"] = sha_file(cache / "check.cpython-314.pyc")
        record_path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        self.run_step("approve", "--sha", self.sha)
        output = self.run_step("promote", "--sha", self.sha)
        self.assertIn("PROMOTE ignoring 1 bytecode entries in candidate-engine.json", output)
        frozen = self.root / "part12" / "frozen"
        sealed = sorted(p.relative_to(frozen / "engine").as_posix()
                        for p in (frozen / "engine").rglob("*"))
        self.assertEqual(sealed, ["check.py", "registry.py"])
        manifest = json.loads((frozen / "manifest.json").read_text())
        self.assertEqual(sorted(manifest), ["check.py", "registry.py"])
        self.run_step("verify", "--sha", self.sha)

    def test_engine_source_change_still_refuses(self):
        (self.root / "engine" / "registry.py").write_text("def lookup(key):\n    return None\n")
        self.run_step("approve", "--sha", self.sha)
        output = self.run_step("promote", "--sha", self.sha, expect=3)
        self.assertIn("the live engine changed after the candidate was reviewed", output)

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

    def test_existing_package_name_refuses(self):
        self.release_to_guides()
        self.run_tool("--from", "pack", "--until", "pack", "--sha", self.sha)
        output = self.run_tool("--from", "pack", "--until", "pack", "--sha", self.sha, expect=3)
        self.assertIn("already exists", output)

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

    def test_config_carries_pack_and_rebuild_forward(self):
        local = self.root / "part12" / "release.toml"
        backup = local.read_text()
        local.unlink()
        earlier = self.root / "part11"
        earlier.mkdir()
        (earlier / "release.toml").write_text(
            """
[episode]
title = "Not carried"
[verify]
video_check = ["sh", "part11/run", "{checker}", "part11", "--root", "{root}", "--force"]
engine_check = ["echo", "NOT CARRIED"]
[[verify.reviews]]
name = "gates"
command = ["echo", "NOT CARRIED"]
[pack]
extra_sources = ["out/part11/compare.json", "out/part11/missing.json"]
[rebuild]
commands = [["bash", "build_part11.sh"], ["test", "-e", "out/part11/candidate.mp4"]]
"""
        )
        (self.root / "out" / "part12" / "compare.json").write_text("{}\n")
        for stamp in ("01", "02", "03"):
            (self.root / "out" / "part12" / "iterations" / stamp).mkdir(parents=True)
        try:
            cfg = load(Project(self.root, 12), TOOL.parent / "episodes")
        finally:
            local.write_text(backup)
        self.assertEqual(cfg["pack"]["extra_sources"], ["out/part12/compare.json"])
        self.assertEqual(cfg["pack"]["iterations"], ["01", "02", "03"])
        self.assertEqual(cfg["rebuild"]["commands"][0], ["bash", "build_part12.sh"])
        self.assertEqual(cfg["rebuild"]["commands"][1], ["test", "-e", "out/part12/candidate.mp4"])
        self.assertEqual(cfg["verify"]["video_check"], DEFAULTS["verify"]["video_check"])
        self.assertEqual(len(cfg["verify"]["reviews"]), len(DEFAULTS["verify"]["reviews"]))
        self.assertEqual(cfg["episode"]["title"], "")
        self.assertEqual(cfg["_carried"], ["pack", "rebuild"])
        self.assertIn("part11/release.toml", cfg["_carried_from"])

    def test_resume_after_guides_requires_the_edits(self):
        self.run_step("approve", "--sha", self.sha)
        self.run_step("promote", "--sha", self.sha)
        self.run_step("verify", "--sha", self.sha)
        self.run_step("guides", "--sha", self.sha, expect=10)
        output = self.run_tool("--from", "pack", "--until", "pack", "--sha", self.sha, expect=1)
        self.assertIn("FILMMAKING.md does not mention", output)
        film = self.root / "FILMMAKING.md"
        film.write_text(film.read_text() + f"\n{self.sha}\npart12/SCRIPT.md\n")
        output = self.run_tool("--from", "pack", "--until", "pack", "--sha", self.sha)
        self.assertIn("PACKED", output)

    def test_tampered_member_fails_rebuild(self):
        self.release_to_guides()
        self.run_tool("--from", "pack", "--until", "pack", "--sha", self.sha)
        archive = self.root / "out" / "part12" / "Part-12-production.zip"
        tampered = self.root / "out" / "part12" / "Tampered.zip"
        with zipfile.ZipFile(archive) as source, zipfile.ZipFile(tampered, "x") as target:
            for info in source.infolist():
                data = source.read(info.filename)
                if info.filename == "part12/source.bin":
                    data = b"TAMPERED BYTES\n"
                target.writestr(info.filename, data)
        digest = sha_file(tampered)
        Path(str(tampered) + ".sha256").write_text(f"{digest}  {tampered.name}\n")
        record = self.root / "out" / "part12" / "release" / "package.json"
        data = json.loads(record.read_text())
        data["sha256"] = digest
        record.chmod(0o644)
        record.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
        scratch = self.make_scratch()
        output = self.run_tool(
            "--from",
            "rebuild",
            "--sha",
            self.sha,
            "--package",
            str(tampered),
            "--scratch",
            str(scratch),
            expect=1,
        )
        self.assertIn("source.bin", output)

    def test_plain_rerun_resumes_after_the_guides_edits(self):
        self.release_to_guides()
        output = self.run_tool("--sha", self.sha)
        self.assertIn("PACKED", output)
        self.assertIn("REBUILD identical", output)
        self.assertIn("DELIVERED", output)
        self.assertTrue((self.root / "out" / "part12" / "delivery" / "SHA256SUMS").is_file())

    def test_external_archive_rebuilds_without_a_pack_record(self):
        self.release_to_guides()
        self.run_tool("--from", "pack", "--until", "pack", "--sha", self.sha)
        archive = self.root / "out" / "part12" / "Part-12-production.zip"
        record = self.root / "out" / "part12" / "release" / "package.json"
        record.chmod(0o644)
        record.unlink()
        scratch = self.make_scratch()
        output = self.run_tool(
            "--from",
            "rebuild",
            "--until",
            "rebuild",
            "--sha",
            self.sha,
            "--package",
            str(archive),
            "--scratch",
            str(scratch),
        )
        self.assertIn("REBUILD identical", output)
        self.assertTrue((scratch / "verification" / "reproduction.json").is_file())
        self.assertFalse((self.root / "out" / "part12" / "verification" / "reproduction.json").exists())

    def test_dry_run_plans_and_writes_nothing(self):
        output = self.run_tool("--dry-run", "--sha", self.sha)
        self.assertIn("PLAN", output)
        self.assertIn("RESULT ok", output)
        self.assertFalse((self.root / "out" / "part12.mp4").exists())
        self.assertFalse((self.root / "part12" / "frozen").exists())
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
