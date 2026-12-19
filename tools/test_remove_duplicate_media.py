import contextlib
import fcntl
import hashlib
import importlib.util
import io
import json
import os
import random
import re
import signal
import stat
import subprocess
import sys
import tempfile
import time
import tokenize
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve()
TOOL = HERE.with_name("remove_duplicate_media.py")

spec = importlib.util.spec_from_file_location("remove_duplicate_media", TOOL)
rdm = importlib.util.module_from_spec(spec)
sys.modules["remove_duplicate_media"] = rdm
spec.loader.exec_module(rdm)


def blob(seed, size=6000):
    return random.Random(seed).randbytes(size)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(path):
    whole = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            whole.update(chunk)
    return whole.hexdigest()


def snapshot(root):
    state = {}
    for base, folders, files in os.walk(root):
        for name in folders + files:
            full = os.path.join(base, name)
            info = os.lstat(full)
            rel = os.path.relpath(full, root)
            if stat.S_ISDIR(info.st_mode):
                state[rel] = ["dir", info.st_mode]
                continue
            record = [info.st_mode, info.st_size, info.st_mtime_ns, info.st_uid, info.st_gid, info.st_nlink]
            if stat.S_ISREG(info.st_mode):
                record.append(digest(full))
            elif stat.S_ISLNK(info.st_mode):
                record.append(os.readlink(full))
            state[rel] = record
    return state


def regular_files(root):
    found = {}
    for base, _folders, files in os.walk(root):
        for name in files:
            full = os.path.join(base, name)
            if stat.S_ISREG(os.lstat(full).st_mode):
                found[os.path.relpath(full, root)] = digest(full)
    return found


def run_main(root, *args, hooks=None):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = rdm.main(["--root", str(root), *map(str, args)], hooks=hooks)
    return code, out.getvalue(), err.getvalue()


class Tree:
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory(prefix="remove-dups-test-")
        self.base = Path(os.path.realpath(self.temp.name))
        self.root = self.base / "ws"
        self.side = self.base / "side"
        self.root.mkdir()
        self.side.mkdir()
        (self.root / "archive" / "moves").mkdir(parents=True)
        self.now = time.time()

    def close(self):
        self.temp.cleanup()

    def put(self, rel, data, age=7200):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        stamp = int((self.now - age) * 1e9)
        os.utime(path, ns=(stamp, stamp))
        return path

    def films(self, films):
        for number, data in films.items():
            self.put(f"corner/films/part{number}.mp4", data)
            self.put(f"corner/films/part{number}.md", f"# Part {number}\n- **SHA-256** {sha(data)}\n".encode())

    def inventories(self, wav, mp4):
        folder = self.root / "archive" / "corner"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "optional-delete-wav.txt").write_text("\n".join(wav) + "\n")
        (folder / "optional-delete-mp4.txt").write_text("\n".join(mp4) + "\n")


FILM1, FILM2 = blob(20, 7000), blob(21, 7500)
A, B, M, H, S1, T1, T2, U, DIFF1, DIFF2, HARD = (blob(n) for n in (1, 2, 4, 5, 6, 7, 8, 9, 50, 51, 60))
SMALL = blob(99, 100)

DOC = """Historical: ../archive/corner/part9/historic/ keeps the old car.
The mixer ../archive/corner/part6/audio/mix.py reads its stems.
The whole archive is described in [archive](../archive/corner/).
Missing: ../archive/corner/part9/nowhere/gone.wav and archive/corner/partN/SCRIPT.md
"""

WAV_LIST = [
    "archive/corner/part5/out/a_one.wav",
    "archive/corner/part6/out/a_two.wav",
    "archive/corner/part5/out/deep/er/b.wav",
    "archive/corner/part7/out/b.wav",
    "archive/corner/part8/out/sub/b.wav",
    "archive/corner/part5/out/unique.wav",
    "archive/corner/part7/out/t.wav",
    "archive/corner/part8/out/t2a.wav",
    "archive/corner/part9/out/t2b.wav",
    "archive/corner/part6/out/m.wav",
    "archive/corner/part6/audio/part6/stem.wav",
    "archive/corner/part8/out/stem_copy.wav",
    "archive/corner/part9/historic/h.wav",
    "archive/corner/part8/out/h_copy.wav",
    "archive/corner/part8/out/hard.wav",
    "archive/corner/part8/out/link.wav",
    "archive/corner/part8/out/young.wav",
    "archive/corner/part8/out/tiny1.wav",
    "archive/corner/part8/out/tiny2.wav",
    "archive/corner/part8/out/missing.wav",
    "/etc/passwd",
    "archive/corner/../../x.wav",
    ".git/objects/x",
    "corner/library/vo/cache/take-a.wav",
    "archive/corner/part5/out/diff1.wav",
    "archive/corner/part5/out/unique.wav",
]
MP4_LIST = [
    "archive/corner/part9/out/candidate.mp4",
    "corner/films/part1.mp4",
]
EXPECTED = {
    "archive/corner/part5/out/a_one.wav",
    "archive/corner/part6/out/a_two.wav",
    "archive/corner/part5/out/deep/er/b.wav",
    "archive/corner/part8/out/sub/b.wav",
    "archive/corner/part9/out/t2b.wav",
    "archive/corner/part9/out/candidate.mp4",
    "archive/corner/part6/out/m.wav",
    "archive/corner/part8/out/stem_copy.wav",
    "archive/corner/part8/out/h_copy.wav",
}


def build_standard(tree):
    tree.films({1: FILM1, 2: FILM2})
    tree.put("corner/library/vo/cache/take-a.wav", A)
    tree.put("corner/FILMMAKING.md", DOC.encode())
    tree.put("tools/corner/tests/test_fixture.py", b'FIXTURE = "../archive/corner/part5/out/deep/"\n')
    tree.put("archive/corner/part6/audio/mix.py", b"print('mix')\n")
    tree.put("archive/corner/part6/audio/part6/stem.wav", S1)
    tree.put("archive/corner/part9/historic/h.wav", H)
    tree.put("archive/corner/part5/out/a_one.wav", A)
    tree.put("archive/corner/part6/out/a_two.wav", A)
    tree.put("archive/corner/part5/out/deep/er/b.wav", B)
    tree.put("archive/corner/part7/out/b.wav", B)
    tree.put("archive/corner/part8/out/sub/b.wav", B)
    tree.put("archive/corner/part5/out/unique.wav", U)
    tree.put("archive/corner/part7/out/t.wav", T1)
    tree.put("test/exp/t.wav", T1)
    tree.put("archive/corner/part8/out/t2a.wav", T2)
    tree.put("archive/corner/part9/out/t2b.wav", T2)
    tree.put("test/exp/t2.wav", T2)
    tree.put("archive/corner/part9/out/candidate.mp4", FILM1)
    tree.put("archive/corner/part5/delivery/master.wav", M)
    tree.put("archive/corner/part6/out/m.wav", M)
    tree.put("archive/corner/part8/out/stem_copy.wav", S1)
    tree.put("archive/corner/part8/out/h_copy.wav", H)
    os.chmod(tree.root / "archive/corner/part5/out/a_one.wav", 0o640)
    os.chmod(tree.root / "archive/corner/part6/out/a_two.wav", 0o755)
    twin = tree.put("elsewhere/hard-twin.wav", HARD)
    (tree.root / "archive/corner/part8/out").mkdir(parents=True, exist_ok=True)
    os.link(twin, tree.root / "archive/corner/part8/out/hard.wav")
    os.symlink("../../../../corner/library/vo/cache/take-a.wav", tree.root / "archive/corner/part8/out/link.wav")
    tree.put("archive/corner/part8/out/young.wav", A, age=10)
    tree.put("archive/corner/part8/out/tiny1.wav", SMALL)
    tree.put("archive/corner/part8/out/tiny2.wav", SMALL)
    tree.put("archive/corner/part5/out/diff1.wav", DIFF1)
    tree.put("elsewhere/diff2.wav", DIFF2)
    tree.inventories(WAV_LIST, MP4_LIST)


class Spy(rdm.Hooks):
    def __init__(self, **handlers):
        self.handlers = handlers
        self.armed = False
        self.calls = []

    def fire(self, name, arg):
        self.calls.append(name)
        handler = self.handlers.get(name)
        if handler and (self.armed or name in ("after_scan", "after_plan")):
            handler(arg)

    def after_scan(self, remover):
        self.fire("after_scan", remover)

    def after_plan(self, remover):
        self.armed = True
        self.fire("after_plan", remover)

    def before_compare(self, item):
        self.fire("before_compare", item)

    def after_compare(self, item):
        self.fire("after_compare", item)

    def after_verify(self, item):
        self.fire("after_verify", item)

    def before_unlink(self, item):
        self.fire("before_unlink", item)

    def after_unlink(self, item):
        self.fire("after_unlink", item)


class Base(unittest.TestCase):
    def setUp(self):
        self.tree = Tree()
        self.addCleanup(self.tree.close)
        build_standard(self.tree)
        self.root = self.tree.root
        self.side = self.tree.side
        self.before = snapshot(self.root)
        self.before_files = regular_files(self.root)
        self.runs = 0

    def dry(self, *args, hooks=None, manifest=None):
        extra = ["--manifest", manifest] if manifest else ["--no-manifest"]
        code, out, _err = run_main(self.root, "--json", *extra, *args, hooks=hooks)
        return code, json.loads(out)

    def apply(self, *args, hooks=None, expect=None):
        self.runs += 1
        plan = expect or self.dry(*args)[1]["plan"]["id"]
        manifest = self.side / f"run{self.runs}.manifest.json"
        code, out, _err = run_main(self.root, "--apply", "--expect-plan-id", plan, "--manifest", manifest, "--json", *args, hooks=hooks)
        return code, json.loads(out), manifest

    def deleted(self):
        return set(self.before_files) - set(regular_files(self.root))

    def flip(self, rel, keep_time=True):
        path = self.root / rel
        data = path.read_bytes()
        stamp = path.stat().st_mtime_ns
        path.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
        if keep_time:
            os.utime(path, ns=(stamp, stamp))

    def planned(self, report=None, *args):
        report = report or self.dry(*args)[1]
        return report

    def proposal(self, *args):
        manifest = self.side / f"proposal{time.monotonic_ns()}.manifest.json"
        code, report = self.dry(*args, manifest=manifest)
        return code, report, json.loads(manifest.read_text())


class PlanningTest(Base):
    def test_dry_run_changes_nothing(self):
        code, report = self.dry()
        self.assertEqual(code, 0)
        self.assertEqual(report["mode"], "dry-run")
        self.assertEqual(snapshot(self.root), self.before)

    def test_dry_run_proposes_exactly_the_expected_files(self):
        _code, report, manifest = self.proposal()
        self.assertEqual({row["path"] for row in manifest["deletions"]}, EXPECTED)
        self.assertEqual(report["plan"]["deletions"], len(EXPECTED))
        self.assertEqual(manifest["kind"], "proposed")

    def test_the_proposal_manifest_is_the_only_thing_a_dry_run_writes(self):
        manifest = self.side / "p.manifest.json"
        self.dry(manifest=manifest)
        self.assertTrue(manifest.is_file())
        self.assertEqual(snapshot(self.root), self.before)

    def test_default_manifest_lands_in_the_move_logs_folder(self):
        code, _out, _err = run_main(self.root, "--json")
        self.assertEqual(code, 0)
        made = list((self.root / "archive" / "moves").glob("duplicate-removal-*-proposed.manifest.json"))
        self.assertEqual(len(made), 1)
        self.assertEqual(stat.S_IMODE(made[0].stat().st_mode), 0o644)

    def test_unique_files_are_never_planned(self):
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        for rel in ("archive/corner/part5/out/unique.wav", "archive/corner/part5/out/diff1.wav"):
            self.assertNotIn(rel, paths)

    def test_same_size_different_content_is_not_a_duplicate(self):
        self.assertEqual(len(DIFF1), len(DIFF2))
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertNotIn("archive/corner/part5/out/diff1.wav", paths)

    def test_a_library_copy_lets_every_list_copy_go(self):
        rows = {row["path"]: row for row in self.proposal()[2]["deletions"]}
        for rel in ("archive/corner/part5/out/a_one.wav", "archive/corner/part6/out/a_two.wav"):
            self.assertEqual(rows[rel]["survivor"]["path"], "corner/library/vo/cache/take-a.wav")
            self.assertEqual(rows[rel]["survivor"]["class"], "library")

    def test_a_finished_film_is_the_survivor_of_a_candidate_copy(self):
        row = {row["path"]: row for row in self.proposal()[2]["deletions"]}["archive/corner/part9/out/candidate.mp4"]
        self.assertEqual((row["survivor"]["path"], row["survivor"]["class"]), ("corner/films/part1.mp4", "film"))

    def test_an_archive_copy_off_the_lists_is_a_survivor(self):
        row = {row["path"]: row for row in self.proposal()[2]["deletions"]}["archive/corner/part6/out/m.wav"]
        self.assertEqual((row["survivor"]["path"], row["survivor"]["class"]), ("archive/corner/part5/delivery/master.wav", "archive"))

    def test_list_only_duplicates_keep_the_shortest_path(self):
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertNotIn("archive/corner/part7/out/b.wav", paths)
        self.assertIn("archive/corner/part5/out/deep/er/b.wav", paths)
        self.assertIn("archive/corner/part8/out/sub/b.wav", paths)

    def test_a_copy_only_in_an_experiment_folder_does_not_count(self):
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertNotIn("archive/corner/part7/out/t.wav", paths)
        self.assertNotIn("archive/corner/part8/out/t2a.wav", paths)
        self.assertIn("archive/corner/part9/out/t2b.wav", paths)

    def test_the_other_copies_are_recorded_as_alternates(self):
        row = {row["path"]: row for row in self.proposal()[2]["deletions"]}["archive/corner/part9/out/t2b.wav"]
        self.assertEqual(row["survivor"]["path"], "archive/corner/part8/out/t2a.wav")
        self.assertEqual(row["alternates"], [{"path": "test/exp/t2.wav", "class": "loose"}])

    def test_trust_turns_an_experiment_copy_into_a_survivor(self):
        _code, report, manifest = self.proposal("--trust", "test/exp")
        paths = {row["path"] for row in manifest["deletions"]}
        self.assertEqual(paths, EXPECTED | {"archive/corner/part7/out/t.wav", "archive/corner/part8/out/t2a.wav"})
        self.assertEqual(report["accounting"].get("held_back", 0), 0)

    def test_held_back_space_is_reported(self):
        report = self.dry()[1]
        self.assertEqual(report["accounting"]["held_back"], len(T1) + len(T2))

    def test_the_plan_id_follows_the_surviving_copy(self):
        first = self.dry()[1]["plan"]["id"]
        library = self.root / "corner/library/vo/cache"
        os.rename(library / "take-a.wav", library / "take-b.wav")
        self.tree.inventories([p for p in WAV_LIST if p != "corner/library/vo/cache/take-a.wav"], MP4_LIST)
        self.assertNotEqual(first, self.dry()[1]["plan"]["id"])

    def test_the_plan_id_follows_the_checksum(self):
        first = self.dry()[1]["plan"]["id"]
        for rel in ("archive/corner/part5/out/a_one.wav", "archive/corner/part6/out/a_two.wav", "corner/library/vo/cache/take-a.wav"):
            self.flip(rel)
        self.assertNotEqual(first, self.dry()[1]["plan"]["id"])

    def test_the_accounting_adds_up(self):
        acct = self.dry()[1]["accounting"]
        self.assertEqual(acct["ceiling"], acct["proposed"] + acct["held_back"] + acct["protected_kept"] + acct["not_verified"])
        self.assertEqual(acct.get("unexplained", 0), 0)

    def test_skipped_files_are_reported_by_reason(self):
        skipped = self.dry()[1]["skipped"]
        self.assertEqual(skipped["hard-linked"]["files"], 1)
        self.assertEqual(skipped["symlink"]["files"], 1)
        self.assertEqual(skipped["too-young"]["files"], 1)
        self.assertEqual(skipped["too-small"]["files"], 2)
        self.assertEqual(skipped["missing"]["files"], 1)
        self.assertEqual(skipped["invalid-path"]["files"], 2)
        self.assertEqual(skipped["protected:ledger"]["files"], 1)
        self.assertEqual(skipped["protected:production"]["files"], 1)
        self.assertEqual(skipped["protected:finished-film"]["files"], 1)

    def test_a_repeated_listing_counts_once(self):
        report = self.dry()[1]
        self.assertEqual(report["inventories"]["repeated"], 1)

    def test_plan_id_is_stable_and_follows_content(self):
        first = self.dry()[1]["plan"]["id"]
        self.assertEqual(first, self.dry()[1]["plan"]["id"])
        changed = self.root / "archive/corner/part5/out/deep/er/b.wav"
        original = changed.read_bytes()
        stamp = changed.stat().st_mtime_ns
        changed.write_bytes(original[:-1] + bytes([original[-1] ^ 1]))
        os.utime(changed, ns=(stamp, stamp))
        self.assertNotEqual(first, self.dry()[1]["plan"]["id"])

    def test_the_manifest_records_everything_needed_to_recover(self):
        manifest = self.proposal()[2]
        self.assertEqual(manifest["format"], rdm.FORMAT)
        for row in manifest["deletions"]:
            original = self.before_files[row["path"]]
            self.assertEqual(row["sha256"], original)
            self.assertEqual(row["survivor"]["sha256"], original)
            self.assertEqual(self.before_files[row["survivor"]["path"]], original)
            self.assertNotIn(row["survivor"]["path"], {r["path"] for r in manifest["deletions"]})
            info = os.stat(self.root / row["path"])
            self.assertEqual((row["size"], row["mode"], row["uid"], row["gid"], row["mtime_ns"]),
                             (info.st_size, info.st_mode, info.st_uid, info.st_gid, info.st_mtime_ns))
            self.assertRegex(row["mode_octal"], r"^[0-7]{4}$")
        self.assertEqual(manifest["totals"]["deletions"], len(EXPECTED))
        self.assertEqual(manifest["films"]["count"], 2)
        self.assertTrue(manifest["films"]["ok"])

    def test_the_text_report_ends_with_a_result_line(self):
        code, out, _err = run_main(self.root, "--no-manifest")
        self.assertEqual(code, 0)
        self.assertRegex(out.strip().splitlines()[-1], r"^RESULT ok cmd=remove_duplicate_media mode=dry-run plan=[0-9a-f]{16} deletions=9 bytes=\d+$")
        self.assertIn("DRY RUN, nothing was deleted", out)

    def test_a_report_file_is_never_overwritten(self):
        target = self.side / "r.json"
        code, _out, _err = run_main(self.root, "--no-manifest", "--report", target)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(target.read_text())["plan"]["deletions"], len(EXPECTED))
        code, out, _err = run_main(self.root, "--no-manifest", "--report", target)
        self.assertEqual(code, 4)
        self.assertIn("never overwrites", out)

    def test_a_missing_manifest_folder_stops_before_scanning(self):
        code, out, _err = run_main(self.root, "--manifest", self.side / "nope" / "m.manifest.json")
        self.assertEqual(code, 4)
        self.assertIn("never makes folders", out)

    def test_an_existing_manifest_is_never_overwritten(self):
        target = self.side / "m.manifest.json"
        target.write_text("keep me")
        code, _out, _err = run_main(self.root, "--manifest", target)
        self.assertEqual(code, 4)
        self.assertEqual(target.read_text(), "keep me")

    def test_a_second_run_at_the_same_time_is_refused(self):
        first = os.open(self.root / "archive/corner/optional-delete-wav.txt", os.O_RDONLY)
        self.addCleanup(os.close, first)
        fcntl.flock(first, fcntl.LOCK_EX)
        code, out, _err = run_main(self.root, "--no-manifest")
        self.assertEqual(code, 3)
        self.assertIn("lock", out)


class ProtectionTest(Base):
    def entries(self, report):
        return {item["name"]: item for item in report["protections"]}

    def test_documents_protect_the_folders_they_name(self):
        _code, report, manifest = self.proposal()
        paths = {row["path"] for row in manifest["deletions"]}
        self.assertNotIn("archive/corner/part9/historic/h.wav", paths)
        self.assertNotIn("archive/corner/part6/audio/part6/stem.wav", paths)
        evidence = [item for item in report["protections"] if item["name"] == "required-path"]
        self.assertIn("archive/corner/part9/historic", {item["prefixes"][0] for item in evidence})
        self.assertTrue(any(e.startswith("corner/FILMMAKING.md:") for item in evidence for e in item["evidence"]))

    def test_a_protected_copy_can_still_be_the_survivor(self):
        rows = {row["path"]: row for row in self.proposal()[2]["deletions"]}
        self.assertEqual(rows["archive/corner/part8/out/h_copy.wav"]["survivor"]["path"], "archive/corner/part9/historic/h.wav")
        self.assertEqual(rows["archive/corner/part8/out/h_copy.wav"]["survivor"]["class"], "protected")
        self.assertEqual(rows["archive/corner/part8/out/stem_copy.wav"]["survivor"]["path"], "archive/corner/part6/audio/part6/stem.wav")

    def test_naming_a_file_protects_its_folder_unless_that_is_too_broad(self):
        self.tree.put("corner/NOTES.md", b"See ../archive/corner/optional-delete-wav.txt and ../archive/corner/part5/out/deep/er/b.wav\n")
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertNotIn("archive/corner/part5/out/deep/er/b.wav", paths)
        self.assertIn("archive/corner/part5/out/a_one.wav", paths)

    def test_a_reference_to_the_whole_archive_protects_nothing(self):
        report = self.dry()[1]
        self.assertGreaterEqual(report["safety"]["references_ignored"], 1)
        self.assertEqual(report["plan"]["deletions"], len(EXPECTED))

    def test_missing_targets_and_placeholders_protect_nothing(self):
        self.tree.put("corner/NOTES.md", b"archive/corner/part99/SCRIPT.md archive/corner/part{n}/x.wav archive/corner/partN/\n")
        self.assertEqual(self.dry()[1]["plan"]["deletions"], len(EXPECTED))

    def test_brace_lists_and_absolute_references_work(self):
        self.tree.put("corner/NOTES.md", f"{self.root}/archive/corner/part5/out/deep/{{a,b}}.py\n".encode())
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertNotIn("archive/corner/part5/out/deep/er/b.wav", paths)

    def test_live_code_is_scanned(self):
        self.tree.put("tools/corner/cornerctl/notes.md", b"reads archive/corner/part5/out/deep/\n")
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertNotIn("archive/corner/part5/out/deep/er/b.wav", paths)

    def test_tests_and_their_fixtures_are_not_dependencies(self):
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertIn("archive/corner/part5/out/deep/er/b.wav", paths)
        self.tree.put("tools/test_something.py", b'X = "archive/corner/part5/out/deep/"\n')
        self.tree.put("tools/corner/tests/other.md", b"archive/corner/part5/out/deep/\n")
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertIn("archive/corner/part5/out/deep/er/b.wav", paths)

    def test_the_tool_does_not_read_itself_as_a_dependency(self):
        shutil_copy = self.root / "tools" / "remove_duplicate_media.py"
        shutil_copy.parent.mkdir(parents=True, exist_ok=True)
        shutil_copy.write_text(TOOL.read_text() + '\nEXAMPLE = "archive/corner/part5/out/deep/"\n')
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertIn("archive/corner/part5/out/deep/er/b.wav", paths)

    def test_the_newest_released_episode_is_protected(self):
        self.tree.put("archive/corner/part2/out/a_new.wav", A)
        self.tree.inventories(WAV_LIST + ["archive/corner/part2/out/a_new.wav"], MP4_LIST)
        _code, report, manifest = self.proposal()
        self.assertNotIn("archive/corner/part2/out/a_new.wav", {row["path"] for row in manifest["deletions"]})
        self.assertEqual(self.entries(report)["latest-episode"]["files"], 1)

    def test_files_directly_inside_an_episode_folder_are_protected(self):
        self.tree.put("archive/corner/part5/top.wav", A)
        self.tree.inventories(WAV_LIST + ["archive/corner/part5/top.wav"], MP4_LIST)
        report = self.dry()[1]
        self.assertEqual(report["protected_files"].get("episode-file"), 1)
        self.assertEqual(report["plan"]["deletions"], len(EXPECTED))

    def test_protect_globs_keep_matching_files(self):
        paths = {row["path"] for row in self.proposal("--protect", "archive/corner/part5/*")[2]["deletions"]}
        self.assertFalse({p for p in paths if p.startswith("archive/corner/part5/")})
        self.assertIn("archive/corner/part6/out/a_two.wav", paths)

    def test_protect_accepts_a_plain_folder(self):
        paths = {row["path"] for row in self.proposal("--protect", "archive/corner/part6/out")[2]["deletions"]}
        self.assertNotIn("archive/corner/part6/out/m.wav", paths)

    def test_the_lists_the_logs_and_git_are_never_candidates(self):
        self.tree.put("archive/moves/old.tsv", A)
        self.tree.inventories(WAV_LIST + ["archive/moves/old.tsv", "archive/corner/optional-delete-mp4.txt", "archive/.git/config"], MP4_LIST)
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertNotIn("archive/moves/old.tsv", paths)
        self.assertNotIn("archive/corner/optional-delete-mp4.txt", paths)

    def test_finished_films_and_production_files_are_never_candidates(self):
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertFalse({p for p in paths if p.startswith(("corner/", "tools/"))})

    def test_listed_symlinks_fifos_and_linked_folders_are_skipped(self):
        os.mkfifo(self.root / "archive/corner/part8/out/pipe.wav")
        os.symlink("../../part5/out", self.root / "archive/corner/part8/linked")
        self.tree.inventories(WAV_LIST + ["archive/corner/part8/out/pipe.wav", "archive/corner/part8/linked/a_one.wav"], MP4_LIST)
        skipped = self.dry()[1]["skipped"]
        self.assertEqual(skipped["not-regular"]["files"], 1)
        self.assertEqual(skipped["linked-path"]["files"], 1)
        self.assertEqual(skipped["symlink"]["files"], 1)

    def test_a_symlink_that_points_at_a_candidate_protects_it(self):
        os.symlink("../archive/corner/part5/out/a_one.wav", self.root / "corner/shortcut.wav")
        report, manifest = self.proposal()[1:]
        self.assertNotIn("archive/corner/part5/out/a_one.wav", {row["path"] for row in manifest["deletions"]})
        self.assertEqual(report["skipped"]["symlink-target"]["files"], 1)

    def test_a_symlink_that_points_at_a_folder_protects_what_is_inside(self):
        os.symlink("../archive/corner/part6/out", self.root / "corner/shortcut_dir")
        paths = {row["path"] for row in self.proposal()[2]["deletions"]}
        self.assertFalse({p for p in paths if p.startswith("archive/corner/part6/out/")})

    def test_a_file_a_program_has_open_is_skipped(self):
        if not os.path.isdir("/proc/self/fd"):
            self.skipTest("no /proc")
        target = self.root / "archive/corner/part5/out/a_one.wav"
        holder = subprocess.Popen([sys.executable, "-c", "import sys, time\nf = open(sys.argv[1], 'rb')\nprint('ready', flush=True)\ntime.sleep(60)", str(target)],
                                  stdout=subprocess.PIPE, text=True)
        self.addCleanup(holder.stdout.close)
        self.addCleanup(holder.wait)
        self.addCleanup(holder.kill)
        self.assertEqual(holder.stdout.readline().strip(), "ready")
        report, manifest = self.proposal()[1:]
        self.assertNotIn("archive/corner/part5/out/a_one.wav", {row["path"] for row in manifest["deletions"]})
        self.assertEqual(report["skipped"]["open-file"]["files"], 1)
        self.assertTrue(report["safety"]["open_files"]["available"])

    def test_a_symlink_to_a_protected_file_does_not_stop_it_being_the_survivor(self):
        os.symlink("../archive/corner/part9/historic/h.wav", self.root / "corner/h-link.wav")
        rows = {row["path"]: row for row in self.proposal()[2]["deletions"]}
        self.assertEqual(rows["archive/corner/part8/out/h_copy.wav"]["survivor"]["path"], "archive/corner/part9/historic/h.wav")

    def test_a_copy_in_a_scratch_part_of_the_archive_does_not_count(self):
        for scratch in ("experiments/study", "restore-leftovers/leftover"):
            self.tree.put(f"archive/corner/{scratch}/e.wav", blob(300))
        self.tree.put("archive/corner/part6/out/e_copy.wav", blob(300))
        self.tree.inventories(WAV_LIST + ["archive/corner/part6/out/e_copy.wav"], MP4_LIST)
        self.assertNotIn("archive/corner/part6/out/e_copy.wav", {row["path"] for row in self.proposal()[2]["deletions"]})

    def test_files_inside_git_folders_are_not_copies(self):
        self.tree.put("corner/library/.git/objects/zz.wav", blob(301))
        self.tree.put("archive/corner/part6/out/gitdup.wav", blob(301))
        self.tree.inventories(WAV_LIST + ["archive/corner/part6/out/gitdup.wav"], MP4_LIST)
        self.assertNotIn("archive/corner/part6/out/gitdup.wav", {row["path"] for row in self.proposal()[2]["deletions"]})

    def test_min_age_and_min_size_are_adjustable(self):
        report = self.dry("--min-age", "5")[1]
        self.assertNotIn("too-young", report["skipped"])
        report = self.dry("--min-size", "50")[1]
        self.assertNotIn("too-small", report["skipped"])


class ApplyTest(Base):
    def test_apply_needs_an_expected_plan_id(self):
        code, out, _err = run_main(self.root, "--apply", "--manifest", self.side / "m.manifest.json")
        self.assertEqual(code, 3)
        self.assertIn("needs --expect-plan-id", out)
        self.assertEqual(snapshot(self.root), self.before)

    def test_apply_refuses_a_plan_id_it_does_not_match(self):
        code, out, _err = run_main(self.root, "--apply", "--expect-plan-id", "0" * 16, "--manifest", self.side / "m.manifest.json")
        self.assertEqual(code, 3)
        self.assertIn("run a dry run again", out)
        self.assertEqual(snapshot(self.root), self.before)
        self.assertFalse((self.side / "m.manifest.json").exists())

    def test_apply_refuses_no_manifest(self):
        code, _out, _err = run_main(self.root, "--apply", "--expect-plan-id", "x", "--no-manifest")
        self.assertEqual(code, 3)

    def test_apply_deletes_exactly_the_plan(self):
        code, report, manifest = self.apply()
        self.assertEqual(code, 0)
        self.assertEqual(report["apply"]["deleted"], len(EXPECTED))
        self.assertEqual(self.deleted(), EXPECTED)
        self.assertEqual(report["apply"]["errors"], [])
        self.assertTrue(manifest.is_file())

    def test_every_distinct_file_keeps_a_copy(self):
        self.apply()
        self.assertEqual(set(regular_files(self.root).values()), set(self.before_files.values()))

    def test_only_listed_files_are_deleted_and_the_rest_is_untouched(self):
        self.apply()
        after = snapshot(self.root)
        for rel, record in self.before.items():
            if rel in EXPECTED:
                self.assertNotIn(rel, after)
            else:
                self.assertEqual(after.get(rel), record, rel)

    def test_no_folder_is_removed(self):
        self.apply()
        folders = {rel for rel, record in self.before.items() if record[0] == "dir"}
        self.assertTrue(folders <= {rel for rel, record in snapshot(self.root).items() if record[0] == "dir"})

    def test_finished_films_and_the_library_are_untouched(self):
        self.apply()
        for rel in self.before:
            if rel.startswith(("corner/", "tools/")):
                self.assertEqual(snapshot(self.root).get(rel), self.before[rel], rel)

    def test_the_manifest_exists_and_is_complete_before_the_first_deletion(self):
        seen = {}

        def at_first(item):
            if not seen:
                path = list(self.side.glob("run*.manifest.json"))
                seen["files"] = path
                seen["data"] = json.loads(path[0].read_text()) if path else None
                seen["journal"] = list(self.side.glob("run*.journal.jsonl"))[0].read_text()

        self.apply(hooks=Spy(before_unlink=at_first))
        self.assertEqual(len(seen["files"]), 1)
        self.assertEqual({row["path"] for row in seen["data"]["deletions"]}, EXPECTED)
        self.assertEqual(seen["data"]["kind"], "applied")
        self.assertIn('"event": "intent"', seen["journal"])

    def test_the_journal_records_each_deletion(self):
        _code, _report, manifest = self.apply()
        journal = [json.loads(line) for line in Path(rdm.journal_name(str(manifest))).read_text().splitlines()]
        self.assertEqual(journal[0]["event"], "start")
        self.assertEqual(journal[-1]["event"], "finish")
        self.assertEqual({e["path"] for e in journal if e["event"] == "deleted"}, EXPECTED)
        self.assertEqual({e["path"] for e in journal if e["event"] == "intent"}, EXPECTED)

    def test_a_second_apply_finds_nothing_to_do(self):
        self.apply()
        code, report, _manifest = self.apply()
        self.assertEqual(code, 0)
        self.assertEqual(report["plan"]["deletions"], 0)
        self.assertEqual(report["apply"]["deleted"], 0)

    def test_limit_applies_only_the_smallest_files_first(self):
        sizes = {rel: len(self.before_files and (self.root / rel).read_bytes()) for rel in EXPECTED}
        code, report, manifest = self.apply("--limit", "3")
        self.assertEqual(code, 0)
        self.assertEqual(report["apply"]["deleted"], 3)
        gone = self.deleted()
        self.assertEqual(gone, set(sorted(EXPECTED, key=lambda rel: (sizes[rel], rel))[:3]))
        data = json.loads(manifest.read_text())
        self.assertEqual({row["path"] for row in data["deletions"]}, gone)

    def test_finishing_a_limited_run_later_completes_the_job(self):
        self.apply("--limit", "4")
        code, report, _manifest = self.apply()
        self.assertEqual(code, 0)
        self.assertEqual(self.deleted(), EXPECTED)
        self.assertEqual(report["apply"]["deleted"], len(EXPECTED) - 4)

    def test_a_film_that_does_not_match_its_card_blocks_everything(self):
        film = self.root / "corner/films/part1.mp4"
        data = film.read_bytes()
        film.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
        report = self.dry()[1]
        self.assertFalse(report["films"]["ok"])
        code, out, _err = run_main(self.root, "--apply", "--expect-plan-id", report["plan"]["id"], "--manifest", self.side / "m.manifest.json")
        self.assertEqual(code, 3)
        self.assertIn("finished films", out)
        self.assertEqual(self.deleted(), set())
        self.assertFalse((self.side / "m.manifest.json").exists())

    def test_a_missing_card_blocks_everything(self):
        (self.root / "corner/films/part2.md").unlink()
        report = self.dry()[1]
        self.assertFalse(report["films"]["ok"])
        self.assertIn("card", " ".join(report["films"]["problems"]))

    def test_no_films_at_all_blocks_everything(self):
        for path in (self.root / "corner/films").iterdir():
            path.unlink()
        report = self.dry()[1]
        self.assertFalse(report["films"]["ok"])
        code, _out, _err = run_main(self.root, "--apply", "--expect-plan-id", report["plan"]["id"], "--manifest", self.side / "m.manifest.json")
        self.assertEqual(code, 3)

    def test_a_film_changed_after_the_scan_stops_the_run(self):
        def spoil(_remover):
            film = self.root / "corner/films/part2.mp4"
            data = film.read_bytes()
            film.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))

        plan = self.dry()[1]["plan"]["id"]
        code, out, _err = run_main(self.root, "--apply", "--expect-plan-id", plan, "--manifest", self.side / "m.manifest.json", "--json",
                                   hooks=Spy(after_plan=spoil))
        self.assertEqual(code, 3)
        self.assertEqual(self.deleted(), set())

    def test_the_films_are_verified_again_afterwards(self):
        _code, report, _manifest = self.apply()
        self.assertTrue(report["apply"]["films_after"]["ok"])

    def test_a_film_damaged_during_the_run_is_reported_as_a_failure(self):
        def spoil(_item):
            film = self.root / "corner/films/part2.mp4"
            data = film.read_bytes()
            film.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))

        code, report, _manifest = self.apply(hooks=Spy(before_unlink=spoil))
        self.assertEqual(code, 1)
        self.assertFalse(report["apply"]["films_after"]["ok"])

    def test_the_result_line_reports_counts(self):
        plan = self.dry()[1]["plan"]["id"]
        code, out, _err = run_main(self.root, "--apply", "--expect-plan-id", plan, "--manifest", self.side / "m.manifest.json")
        self.assertEqual(code, 0)
        self.assertRegex(out.strip().splitlines()[-1], r"^RESULT ok cmd=remove_duplicate_media mode=apply plan=[0-9a-f]{16} deletions=9 bytes=\d+ deleted=9 skipped=0 errors=0$")

    def test_apply_never_overwrites_its_records(self):
        plan = self.dry()[1]["plan"]["id"]
        target = self.side / "m.manifest.json"
        Path(rdm.journal_name(str(target))).write_text("old")
        code, _out, _err = run_main(self.root, "--apply", "--expect-plan-id", plan, "--manifest", target)
        self.assertEqual(code, 4)
        self.assertEqual(self.deleted(), set())

    def test_written_records_are_readable_by_everyone(self):
        _code, _report, manifest = self.apply()
        for path in (manifest, Path(rdm.journal_name(str(manifest)))):
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o644)


class RaceTest(Base):
    def target(self, remover, rel):
        return next(item for item in remover.deletions if item.entry.rel == rel)

    def run_race(self, **handlers):
        code, report, manifest = self.apply(hooks=Spy(**handlers))
        return code, report["apply"], manifest

    def only_skipped(self, apply, rel, reason=None):
        self.assertTrue((self.root / rel).exists(), f"{rel} must not be deleted")
        self.assertEqual(self.deleted(), EXPECTED - {rel})
        if reason:
            self.assertEqual(apply["skipped"], {reason: 1})
        return apply

    def test_a_candidate_changed_after_the_plan_is_skipped(self):
        rel = "archive/corner/part5/out/a_one.wav"
        code, apply, _m = self.run_race(after_plan=lambda r: self.flip(rel))
        self.assertEqual(code, 0)
        self.only_skipped(apply, rel, "changed")

    def test_a_candidate_with_a_new_modification_time_is_skipped(self):
        rel = "archive/corner/part5/out/a_one.wav"
        code, apply, _m = self.run_race(after_plan=lambda r: os.utime(self.root / rel, ns=(1, 1)))
        self.only_skipped(apply, rel, "changed")

    def test_a_candidate_swapped_for_a_symlink_is_skipped(self):
        rel = "archive/corner/part5/out/a_one.wav"

        def swap(_remover):
            (self.root / rel).unlink()
            os.symlink("../../../../corner/library/vo/cache/take-a.wav", self.root / rel)

        _code, apply, _m = self.run_race(after_plan=swap)
        self.assertTrue(os.path.islink(self.root / rel))
        self.assertEqual(apply["deleted"], len(EXPECTED) - 1)
        self.assertEqual(apply["skipped"], {"not-verified": 1})

    def test_a_candidate_that_gains_a_second_name_is_skipped(self):
        rel = "archive/corner/part5/out/a_one.wav"
        _code, apply, _m = self.run_race(after_plan=lambda r: os.link(self.root / rel, self.root / "elsewhere/new-name.wav"))
        self.only_skipped(apply, rel)

    def test_a_survivor_that_changes_is_never_trusted(self):
        survivor = "corner/library/vo/cache/take-a.wav"
        _code, apply, _m = self.run_race(after_plan=lambda r: self.flip(survivor))
        self.assertEqual(self.deleted() & {"archive/corner/part5/out/a_one.wav", "archive/corner/part6/out/a_two.wav"}, set())
        self.assertGreaterEqual(apply["skipped"]["changed"], 2)

    def test_a_survivor_that_disappears_is_never_trusted(self):
        _code, apply, _m = self.run_race(after_plan=lambda r: (self.root / "corner/library/vo/cache/take-a.wav").unlink())
        self.assertEqual(self.deleted() & {"archive/corner/part5/out/a_one.wav", "archive/corner/part6/out/a_two.wav"}, set())
        self.assertTrue((self.root / "archive/corner/part5/out/a_one.wav").exists())
        self.assertEqual(apply["skipped"]["gone"], 2)

    def test_a_survivor_swapped_for_a_symlink_is_never_trusted(self):
        def swap(_remover):
            (self.root / "archive/corner/part5/delivery/master.wav").unlink()
            os.symlink("../../part6/out/m.wav", self.root / "archive/corner/part5/delivery/master.wav")

        _code, apply, _m = self.run_race(after_plan=swap)
        self.assertTrue((self.root / "archive/corner/part6/out/m.wav").exists())
        self.assertEqual(apply["deleted"], len(EXPECTED) - 1)

    def test_a_parent_folder_swapped_for_a_symlink_is_not_followed(self):
        def swap(_remover):
            (self.root / "archive/corner/part5/out").rename(self.root / "archive/corner/part5/out-moved")
            os.symlink("out-moved", self.root / "archive/corner/part5/out")

        _code, apply, _m = self.run_race(after_plan=swap)
        moved = {p for p in self.before_files if p.startswith("archive/corner/part5/out/")}
        for rel in moved:
            self.assertTrue((self.root / "archive/corner/part5/out-moved" / rel.split("/out/", 1)[1]).exists())
        self.assertTrue(apply["skipped"])

    def test_a_file_that_changes_while_it_is_compared_is_skipped(self):
        rel = "archive/corner/part5/out/a_one.wav"
        seen = []

        def change(item):
            if item.entry.rel == rel and not seen:
                seen.append(1)
                self.flip(rel)

        _code, apply, _m = self.run_race(after_compare=change)
        self.only_skipped(apply, rel)

    def test_a_survivor_that_changes_while_it_is_compared_is_skipped(self):
        seen = []

        def change(item):
            if item.entry.rel == "archive/corner/part9/out/candidate.mp4" and not seen:
                seen.append(1)
                self.flip("corner/films/part1.mp4")

        code, apply, _m = self.run_race(after_compare=change)
        self.assertTrue((self.root / "archive/corner/part9/out/candidate.mp4").exists())
        self.assertEqual(code, 1)

    def test_bytes_that_differ_from_the_survivor_are_never_deleted(self):
        rel = "archive/corner/part5/out/a_one.wav"
        original = self.root / rel

        def lie(remover):
            item = self.target(remover, rel)
            item.entry.sha256 = item.survivor.sha256
            data = original.read_bytes()
            stamp = original.stat().st_mtime_ns
            original.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
            os.utime(original, ns=(stamp, stamp))
            item.entry.ctime_ns = original.stat().st_ctime_ns

        _code, apply, _m = self.run_race(after_plan=lie)
        self.assertTrue(original.exists())
        self.assertEqual(apply["skipped"], {"not-verified": 1})

    def test_losing_the_survivor_right_after_a_deletion_recreates_the_file(self):
        survivor = self.root / "archive/corner/part5/delivery/master.wav"
        target = "archive/corner/part6/out/m.wav"
        original = (self.root / target).read_bytes()
        mode = (self.root / target).stat().st_mode
        stamp = (self.root / target).stat().st_mtime_ns

        def vanish(item):
            if item.entry.rel == target:
                survivor.unlink()

        code, apply, _m = self.run_race(after_unlink=vanish)
        self.assertEqual(code, 1)
        self.assertTrue(any("recreated" in text for text in apply["errors"]))
        restored = self.root / target
        self.assertEqual(restored.read_bytes(), original)
        self.assertEqual((restored.stat().st_mode, restored.stat().st_mtime_ns), (mode, stamp))

    def test_an_alarm_stops_the_run(self):
        survivor = self.root / "archive/corner/part5/delivery/master.wav"
        order = sorted(EXPECTED, key=lambda rel: (len((self.root / rel).read_bytes()), rel))

        def vanish(item):
            if item.entry.rel == "archive/corner/part6/out/m.wav":
                survivor.unlink()

        _code, apply, _m = self.run_race(after_unlink=vanish)
        self.assertEqual(apply["deleted"], order.index("archive/corner/part6/out/m.wav"))
        self.assertEqual(len(apply["errors"]), 1)

    def test_a_recorded_checksum_that_no_longer_matches_is_never_trusted(self):
        rel = "archive/corner/part5/out/a_one.wav"

        def corrupt(item):
            if item.entry.rel == rel:
                item.entry.sha256 = "0" * 64

        _code, apply, _m = self.run_race(before_compare=corrupt)
        self.only_skipped(apply, rel, "changed")

    def test_a_name_swapped_after_verification_is_never_deleted(self):
        rel = "archive/corner/part5/out/a_one.wav"

        def swap(item):
            if item.entry.rel == rel:
                other = self.root / (rel + ".new")
                other.write_bytes(blob(77))
                os.replace(other, self.root / rel)

        _code, apply, _m = self.run_race(after_verify=swap)
        self.assertEqual((self.root / rel).read_bytes(), blob(77))
        self.assertEqual(apply["skipped"], {"changed": 1})

    def test_a_survivor_lost_after_verification_skips_instead_of_deleting(self):
        def lose(item):
            if item.entry.rel == "archive/corner/part6/out/m.wav":
                (self.root / "archive/corner/part5/delivery/master.wav").unlink()

        code, apply, _m = self.run_race(after_verify=lose)
        self.assertEqual(code, 0)
        self.assertEqual(apply["errors"], [])
        self.assertEqual(apply["skipped"], {"gone": 1})
        self.assertTrue((self.root / "archive/corner/part6/out/m.wav").exists())

    def test_a_survivor_changed_after_verification_skips_instead_of_deleting(self):
        def change(item):
            if item.entry.rel == "archive/corner/part6/out/m.wav":
                self.flip("archive/corner/part5/delivery/master.wav")

        code, apply, _m = self.run_race(after_verify=change)
        self.assertEqual(code, 0)
        self.assertEqual(apply["errors"], [])
        self.assertEqual(apply["skipped"], {"changed": 1})
        self.assertTrue((self.root / "archive/corner/part6/out/m.wav").exists())

    def test_a_second_name_is_caught_even_when_the_change_time_matches(self):
        rel = "archive/corner/part5/out/a_one.wav"

        def link(remover):
            os.link(self.root / rel, self.root / "elsewhere/second-name.wav")
            self.target(remover, rel).entry.ctime_ns = os.stat(self.root / rel).st_ctime_ns

        _code, apply, _m = self.run_race(after_plan=link)
        self.only_skipped(apply, rel, "changed")

    def test_the_dry_run_drops_a_file_that_fails_its_byte_check(self):
        rel = "archive/corner/part5/out/a_one.wav"
        _code, report = self.dry(hooks=Spy(after_scan=lambda remover: self.flip(rel)))
        self.assertEqual(report["skipped"]["not-verified"]["files"], 1)
        self.assertEqual(report["plan"]["deletions"], len(EXPECTED) - 1)
        self.assertEqual(report["accounting"]["not_verified"], len(A))

    def test_an_unreadable_file_is_kept_and_reported(self):
        real = rdm.compare_and_hash
        calls = []

        def broken(a, b, size):
            calls.append(1)
            if len(calls) == 2:
                raise OSError(5, "Input/output error")
            return real(a, b, size)

        def arm(_remover):
            rdm.compare_and_hash = broken

        self.addCleanup(setattr, rdm, "compare_and_hash", real)
        code, apply, _m = self.run_race(after_plan=arm)
        self.assertEqual(code, 1)
        self.assertEqual(len(apply["errors"]), 1)
        self.assertEqual(apply["deleted"], len(EXPECTED) - 1)
        self.assertEqual(len(self.deleted()), len(EXPECTED) - 1)

    def test_nothing_unplanned_is_ever_deleted_during_a_race(self):
        _code, _apply, _m = self.run_race(after_plan=lambda r: self.flip("archive/corner/part6/out/m.wav"))
        self.assertLessEqual(self.deleted(), EXPECTED)


class InterruptTest(Base):
    def drive(self, plan, manifest, kill_after):
        return subprocess.run([sys.executable, "-B", str(HERE), "--drive", str(self.root), plan, str(manifest), str(kill_after)],
                              capture_output=True, text=True, timeout=120)

    def test_a_killed_run_leaves_every_file_complete_and_recoverable(self):
        plan = self.dry()[1]["plan"]["id"]
        manifest = self.side / "killed.manifest.json"
        run = self.drive(plan, manifest, 3)
        self.assertEqual(run.returncode, -signal.SIGKILL)
        gone = self.deleted()
        self.assertEqual(len(gone), 3)
        self.assertEqual(set(regular_files(self.root).values()), set(self.before_files.values()))
        journal = [json.loads(line) for line in Path(rdm.journal_name(str(manifest))).read_text().splitlines()]
        intents = [e["path"] for e in journal if e["event"] == "intent"]
        done = [e["path"] for e in journal if e["event"] == "deleted"]
        self.assertEqual(len(intents), 3)
        self.assertEqual(len(done), 2)
        self.assertEqual(gone, set(intents))
        data = json.loads(manifest.read_text())
        self.assertEqual({row["path"] for row in data["deletions"]}, EXPECTED)

    def test_a_killed_run_can_be_finished_by_a_new_one(self):
        plan = self.dry()[1]["plan"]["id"]
        self.drive(plan, self.side / "killed.manifest.json", 4)
        code, report, _manifest = self.apply()
        self.assertEqual(code, 0)
        self.assertEqual(self.deleted(), EXPECTED)
        self.assertEqual(report["apply"]["deleted"], len(EXPECTED) - 4)
        self.assertEqual(set(regular_files(self.root).values()), set(self.before_files.values()))

    def test_a_killed_run_can_be_undone_from_its_manifest(self):
        plan = self.dry()[1]["plan"]["id"]
        manifest = self.side / "killed.manifest.json"
        self.drive(plan, manifest, 5)
        code, _out, _err = run_main(self.root, "--restore", manifest, "--apply")
        self.assertEqual(code, 0)
        self.assertEqual(regular_files(self.root), self.before_files)

    def test_an_interrupt_stops_after_the_file_in_progress(self):
        fired = []

        def interrupt(_item):
            if not fired:
                fired.append(1)
                os.kill(os.getpid(), signal.SIGINT)

        code, report, manifest = self.apply(hooks=Spy(after_unlink=interrupt))
        self.assertEqual(code, 130)
        self.assertTrue(report["apply"]["interrupted"])
        self.assertEqual(report["apply"]["deleted"], 1)
        journal = [json.loads(line) for line in Path(rdm.journal_name(str(manifest))).read_text().splitlines()]
        self.assertTrue(journal[-1]["interrupted"])
        self.assertEqual(len(self.deleted()), 1)

    def test_an_interrupted_run_can_be_resumed(self):
        fired = []

        def interrupt(_item):
            if not fired:
                fired.append(1)
                os.kill(os.getpid(), signal.SIGINT)

        self.apply(hooks=Spy(after_unlink=interrupt))
        code, _report, _manifest = self.apply()
        self.assertEqual(code, 0)
        self.assertEqual(self.deleted(), EXPECTED)

    def test_signal_handlers_are_restored(self):
        before = signal.getsignal(signal.SIGINT)
        self.apply()
        self.assertEqual(signal.getsignal(signal.SIGINT), before)


class RestoreTest(Base):
    def applied(self, *args):
        code, report, manifest = self.apply(*args)
        self.assertEqual(code, 0)
        return manifest

    def test_a_restore_dry_run_lists_without_writing(self):
        manifest = self.applied()
        after = snapshot(self.root)
        code, out, _err = run_main(self.root, "--restore", manifest, "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["counts"], {"restorable": len(EXPECTED)})
        self.assertEqual(snapshot(self.root), after)

    def test_a_restore_recreates_identical_files(self):
        manifest = self.applied()
        code, out, _err = run_main(self.root, "--restore", manifest, "--apply", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["counts"], {"restored": len(EXPECTED)})
        after = snapshot(self.root)
        for rel in EXPECTED:
            self.assertEqual(after[rel], self.before[rel], rel)
        self.assertEqual(regular_files(self.root), self.before_files)

    def test_a_restore_never_overwrites(self):
        manifest = self.applied()
        rel = "archive/corner/part6/out/m.wav"
        (self.root / rel).write_bytes(b"something else entirely")
        code, out, _err = run_main(self.root, "--restore", manifest, "--apply", "--json")
        self.assertEqual(code, 1)
        self.assertEqual((self.root / rel).read_bytes(), b"something else entirely")
        self.assertEqual(json.loads(out)["counts"]["conflict"], 1)

    def test_running_a_restore_twice_changes_nothing_the_second_time(self):
        manifest = self.applied()
        run_main(self.root, "--restore", manifest, "--apply")
        again = snapshot(self.root)
        code, out, _err = run_main(self.root, "--restore", manifest, "--apply", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["counts"], {"already present": len(EXPECTED)})
        self.assertEqual(snapshot(self.root), again)

    def test_a_restore_falls_back_to_another_verified_copy(self):
        manifest = self.applied()
        (self.root / "archive/corner/part8/out/t2a.wav").unlink()
        code, out, _err = run_main(self.root, "--restore", manifest, "--apply", "--json")
        self.assertEqual(code, 0)
        self.assertEqual((self.root / "archive/corner/part9/out/t2b.wav").read_bytes(), T2)

    def test_a_restore_refuses_a_damaged_survivor(self):
        manifest = self.applied()
        survivor = self.root / "corner/library/vo/cache/take-a.wav"
        data = survivor.read_bytes()
        survivor.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
        code, out, _err = run_main(self.root, "--restore", manifest, "--apply", "--json")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["counts"]["no source"], 2)
        self.assertFalse((self.root / "archive/corner/part5/out/a_one.wav").exists())

    def test_a_restore_reports_when_no_copy_is_left(self):
        manifest = self.applied()
        (self.root / "archive/corner/part8/out/t2a.wav").unlink()
        (self.root / "test/exp/t2.wav").unlink()
        code, out, _err = run_main(self.root, "--restore", manifest, "--json")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["counts"]["no source"], 1)

    def test_a_proposal_cannot_be_restored(self):
        manifest = self.side / "proposal.manifest.json"
        self.dry(manifest=manifest)
        code, out, _err = run_main(self.root, "--restore", manifest)
        self.assertEqual(code, 3)
        self.assertIn("only a proposal", out)

    def test_a_restore_leaves_alone_a_file_the_run_skipped(self):
        rel = "archive/corner/part5/out/a_one.wav"
        code, report, manifest = self.apply(hooks=Spy(after_plan=lambda remover: self.flip(rel)))
        self.assertEqual(report["apply"]["skipped"], {"changed": 1})
        changed = (self.root / rel).read_bytes()
        code, out, _err = run_main(self.root, "--restore", manifest, "--apply", "--json")
        self.assertEqual(code, 0)
        counts = json.loads(out)["counts"]
        self.assertEqual(counts["never deleted"], 1)
        self.assertEqual(counts["restored"], len(EXPECTED) - 1)
        self.assertEqual((self.root / rel).read_bytes(), changed)

    def test_a_restore_after_a_limited_run_only_restores_what_was_deleted(self):
        manifest = self.applied("--limit", "2")
        gone = self.deleted()
        code, out, _err = run_main(self.root, "--restore", manifest, "--apply", "--json")
        self.assertEqual(code, 0)
        counts = json.loads(out)["counts"]
        self.assertEqual(counts["restored"], 2)
        self.assertEqual(len(gone), 2)
        self.assertEqual(regular_files(self.root), self.before_files)

    def test_restored_files_get_the_recorded_owner_and_mode(self):
        manifest = self.applied()
        run_main(self.root, "--restore", manifest, "--apply")
        for rel in EXPECTED:
            info = os.stat(self.root / rel)
            mode, _size, mtime, uid, gid = self.before[rel][:5]
            self.assertEqual((info.st_mode, info.st_mtime_ns, info.st_uid, info.st_gid), (mode, mtime, uid, gid))
            self.assertEqual(info.st_nlink, 1)

    def test_a_restored_file_is_independent_of_its_survivor(self):
        manifest = self.applied()
        run_main(self.root, "--restore", manifest, "--apply")
        one = os.stat(self.root / "archive/corner/part5/out/a_one.wav")
        lib = os.stat(self.root / "corner/library/vo/cache/take-a.wav")
        self.assertNotEqual(one.st_ino, lib.st_ino)

    def test_verify_passes_after_a_run(self):
        manifest = self.applied()
        code, out, _err = run_main(self.root, "--verify", manifest, "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["counts"]["survivors_ok"], len(EXPECTED))
        self.assertEqual(data["counts"]["gone"], len(EXPECTED))

    def test_verify_finds_a_damaged_survivor(self):
        manifest = self.applied()
        survivor = self.root / "archive/corner/part5/delivery/master.wav"
        survivor.write_bytes(survivor.read_bytes()[:-1] + b"x")
        code, out, _err = run_main(self.root, "--verify", manifest)
        self.assertEqual(code, 1)
        self.assertIn("damaged or missing 1", out)

    def test_verify_finds_a_changed_film(self):
        manifest = self.applied()
        film = self.root / "corner/films/part2.mp4"
        film.write_bytes(film.read_bytes()[:-1] + b"x")
        code, _out, _err = run_main(self.root, "--verify", manifest)
        self.assertEqual(code, 1)


class HelperTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="remove-dups-helper-")
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)

    def fds(self, *contents):
        paths = []
        for index, data in enumerate(contents):
            path = self.dir / f"f{index}"
            path.write_bytes(data)
            paths.append(path)
        handles = [os.open(p, os.O_RDONLY) for p in paths]
        for fd in handles:
            self.addCleanup(os.close, fd)
        return handles

    def test_compare_and_hash_accepts_identical_bytes(self):
        data = blob(1, 3 * (1 << 20) + 17)
        a, b = self.fds(data, data)
        self.assertEqual(rdm.compare_and_hash(a, b, len(data)), sha(data))

    def test_compare_and_hash_rejects_any_difference(self):
        data = blob(2, (1 << 20) + 5)
        other = data[:-1] + bytes([data[-1] ^ 1])
        a, b = self.fds(data, other)
        self.assertIsNone(rdm.compare_and_hash(a, b, len(data)))
        early = bytes([data[0] ^ 1]) + data[1:]
        a, b = self.fds(data, early)
        self.assertIsNone(rdm.compare_and_hash(a, b, len(data)))

    def test_compare_and_hash_rejects_a_file_that_is_longer_or_shorter(self):
        data = blob(3, 5000)
        a, b = self.fds(data, data + b"x")
        self.assertIsNone(rdm.compare_and_hash(a, b, len(data)))
        self.assertIsNone(rdm.compare_and_hash(b, a, len(data)))
        a, b = self.fds(data, data[:-1])
        self.assertIsNone(rdm.compare_and_hash(a, b, len(data)))

    def test_records_are_created_exclusively(self):
        target = self.dir / "r.json"
        rdm.write_new_file(str(target), "one")
        with self.assertRaises(FileExistsError):
            rdm.write_new_file(str(target), "two")
        self.assertEqual(target.read_text(), "one")
        journal = self.dir / "j.jsonl"
        rdm.Journal(str(journal)).close()
        with self.assertRaises(FileExistsError):
            rdm.Journal(str(journal))

    def meta(self, data, **extra):
        return dict({"size": len(data), "sha256": sha(data), "mode": 0o640, "uid": os.getuid(), "gid": os.getgid(), "mtime_ns": 1_700_000_000_000_000_000}, **extra)

    def test_a_recreated_file_is_checked_against_the_recorded_checksum(self):
        data = blob(4, 5000)
        (source,) = self.fds(data[:-1] + b"x")
        folder = os.open(self.dir, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, folder)
        with self.assertRaises(rdm.Changed):
            rdm.create_copy(source, folder, "new.wav", self.meta(data))
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["f0"])

    def test_a_recreated_file_keeps_its_mode_and_time_and_never_overwrites(self):
        data = blob(5, 5000)
        (source,) = self.fds(data)
        folder = os.open(self.dir, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, folder)
        rdm.create_copy(source, folder, "new.wav", self.meta(data))
        info = os.stat(self.dir / "new.wav")
        self.assertEqual((stat.S_IMODE(info.st_mode), info.st_mtime_ns, info.st_nlink), (0o640, 1_700_000_000_000_000_000, 1))
        with self.assertRaises(FileExistsError):
            rdm.create_copy(source, folder, "new.wav", self.meta(data))
        self.assertEqual((self.dir / "new.wav").read_bytes(), data)
        self.assertEqual(sorted(p.name for p in self.dir.iterdir()), ["f0", "new.wav"])

    def test_the_internal_safety_check_rejects_an_unsafe_plan(self):
        tree = Tree()
        self.addCleanup(tree.close)
        build_standard(tree)
        args = rdm.parser().parse_args(["--root", str(tree.root)])
        remover = rdm.Remover(args)
        remover.load()

        def entry(rel, sha256="a" * 64, size=1):
            return rdm.Entry(rel, size, 1, 1, 1, 1, 1, 0o644, 0, 0, 1, sha256)

        one, two = entry("archive/corner/part5/out/one.wav"), entry("archive/corner/part5/out/two.wav")
        remover.deletions = [rdm.Deletion(one, two, "kept", []), rdm.Deletion(two, one, "kept", [])]
        with self.assertRaises(rdm.Refusal):
            remover.assert_safe()
        remover.deletions = [rdm.Deletion(one, entry("archive/corner/part6/out/x.wav", sha256="b" * 64), "kept", [])]
        with self.assertRaises(rdm.Refusal):
            remover.assert_safe()


class PropertyTest(unittest.TestCase):
    PLACES = ("listed", "listed", "listed", "listed", "listed", "library", "archive", "loose", "protected", "young")

    def build(self, tree, seed):
        rng = random.Random(seed)
        contents = [blob(seed * 100 + i, rng.choice([5000, 5001, 6000])) for i in range(rng.randint(3, 8))]
        tree.films({1: blob(seed * 100 + 90, 6000), 2: blob(seed * 100 + 91, 6100)})
        tree.put("corner/FILMMAKING.md", b"keep ../archive/corner/part9/historic/ here\n")
        wav, protected = [], set()
        for index in range(rng.randint(25, 60)):
            data = rng.choice(contents)
            place = rng.choice(self.PLACES)
            episode = rng.randint(3, 9)
            sub = "/".join(rng.choice("abc") for _ in range(rng.randint(0, 2)))
            name = f"f{index}.wav"
            if place in ("listed", "young"):
                rel = f"archive/corner/part{episode}/out/{sub + '/' if sub else ''}{name}"
                tree.put(rel, data, age=10 if place == "young" else 7200)
                wav.append(rel)
            elif place == "protected":
                rel = f"archive/corner/part9/historic/{name}"
                tree.put(rel, data)
                wav.append(rel)
                protected.add(rel)
            elif place == "library":
                tree.put(f"corner/library/vo/cache/{name}", data)
            elif place == "archive":
                tree.put(f"archive/corner/part{episode}/delivery/{name}", data)
            else:
                tree.put(f"test/exp/{name}", data)
        if rng.random() < 0.5:
            wav.append(wav[0])
        tree.inventories(wav, [])
        return set(wav), protected

    def test_random_trees_never_lose_a_distinct_file(self):
        for seed in range(40):
            with self.subTest(seed=seed):
                tree = Tree()
                self.addCleanup(tree.close)
                listed, protected = self.build(tree, seed)
                before = snapshot(tree.root)
                before_files = regular_files(tree.root)
                code, out, _err = run_main(tree.root, "--json", "--no-manifest")
                self.assertEqual(code, 0)
                report = json.loads(out)
                self.assertEqual(report["accounting"].get("unexplained", 0), 0)
                manifest = tree.side / "m.manifest.json"
                code, out, _err = run_main(tree.root, "--apply", "--expect-plan-id", report["plan"]["id"], "--manifest", manifest, "--json")
                self.assertEqual(code, 0, out)
                after_files = regular_files(tree.root)
                deleted = set(before_files) - set(after_files)
                self.assertEqual(set(before_files.values()), set(after_files.values()))
                self.assertLessEqual(deleted, listed)
                self.assertFalse(deleted & protected)
                self.assertFalse({p for p in deleted if p.startswith(("corner/", "tools/", "test/"))})
                after = snapshot(tree.root)
                for rel, record in before.items():
                    if rel not in deleted:
                        self.assertEqual(after.get(rel), record, rel)
                if report["plan"]["deletions"]:
                    data = json.loads(manifest.read_text())
                    self.assertEqual({row["path"] for row in data["deletions"]}, deleted)
                    for row in data["deletions"]:
                        self.assertEqual(after_files[row["survivor"]["path"]], row["sha256"])
                        self.assertEqual(before_files[row["path"]], row["sha256"])
                code, out, _err = run_main(tree.root, "--json", "--no-manifest")
                self.assertEqual(json.loads(out)["plan"]["deletions"], 0)


class SourceTest(unittest.TestCase):
    def test_it_is_independent_of_the_block_sharing_tool(self):
        source = TOOL.read_text()
        self.assertIsNone(re.search(r"^\s*(import|from)\s+dedupe_media", source, re.MULTILINE))
        run = subprocess.run([sys.executable, "-B", "-c",
                              "import importlib.util, sys\n"
                              f"spec = importlib.util.spec_from_file_location('r', {str(TOOL)!r})\n"
                              "m = importlib.util.module_from_spec(spec); sys.modules['r'] = m; spec.loader.exec_module(m)\n"
                              "assert 'dedupe_media' not in sys.modules\n"],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_the_source_has_no_comments(self):
        with open(TOOL, "rb") as handle:
            tokens = list(tokenize.tokenize(handle.readline))
        comments = [(t.start[0], t.string) for t in tokens if t.type == tokenize.COMMENT and not t.string.startswith("#!")]
        self.assertEqual(comments, [])

    def test_unknown_options_are_a_usage_error(self):
        with self.assertRaises(SystemExit) as caught, contextlib.redirect_stderr(io.StringIO()):
            rdm.main(["--no-such-flag"])
        self.assertEqual(caught.exception.code, 2)

    def test_bad_numbers_are_an_environment_error(self):
        tree = Tree()
        self.addCleanup(tree.close)
        build_standard(tree)
        code, _out, _err = run_main(tree.root, "--min-size", "0")
        self.assertEqual(code, 4)
        code, _out, _err = run_main(tree.root, "--limit", "-1")
        self.assertEqual(code, 4)

    def test_verify_and_restore_cannot_be_combined(self):
        tree = Tree()
        self.addCleanup(tree.close)
        code, _out, _err = run_main(tree.root, "--verify", "a", "--restore", "b")
        self.assertEqual(code, 4)

    def test_a_missing_inventory_is_an_environment_error(self):
        tree = Tree()
        self.addCleanup(tree.close)
        build_standard(tree)
        code, out, _err = run_main(tree.root, "--inventory", "archive/corner/none.txt", "--no-manifest")
        self.assertEqual(code, 4)
        self.assertIn("cannot read the inventory", out)


class KillAfter(rdm.Hooks):
    def __init__(self, count):
        self.count = count
        self.seen = 0

    def after_unlink(self, item):
        self.seen += 1
        if self.seen >= self.count:
            os.kill(os.getpid(), signal.SIGKILL)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--drive":
    _root, _plan, _manifest, _after = sys.argv[2:6]
    sys.exit(rdm.main(["--root", _root, "--apply", "--expect-plan-id", _plan, "--manifest", _manifest, "--json"], hooks=KillAfter(int(_after))))

if __name__ == "__main__":
    unittest.main()
