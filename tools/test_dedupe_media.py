import contextlib
import errno
import fcntl
import hashlib
import importlib.util
import io
import json
import os
import random
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve()
TOOL = HERE.with_name("dedupe_media.py")

spec = importlib.util.spec_from_file_location("dedupe_media", TOOL)
dm = importlib.util.module_from_spec(spec)
sys.modules["dedupe_media"] = dm
spec.loader.exec_module(dm)

REAL = {}


def setUpModule():
    with tempfile.TemporaryDirectory(prefix="dedupe-probe-") as folder:
        REAL["probe"] = dm.KernelBackend().probe(folder)


def blob(seed, size):
    return random.Random(seed).randbytes(size)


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
            record = [info.st_mode, info.st_size, info.st_mtime_ns, info.st_uid, info.st_gid, info.st_nlink, info.st_ino]
            if stat.S_ISREG(info.st_mode):
                record.append(digest(full))
            elif stat.S_ISLNK(info.st_mode):
                record.append(os.readlink(full))
            state[os.path.relpath(full, root)] = tuple(record)
    return state


def run_main(root, *args, backend=None):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = dm.main(["--root", str(root), *map(str, args)], backend=backend)
    return code, out.getvalue(), err.getvalue()


def journal_of(manifest):
    with open(str(manifest) + ".log.jsonl", encoding="ascii") as handle:
        return [json.loads(line) for line in handle]


class FakeBackend:
    """A stand-in kernel. Files keep their real bytes. Only the map of which
    blocks each file points at is simulated, so sharing can be observed."""

    name = "fake FIDEDUPERANGE"
    BLOCK = 4096

    def __init__(self, state="supported", detail="the fake kernel shares blocks", store=None,
                 crash_after=None, interrupt_after=None, raise_on=None, touch_target=False, short=None):
        self.state = state
        self.detail = detail
        self.store = store
        self.crash_after = crash_after
        self.interrupt_after = interrupt_after
        self.raise_on = raise_on or {}
        self.touch_target = touch_target
        self.short = short
        self.blocks = {}
        self.counter = 1000
        self.calls = []
        self.count = 0
        if store and os.path.exists(store):
            with open(store, encoding="ascii") as handle:
                saved = json.load(handle)
            self.blocks, self.counter = saved["blocks"], saved["counter"]

    def save(self):
        if self.store:
            with open(self.store, "w", encoding="ascii") as handle:
                json.dump({"blocks": self.blocks, "counter": self.counter}, handle)

    def key(self, fd):
        info = os.fstat(fd)
        return f"{info.st_dev}:{info.st_ino}"

    def layout(self, fd):
        key = self.key(fd)
        if key not in self.blocks:
            count = -(-os.fstat(fd).st_size // self.BLOCK)
            self.blocks[key] = list(range(self.counter, self.counter + count))
            self.counter += count + 7
            self.save()
        return self.blocks[key]

    def probe(self, directory):
        return dm.Probe(self.state, self.detail, "")

    def extents(self, fd):
        return [dm.Extent(index * self.BLOCK, block * self.BLOCK, self.BLOCK, 0) for index, block in enumerate(self.layout(fd))]

    def dedupe(self, src_fd, dst_fd, offset, length):
        self.count += 1
        if self.count in self.raise_on:
            raise self.raise_on[self.count]
        if self.short:
            length = min(length, self.short)
        source, target = self.layout(src_fd), self.layout(dst_fd)
        if os.pread(src_fd, length, offset) != os.pread(dst_fd, length, offset):
            raise dm.Differs()
        first, last = offset // self.BLOCK, -(-(offset + length) // self.BLOCK)
        target[first:last] = source[first:last]
        self.calls.append((os.fstat(src_fd).st_ino, os.fstat(dst_fd).st_ino, offset, length))
        self.save()
        if self.touch_target:
            stamp = time.time_ns() + 5_000_000_000
            os.utime(dst_fd, ns=(stamp, stamp))
        if self.crash_after and self.count >= self.crash_after:
            os.kill(os.getpid(), signal.SIGKILL)
        if self.interrupt_after and self.count == self.interrupt_after:
            os.kill(os.getpid(), signal.SIGINT)
        return length

    def shared(self, root, target, keeper):
        with open(os.path.join(root, target), "rb") as one, open(os.path.join(root, keeper), "rb") as two:
            return self.layout(one.fileno()) == self.layout(two.fileno())

    def touched(self, root, rel):
        info = os.stat(os.path.join(root, rel))
        return any(call[1] == info.st_ino for call in self.calls)


class Tree:
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory(prefix="dedupe-test-")
        self.base = Path(os.path.realpath(self.temp.name))
        self.root = self.base / "ws"
        self.side = self.base / "side"
        self.root.mkdir()
        self.side.mkdir()
        self.now = time.time()

    def close(self):
        self.temp.cleanup()

    def put(self, rel, data, age=3600):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        stamp = int((self.now - age) * 1e9)
        os.utime(path, ns=(stamp, stamp))
        return path

    def inventories(self, wav, mp4):
        folder = self.root / "archive" / "corner"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "optional-delete-wav.txt").write_text("\n".join(wav) + "\n")
        (folder / "optional-delete-mp4.txt").write_text("\n".join(mp4) + "\n")


A, B, C, D, E, F, G = blob(1, 20000), blob(2, 30000), blob(3, 40000), blob(5, 100), blob(4, 30000), blob(6, 12288), blob(7, 9000)

WAV_LIST = [
    "archive/corner/a/dup_of_master.wav",
    "archive/corner/a/only.wav",
    "archive/corner/a/tiny.wav",
    "archive/corner/a/empty.wav",
    "archive/corner/a/new.wav",
    "archive/corner/a/link.wav",
    "archive/corner/a/missing.wav",
    "/etc/passwd",
    "archive/corner/../../x.wav",
    ".git/objects/x",
    "archive/corner/a/only.wav",
    "archive/linkdir/master.wav",
    "archive/corner/optional-delete-mp4.txt",
    "archive/corner/a/inside3.wav",
    "archive/corner/a/f1.wav",
    "archive/corner/a/hard.wav",
]
MP4_LIST = [
    "archive/corner/b/inside1.mp4",
    "archive/corner/b/inside2.mp4",
    "archive/corner/b/f2.mp4",
]
TARGETS = {
    "archive/corner/a/f1.wav": "keep/f.wav",
    "archive/corner/b/f2.mp4": "keep/f.wav",
    "archive/corner/a/dup_of_master.wav": "keep/master.wav",
    "archive/corner/b/inside1.mp4": "archive/corner/a/inside3.wav",
    "archive/corner/b/inside2.mp4": "archive/corner/a/inside3.wav",
}


def build_standard(tree):
    tree.put("keep/master.wav", A)
    tree.put("keep/samesize.wav", E)
    tree.put("keep/tiny.wav", D)
    tree.put("keep/f.wav", F)
    twin = tree.put("keep/hard-twin.wav", G)
    tree.put(".git/objects/x", B)
    tree.put(".git/objects/y", B)
    tree.put("keep/nested/.git/objects/z", B)
    tree.put("archive/corner/a/dup_of_master.wav", A)
    tree.put("archive/corner/a/only.wav", B)
    tree.put("archive/corner/a/tiny.wav", D)
    tree.put("archive/corner/a/empty.wav", b"")
    tree.put("archive/corner/a/new.wav", A, age=1)
    tree.put("archive/corner/a/inside3.wav", C)
    tree.put("archive/corner/a/f1.wav", F)
    os.link(twin, tree.root / "archive/corner/a/hard.wav")
    os.symlink("../../../keep/master.wav", tree.root / "archive/corner/a/link.wav")
    os.symlink("../keep", tree.root / "archive/linkdir")
    tree.put("archive/corner/b/inside1.mp4", C)
    tree.put("archive/corner/b/inside2.mp4", C)
    tree.put("archive/corner/b/f2.mp4", F)
    tree.inventories(WAV_LIST, MP4_LIST)


class Base(unittest.TestCase):
    def setUp(self):
        self.tree = Tree()
        self.addCleanup(self.tree.close)
        build_standard(self.tree)
        self.root = self.tree.root
        self.side = self.tree.side
        self.before = snapshot(self.root)
        self.manifest = self.side / "run.manifest.json"

    def apply(self, *args, backend=None, manifest=None):
        backend = backend or FakeBackend()
        code, out, err = run_main(self.root, "--apply", "--manifest", manifest or self.manifest, "--json", *args, backend=backend)
        return code, json.loads(out), backend

    def assert_untouched(self):
        self.assertEqual(snapshot(self.root), self.before)


class DryRunTest(Base):
    def test_reports_the_fixture_exactly_and_changes_nothing(self):
        code, out, err = run_main(self.root, "--json")
        self.assertEqual(code, 0, out + err)
        report = json.loads(out)
        self.assertEqual(report["mode"], "dry-run")
        self.assertEqual(report["listed"], 19)
        self.assertEqual(report["usable"], 10)
        content = report["content"]
        self.assertEqual(content["candidate_files"], 10)
        self.assertEqual(content["candidate_bytes"], 223_676)
        self.assertEqual(content["distinct_contents"], 6)
        self.assertEqual(content["unique_files"], {"files": 1, "bytes": 30_000})
        self.assertEqual(content["no_outside_copy"], {"assets": 2, "files": 4, "bytes": 70_000})
        self.assertEqual(content["with_outside_copy"], {"groups": 4, "files": 6, "bytes": 73_676})
        self.assertEqual(content["inside_only_duplicates"], {"groups": 1, "extra_files": 2, "bytes": 80_000})
        self.assertEqual(content["duplicate_groups"], 5)
        self.assertEqual(content["ceiling_bytes"], 144_676)
        self.assertEqual(content["candidate_bytes"] - content["no_outside_copy"]["bytes"] - len(G), content["ceiling_bytes"])
        plan = report["plan"]
        self.assertEqual(plan["actions"], 5)
        self.assertEqual(plan["action_bytes"], 124_576)
        self.assertEqual(plan["skipped"], {
            "inventory:empty": 1, "inventory:listed-twice": 1, "inventory:missing": 1, "inventory:outside-root": 2,
            "inventory:protected": 2, "inventory:symlink": 1, "inventory:symlink-in-path": 1,
            "plan:recently-modified": 1, "plan:same-inode": 1, "plan:too-small": 1})
        self.assertEqual({item["target"]: item["keeper"] for item in report["actions"]}, TARGETS)
        self.assertEqual(report["workspace"]["hashed"], 5)
        self.assert_untouched()

    def test_text_report_ends_with_the_result_line(self):
        code, out, err = run_main(self.root, backend=FakeBackend())
        self.assertEqual(code, 0)
        self.assertIn("never a quota", out)
        self.assertTrue(out.rstrip().splitlines()[-1].startswith("RESULT ok cmd=dedupe_media mode=dry-run dedupe=supported plan="), out)
        self.assert_untouched()

    def test_nothing_is_written_without_apply(self):
        backend = FakeBackend()
        report = self.side / "report.json"
        code, out, err = run_main(self.root, "--report", report, "--json", backend=backend)
        self.assertEqual(code, 0)
        self.assertEqual(backend.calls, [])
        self.assertEqual(json.loads(report.read_text())["plan"]["actions"], 5)
        self.assertEqual(sorted(os.listdir(self.side)), ["report.json"])
        self.assert_untouched()

    def test_report_file_is_never_overwritten_and_is_checked_before_any_scan(self):
        report = self.side / "report.json"
        report.write_text("keep me")
        with mock.patch.object(dm.Deduper, "scan", side_effect=AssertionError("scanned before checking the report path")):
            code, out, err = run_main(self.root, "--report", report, backend=FakeBackend())
        self.assertEqual(code, 4)
        self.assertIn("already exists", out)
        self.assertEqual(report.read_text(), "keep me")
        self.assert_untouched()

    def test_no_probe_never_opens_a_temporary_file(self):
        real_open = os.open
        flags_seen = []

        def spy(path, flags, *rest, **named):
            flags_seen.append(flags)
            return real_open(path, flags, *rest, **named)

        with mock.patch("os.open", spy):
            code, out, err = run_main(self.root, "--no-probe", "--json")
        self.assertEqual(code, 0, out + err)
        self.assertFalse(any(flags & os.O_TMPFILE == os.O_TMPFILE for flags in flags_seen))
        self.assertFalse(any(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT) for flags in flags_seen))
        self.assertEqual(json.loads(out)["dedupe"]["state"], "unknown")
        self.assert_untouched()

    def test_min_size_and_min_age_widen_the_plan(self):
        code, out, err = run_main(self.root, "--min-size", "1", "--min-age", "0", "--json", backend=FakeBackend())
        report = json.loads(out)
        self.assertEqual(report["plan"]["actions"], 7)
        self.assertNotIn("plan:too-small", report["plan"]["skipped"])
        self.assertNotIn("plan:recently-modified", report["plan"]["skipped"])
        self.assert_untouched()

    def test_custom_inventory_replaces_the_defaults(self):
        (self.root / "mine.txt").write_text("archive/corner/b/f2.mp4\n")
        self.before = snapshot(self.root)
        code, out, err = run_main(self.root, "--inventory", "mine.txt", "--json", backend=FakeBackend())
        report = json.loads(out)
        self.assertEqual(report["listed"], 1)
        self.assertEqual([item["target"] for item in report["actions"]], ["archive/corner/b/f2.mp4"])
        self.assert_untouched()

    def test_missing_inventory_is_an_environment_error(self):
        code, out, err = run_main(self.root, "--inventory", "nope.txt", backend=FakeBackend())
        self.assertEqual(code, 4)
        self.assertIn("cannot read the inventory", out)
        self.assert_untouched()

    def test_files_outside_the_inventories_are_never_candidates(self):
        code, out, err = run_main(self.root, "--json", backend=FakeBackend())
        listed = {item["target"] for item in json.loads(out)["actions"]}
        self.assertTrue(listed <= set(WAV_LIST) | set(MP4_LIST))
        self.assertFalse(any(name.startswith("keep/") for name in listed))

    def test_a_listed_path_outside_the_root_is_ignored(self):
        outside = self.side / "outside"
        outside.mkdir()
        (outside / "x.wav").write_bytes(A)
        self.tree.inventories(WAV_LIST + ["../side/outside/x.wav"], MP4_LIST)
        before = snapshot(self.side)
        backend = FakeBackend()
        code, data, _ = self.apply(backend=backend)
        self.assertEqual(code, 0)
        self.assertFalse(any("x.wav" in item["target"] for item in data["actions"]))
        self.assertEqual(snapshot(self.side), {**before, "run.manifest.json": mock.ANY, "run.manifest.json.log.jsonl": mock.ANY})
        self.assertEqual((outside / "x.wav").read_bytes(), A)


class RefusalTest(Base):
    def test_unsupported_or_unknown_filesystem_stops_and_explains(self):
        for state in ("unsupported", "unknown"):
            with self.subTest(state=state):
                backend = FakeBackend(state=state, detail="the fake kernel said no")
                code, out, err = run_main(self.root, "--apply", "--manifest", self.manifest, backend=backend)
                self.assertEqual(code, 3, out + err)
                self.assertIn("refused", out)
                self.assertIn("the fake kernel said no", out)
                self.assertIn("never falls back to hard links", out)
                self.assertIn("RESULT refused", out)
                self.assertEqual(backend.calls, [])
                self.assertFalse(self.manifest.exists())
                self.assert_untouched()

    def test_refusal_in_json_mode_is_machine_readable(self):
        code, out, err = run_main(self.root, "--apply", "--json", backend=FakeBackend(state="unsupported"))
        self.assertEqual(code, 3)
        data = json.loads(out)
        self.assertEqual(data["result"], "refused")
        self.assertIn("FIDEDUPERANGE", data["message"])
        self.assert_untouched()

    def test_the_dry_run_still_reports_when_unsupported(self):
        code, out, err = run_main(self.root, backend=FakeBackend(state="unsupported", detail="no"))
        self.assertEqual(code, 0)
        self.assertIn("block sharing UNSUPPORTED", out)
        self.assertIn("here --apply would refuse and change nothing", out)
        self.assertIn("dedupe=unsupported", out)
        self.assert_untouched()

    def test_probe_only_reports_the_verdict_through_the_exit_status(self):
        self.assertEqual(run_main(self.root, "--probe-only", backend=FakeBackend())[0], 0)
        self.assertEqual(run_main(self.root, "--probe-only", backend=FakeBackend(state="unsupported"))[0], 3)
        self.assert_untouched()

    def test_filesystem_that_stops_accepting_requests_mid_run_stops_everything(self):
        failure = dm.Unsupported("the fake kernel no longer accepts it", errno.EOPNOTSUPP)
        backend = FakeBackend(raise_on={2: failure})
        code, data, _ = self.apply(backend=backend)
        self.assertEqual(code, 3)
        self.assertIn("nothing else was tried", data["apply"]["refused"])
        self.assertEqual(data["apply"]["shared"], 1)
        self.assertEqual(data["apply"]["not_attempted"], 4)
        self.assertEqual(len(backend.calls), 1)
        self.assertEqual(snapshot(self.root), self.before)
        self.assertTrue(any(line["event"] == "refused" for line in journal_of(self.manifest)))

    def test_an_unexpected_kernel_error_stops_after_that_file(self):
        backend = FakeBackend(raise_on={2: OSError(errno.EIO, "boom")})
        code, data, _ = self.apply(backend=backend)
        self.assertEqual(code, 1)
        self.assertEqual([item["status"] for item in data["apply"]["errors"]], ["error:eio"])
        self.assertEqual(data["apply"]["not_attempted"], 3)
        self.assertEqual(len(backend.calls), 1)
        self.assertEqual(snapshot(self.root), self.before)

    def test_a_kernel_that_changes_file_attributes_is_caught(self):
        backend = FakeBackend(touch_target=True)
        code, data, _ = self.apply(backend=backend)
        self.assertEqual(code, 1)
        self.assertEqual(data["apply"]["errors"][0]["status"], "error:attributes-changed")
        self.assertEqual(len(backend.calls), 1)
        self.assertFalse(data["apply"]["verification"]["ok"])

    def test_the_real_kernel_refuses_when_it_cannot_share_blocks(self):
        if REAL["probe"].state == "supported":
            self.skipTest("this temporary directory can share blocks; the real apply test runs instead")
        result = subprocess.run([sys.executable, "-B", str(TOOL), "--root", str(self.root), "--apply", "--manifest", str(self.manifest)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertIn("refused", result.stdout)
        self.assertIn("never falls back to hard links", result.stdout)
        self.assertFalse(self.manifest.exists())
        self.assert_untouched()

    def test_the_real_kernel_probe_leaves_no_trace(self):
        folder = self.root / "archive" / "corner" / "a"
        before = os.stat(folder)
        probe = dm.KernelBackend().probe(str(folder))
        after = os.stat(folder)
        self.assertIn(probe.state, ("supported", "unsupported", "unknown"))
        self.assertEqual((before.st_mtime_ns, before.st_ctime_ns, before.st_nlink), (after.st_mtime_ns, after.st_ctime_ns, after.st_nlink))
        self.assert_untouched()

    def test_the_real_kernel_shares_blocks_when_the_filesystem_can(self):
        if REAL["probe"].state != "supported":
            self.skipTest("this temporary directory cannot share blocks")
        result = subprocess.run([sys.executable, "-B", str(TOOL), "--root", str(self.root), "--apply", "--manifest", str(self.manifest), "--json"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["apply"]["shared"], 5)
        self.assertTrue(data["apply"]["verification"]["ok"])
        kernel = dm.KernelBackend()
        for target, keeper in TARGETS.items():
            with open(self.root / target, "rb") as one, open(self.root / keeper, "rb") as two:
                self.assertEqual(dm.sharing_state(kernel.extents(one.fileno()), kernel.extents(two.fileno())), "shared")
        self.assertEqual(snapshot(self.root), self.before)
        target, keeper = "archive/corner/b/inside1.mp4", "archive/corner/a/inside3.wav"
        with open(self.root / target, "r+b") as handle:
            handle.write(b"edited")
        self.assertEqual((self.root / keeper).read_bytes(), C)
        self.assertEqual((self.root / target).read_bytes()[:6], b"edited")
        self.assertEqual((self.root / "archive/corner/b/inside2.mp4").read_bytes(), C)


class ApplyTest(Base):
    def test_shares_the_planned_files_and_preserves_everything_else(self):
        backend = FakeBackend()
        code, data, _ = self.apply(backend=backend)
        self.assertEqual(code, 0, data)
        apply = data["apply"]
        self.assertEqual((apply["shared"], apply["already_shared"], apply["errors"], apply["not_attempted"]), (5, 0, [], 0))
        self.assertEqual(apply["bytes_shared"], 124_576)
        self.assertTrue(apply["verification"]["ok"])
        for target, keeper in TARGETS.items():
            self.assertTrue(backend.shared(self.root, target, keeper), target)
        for rel in ("keep/master.wav", "keep/f.wav", "archive/corner/a/inside3.wav", "archive/corner/a/only.wav", "archive/corner/a/new.wav",
                    "archive/corner/a/tiny.wav", "archive/corner/a/hard.wav"):
            self.assertFalse(backend.touched(self.root, rel), rel)
        self.assertEqual(snapshot(self.root), self.before)

    def test_every_candidate_and_keeper_is_recorded_before_and_verified_after(self):
        code, data, _ = self.apply()
        manifest = json.loads(self.manifest.read_text())
        recorded = {item["path"]: item for item in manifest["files"]}
        self.assertEqual(len(recorded), 10 + 2)
        for rel, item in recorded.items():
            self.assertEqual(item["sha256"], digest(self.root / rel), rel)
            self.assertEqual(item["size"], os.stat(self.root / rel).st_size)
        self.assertEqual({item["target"]: item["keeper"] for item in manifest["actions"]}, TARGETS)
        self.assertEqual({item["role"] for item in manifest["files"]}, {"target", "keeper", "preserved"})
        events = journal_of(self.manifest)
        self.assertEqual(events[0]["event"], "start")
        self.assertEqual(events[-1]["event"], "finish")
        self.assertEqual(sum(1 for line in events if line["event"] == "file" and line["status"] == "shared"), 5)
        code, out, err = run_main(self.root, "--verify", self.manifest)
        self.assertEqual(code, 0, out)

    def test_nothing_is_deleted_renamed_linked_or_written_into_the_tree(self):
        real_open = os.open
        writes = []

        def spy(path, flags, *rest, **named):
            if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
                writes.append((str(path), named.get("dir_fd")))
            return real_open(path, flags, *rest, **named)

        forbidden = ["unlink", "remove", "rmdir", "rename", "replace", "link", "symlink", "truncate", "ftruncate",
                     "chmod", "chown", "mkdir", "makedirs", "utime"]
        with contextlib.ExitStack() as stack:
            for name in forbidden:
                stack.enter_context(mock.patch.object(os, name, side_effect=AssertionError(f"os.{name} was called")))
            stack.enter_context(mock.patch("os.open", spy))
            code, data, _ = self.apply()
        self.assertEqual(code, 0, data)
        self.assertEqual(len(writes), 2)
        for path, dir_fd in writes:
            self.assertIsNone(dir_fd)
            self.assertTrue(path.startswith(str(self.side)), path)
        self.assertEqual(snapshot(self.root), self.before)
        for rel, record in snapshot(self.root).items():
            if stat.S_ISREG(record[0]) and rel != "archive/corner/a/hard.wav" and rel != "keep/hard-twin.wav":
                self.assertEqual(record[5], 1, rel)

    def test_the_source_never_contains_a_way_to_delete_link_or_copy(self):
        import ast

        tree = ast.parse(TOOL.read_text())
        forbidden = {"unlink", "remove", "rmdir", "rename", "replace", "link", "symlink", "truncate", "ftruncate", "removedirs",
                     "chmod", "chown", "mkdir", "makedirs", "utime", "sendfile", "copy_file_range", "system", "popen"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "os":
                self.assertNotIn(node.attr, forbidden, f"os.{node.attr} at line {node.lineno}")
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [alias.name for alias in node.names] + ([node.module] if isinstance(node, ast.ImportFrom) and node.module else [])
                self.assertFalse({"shutil", "subprocess", "tempfile", "pathlib"} & set(names), f"import at line {node.lineno}")
        text = TOOL.read_text()
        for word in ("FICLONE", "O_TRUNC", "os.system"):
            self.assertNotIn(word, text)

    def test_a_second_run_finds_everything_shared_and_does_nothing(self):
        backend = FakeBackend()
        self.assertEqual(self.apply(backend=backend)[0], 0)
        calls = len(backend.calls)
        second = self.side / "second.manifest.json"
        code, data, _ = self.apply(backend=backend, manifest=second)
        self.assertEqual(code, 0)
        self.assertEqual(data["plan"]["actions"], 0)
        self.assertEqual(data["plan"]["skipped"]["plan:already-shared"], 5)
        self.assertEqual(data["apply"]["note"], "nothing to do")
        self.assertEqual(len(backend.calls), calls)
        self.assertFalse(second.exists())
        self.assertEqual(snapshot(self.root), self.before)

    def test_limit_acts_on_the_smallest_files_only(self):
        backend = FakeBackend()
        code, data, _ = self.apply("--limit", "2", backend=backend)
        self.assertEqual(data["apply"]["shared"], 2)
        done = [item["target"] for item in json.loads(self.manifest.read_text())["actions"]]
        self.assertEqual(done, ["archive/corner/a/f1.wav", "archive/corner/b/f2.mp4"])
        self.assertFalse(backend.shared(self.root, "archive/corner/b/inside1.mp4", "archive/corner/a/inside3.wav"))

    def test_the_plan_id_guards_against_a_changed_plan(self):
        plan = json.loads(run_main(self.root, "--json", backend=FakeBackend())[1])["plan"]["id"]
        code, out, err = run_main(self.root, "--apply", "--manifest", self.manifest, "--expect-plan-id", "0000000000000000", backend=FakeBackend())
        self.assertEqual(code, 3)
        self.assertIn("--expect-plan-id", out)
        self.assertFalse(self.manifest.exists())
        self.assert_untouched()
        code, data, _ = self.apply("--expect-plan-id", plan)
        self.assertEqual(code, 0)
        self.assertEqual(data["plan"]["id"], plan)

    def test_the_plan_id_changes_when_a_new_copy_appears(self):
        first = json.loads(run_main(self.root, "--json", backend=FakeBackend())[1])["plan"]["id"]
        self.tree.put("keep/another-c-copy.wav", C)
        second = json.loads(run_main(self.root, "--json", backend=FakeBackend())[1])["plan"]["id"]
        self.assertNotEqual(first, second)

    def test_default_manifest_goes_to_the_existing_moves_folder_and_never_makes_folders(self):
        code, out, err = run_main(self.root, "--apply", "--json", backend=FakeBackend())
        self.assertEqual(code, 4, out)
        self.assertIn("never makes folders", out)
        self.assert_untouched()
        (self.root / "archive" / "moves").mkdir()
        self.before = snapshot(self.root)
        code, out, err = run_main(self.root, "--apply", "--json", backend=FakeBackend())
        self.assertEqual(code, 0, out)
        names = sorted(os.listdir(self.root / "archive" / "moves"))
        self.assertEqual(len(names), 2)
        self.assertTrue(names[0].startswith("dedupe-") and names[0].endswith(".manifest.json"))
        self.assertTrue(names[1].endswith(".manifest.json.log.jsonl"))
        now = snapshot(self.root)
        self.assertEqual({key: now[key] for key in self.before if not key.startswith("archive/moves")},
                         {key: value for key, value in self.before.items() if not key.startswith("archive/moves")})

    def test_an_existing_manifest_is_never_overwritten_and_is_checked_before_any_scan(self):
        self.manifest.write_text("precious")
        with mock.patch.object(dm.Deduper, "scan", side_effect=AssertionError("scanned before checking the manifest path")):
            code, out, err = run_main(self.root, "--apply", "--manifest", self.manifest, backend=FakeBackend())
        self.assertEqual(code, 4)
        self.assertIn("already exists", out)
        self.assertEqual(self.manifest.read_text(), "precious")
        self.assert_untouched()

    def test_two_applies_cannot_run_at_once(self):
        held = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, held)
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        backend = FakeBackend()
        code, out, err = run_main(self.root, "--apply", "--manifest", self.manifest, backend=backend)
        self.assertEqual(code, 3)
        self.assertIn("another dedupe_media --apply is running", out)
        self.assertEqual(backend.calls, [])
        self.assert_untouched()

    def test_large_files_are_shared_in_steps(self):
        with mock.patch.object(dm, "STEP", 8192):
            backend = FakeBackend()
            code, data, _ = self.apply(backend=backend)
        self.assertEqual(code, 0)
        self.assertEqual(data["apply"]["shared"], 5)
        self.assertEqual(max(call[3] for call in backend.calls), 8192)
        self.assertGreater(len(backend.calls), 5)
        for target, keeper in TARGETS.items():
            self.assertTrue(backend.shared(self.root, target, keeper), target)
        self.assertEqual(snapshot(self.root), self.before)

    def test_a_kernel_that_shares_less_than_asked_is_asked_again_for_the_rest(self):
        backend = FakeBackend(short=4096)
        code, data, _ = self.apply(backend=backend)
        self.assertEqual(code, 0)
        self.assertEqual(data["apply"]["shared"], 5)
        self.assertEqual(max(call[3] for call in backend.calls), 4096)
        for target, keeper in TARGETS.items():
            self.assertTrue(backend.shared(self.root, target, keeper), target)
        self.assertEqual(snapshot(self.root), self.before)

    def test_verify_notices_a_change_made_after_the_run(self):
        self.assertEqual(self.apply()[0], 0)
        self.assertEqual(run_main(self.root, "--verify", self.manifest)[0], 0)
        with open(self.root / "archive/corner/b/inside1.mp4", "r+b") as handle:
            handle.write(b"X")
        code, out, err = run_main(self.root, "--verify", self.manifest)
        self.assertEqual(code, 1)
        self.assertIn("archive/corner/b/inside1.mp4", out)
        self.assertIn("content", out)


class ChangedFilesTest(Base):
    def check(self, mutate, target, status, flagged):
        original = dm.Deduper.run_actions
        inode = os.stat(self.root / target).st_ino

        def wrapper(deduper, chosen, journal):
            mutate()
            return original(deduper, chosen, journal)

        backend = FakeBackend()
        with mock.patch.object(dm.Deduper, "run_actions", wrapper):
            code, data, _ = self.apply(backend=backend)
        statuses = {line["target"]: line["status"] for line in journal_of(self.manifest) if line["event"] == "file"}
        self.assertEqual(statuses[target], status)
        self.assertEqual(sum(1 for value in statuses.values() if value == "shared"), 4)
        self.assertFalse(any(call[1] == inode for call in backend.calls))
        self.assertEqual(code, 1)
        self.assertEqual(data["apply"]["errors"], [])
        self.assertEqual(sorted(item["path"] for item in data["apply"]["verification"]["problems"]), sorted(flagged))
        return backend

    def test_a_modified_target_is_skipped(self):
        target = "archive/corner/b/inside1.mp4"
        self.check(lambda: (self.root / target).write_bytes(blob(99, 40000)), target, "skipped:changed", [target])

    def test_a_target_with_the_same_size_and_time_but_different_bytes_is_caught_by_the_byte_compare(self):
        target = "archive/corner/b/inside1.mp4"
        path = self.root / target
        stamp = os.stat(path).st_mtime_ns

        def mutate():
            with open(path, "r+b") as handle:
                handle.write(b"\x00" * 100)
            os.utime(path, ns=(stamp, stamp))

        self.check(mutate, target, "skipped:content-differs", [target])

    def test_a_grown_target_is_skipped(self):
        target = "archive/corner/a/f1.wav"
        def mutate():
            with open(self.root / target, "ab") as handle:
                handle.write(b"more")
        self.check(mutate, target, "skipped:changed", [target])

    def test_a_deleted_target_is_skipped(self):
        target = "archive/corner/a/dup_of_master.wav"
        self.check(lambda: os.unlink(self.root / target), target, "skipped:missing", [target])

    def test_a_target_swapped_for_a_symlink_is_skipped_and_the_link_target_is_untouched(self):
        target = "archive/corner/a/dup_of_master.wav"

        def mutate():
            os.unlink(self.root / target)
            os.symlink("../../../keep/master.wav", self.root / target)

        backend = self.check(mutate, target, "skipped:unsafe", [target])
        self.assertFalse(backend.touched(self.root, "keep/master.wav"))

    def test_a_target_that_gains_another_name_is_skipped(self):
        target = "archive/corner/b/inside2.mp4"
        self.check(lambda: os.link(self.root / target, self.root / "second-name.mp4"), target, "skipped:hard-linked", [target])

    def test_a_changed_copy_that_stays_is_skipped_for_every_file_that_depends_on_it(self):
        keeper = "keep/f.wav"
        original = dm.Deduper.run_actions

        def wrapper(deduper, chosen, journal):
            (self.root / keeper).write_bytes(blob(98, 12288))
            return original(deduper, chosen, journal)

        backend = FakeBackend()
        with mock.patch.object(dm.Deduper, "run_actions", wrapper):
            code, data, _ = self.apply(backend=backend)
        statuses = {line["target"]: line["status"] for line in journal_of(self.manifest) if line["event"] == "file"}
        self.assertEqual(statuses["archive/corner/a/f1.wav"], "skipped:keeper-changed")
        self.assertEqual(statuses["archive/corner/b/f2.mp4"], "skipped:keeper-changed")
        self.assertEqual(sum(1 for value in statuses.values() if value == "shared"), 3)
        self.assertFalse(backend.touched(self.root, "archive/corner/a/f1.wav"))
        self.assertEqual(code, 1)
        self.assertEqual([item["path"] for item in data["apply"]["verification"]["problems"]], [keeper])

    def test_files_that_change_or_vanish_during_the_scan_never_enter_the_plan(self):
        original = dm.Deduper.scan_workspace
        changed, swapped = "archive/corner/b/inside1.mp4", "archive/corner/b/inside2.mp4"

        def wrapper(deduper, wanted, known):
            found = original(deduper, wanted, known)
            (self.root / changed).write_bytes(blob(97, 40000))
            os.unlink(self.root / swapped)
            os.symlink("../a/inside3.wav", self.root / swapped)
            return found

        with mock.patch.object(dm.Deduper, "scan_workspace", wrapper):
            code, out, err = run_main(self.root, "--json", backend=FakeBackend())
        report = json.loads(out)
        planned = {item["target"] for item in report["actions"]}
        self.assertEqual(planned, {"archive/corner/a/f1.wav", "archive/corner/b/f2.mp4", "archive/corner/a/dup_of_master.wav"})
        reasons = {(item["path"], item["reason"], item["phase"]) for item in report["skipped"] if item["phase"] == "scan"}
        self.assertEqual(reasons, {(changed, "content-differs", "scan"), (swapped, "unreadable", "scan")})


class RaceTest(Base):
    def run_with(self, before_actions, backend=None):
        original = dm.Deduper.run_actions

        def wrapper(deduper, chosen, journal):
            before_actions()
            return original(deduper, chosen, journal)

        backend = backend or FakeBackend()
        with mock.patch.object(dm.Deduper, "run_actions", wrapper):
            code, data, _ = self.apply(backend=backend)
        statuses = {line["target"]: line["status"] for line in journal_of(self.manifest) if line["event"] == "file"}
        return code, data, statuses, backend

    def test_a_clock_that_makes_every_file_look_new_stops_all_sharing(self):
        original = dm.Deduper.run_actions

        def wrapper(deduper, chosen, journal):
            with mock.patch.object(dm.time, "time", return_value=self.tree.now - 3600 + 5):
                return original(deduper, chosen, journal)

        backend = FakeBackend()
        with mock.patch.object(dm.Deduper, "run_actions", wrapper):
            code, data, _ = self.apply(backend=backend)
        self.assertEqual(code, 0, data)
        self.assertEqual(data["apply"]["shared"], 0)
        self.assertEqual(data["apply"]["skipped"], {"recently-modified": 5})
        self.assertEqual(backend.calls, [])
        self.assertEqual(snapshot(self.root), self.before)

    def test_a_file_that_someone_else_already_shared_is_not_asked_again(self):
        backend = FakeBackend()
        target, keeper = "archive/corner/b/inside1.mp4", "archive/corner/a/inside3.wav"

        def share_it():
            with open(self.root / target, "rb") as one, open(self.root / keeper, "rb") as two:
                backend.layout(one.fileno())[:] = backend.layout(two.fileno())

        code, data, statuses, _ = self.run_with(share_it, backend)
        self.assertEqual(code, 0, data)
        self.assertEqual(statuses[target], "already-shared")
        self.assertEqual(data["apply"]["already_shared"], 1)
        self.assertEqual(data["apply"]["shared"], 4)
        self.assertEqual(len(backend.calls), 4)
        self.assertEqual(snapshot(self.root), self.before)

    def test_a_target_swapped_for_a_symlink_in_the_instant_before_it_is_opened_is_refused(self):
        target = "archive/corner/a/dup_of_master.wav"
        real_open = os.open
        armed = []

        def swap_then_open(path, flags, *rest, **named):
            if armed and path == "dup_of_master.wav" and named.get("dir_fd") is not None:
                armed.clear()
                os.unlink(self.root / target)
                os.symlink("../../../keep/master.wav", self.root / target)
            return real_open(path, flags, *rest, **named)

        backend = FakeBackend()
        with mock.patch("os.open", swap_then_open):
            code, data, statuses, _ = self.run_with(lambda: armed.append(True), backend)
        self.assertEqual(statuses[target], "skipped:unsafe")
        self.assertEqual(sum(1 for value in statuses.values() if value == "shared"), 4)
        self.assertFalse(backend.touched(self.root, "keep/master.wav"))
        self.assertEqual(code, 1)


class InterruptionTest(Base):
    def test_interrupt_at_a_file_boundary_stops_cleanly_and_resumes(self):
        backend = FakeBackend(interrupt_after=2)
        code, data, _ = self.apply(backend=backend)
        self.assertEqual(code, 130, data)
        self.assertTrue(data["apply"]["interrupted"])
        self.assertEqual(data["apply"]["shared"], 2)
        self.assertEqual(data["apply"]["not_attempted"], 3)
        self.assertTrue(data["apply"]["verification"]["ok"])
        self.assertEqual(snapshot(self.root), self.before)
        backend.interrupt_after = None
        second = self.side / "second.manifest.json"
        code, data, _ = self.apply(backend=backend, manifest=second)
        self.assertEqual(code, 0)
        self.assertEqual(data["apply"]["shared"], 3)
        self.assertEqual(data["plan"]["skipped"]["plan:already-shared"], 2)
        for target, keeper in TARGETS.items():
            self.assertTrue(backend.shared(self.root, target, keeper), target)
        self.assertEqual(snapshot(self.root), self.before)
        code, data, _ = self.apply(backend=backend, manifest=self.side / "third.manifest.json")
        self.assertEqual(data["apply"]["note"], "nothing to do")

    def test_interrupt_in_the_middle_of_a_file_leaves_it_partly_shared_and_intact(self):
        with mock.patch.object(dm, "STEP", 8192):
            backend = FakeBackend(interrupt_after=1)
            code, data, _ = self.apply(backend=backend)
            self.assertEqual(code, 130, data)
            self.assertEqual(data["apply"]["shared"], 0)
            self.assertEqual(snapshot(self.root), self.before)
            statuses = [line["status"] for line in journal_of(self.manifest) if line["event"] == "file"]
            self.assertEqual(statuses, ["interrupted"])
            with open(self.root / "archive/corner/a/f1.wav", "rb") as one, open(self.root / "keep/f.wav", "rb") as two:
                state = dm.sharing_state(backend.extents(two.fileno()), backend.extents(one.fileno()))
            self.assertEqual(state, "partial")
            backend.interrupt_after = None
            code, data, _ = self.apply(backend=backend, manifest=self.side / "second.manifest.json")
        self.assertEqual(code, 0)
        self.assertEqual(data["apply"]["shared"], 5)
        self.assertEqual(data["plan"]["actions"], 5)
        for target, keeper in TARGETS.items():
            self.assertTrue(backend.shared(self.root, target, keeper), target)
        self.assertEqual(snapshot(self.root), self.before)

    def test_killing_the_process_is_survivable_and_the_next_run_finishes(self):
        store = self.side / "kernel.json"

        def drive(manifest, crash_after):
            spec = {"store": str(store), "crash_after": crash_after,
                    "args": ["--root", str(self.root), "--apply", "--manifest", str(manifest), "--json"]}
            return subprocess.run([sys.executable, "-B", str(HERE), "--drive", json.dumps(spec)], capture_output=True, text=True)

        first = self.side / "first.manifest.json"
        result = drive(first, crash_after=2)
        self.assertEqual(result.returncode, -signal.SIGKILL, result.stdout + result.stderr)
        recorded = json.loads(first.read_text())
        self.assertEqual(len(recorded["actions"]), 5)
        events = journal_of(first)
        self.assertEqual(events[0]["event"], "start")
        self.assertEqual([line["event"] for line in events], ["start", "file"])
        self.assertEqual(snapshot(self.root), self.before)
        self.assertEqual(run_main(self.root, "--verify", first)[0], 0)
        second = self.side / "second.manifest.json"
        result = drive(second, crash_after=None)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertTrue(data["apply"]["verification"]["ok"])
        backend = FakeBackend(store=str(store))
        for target, keeper in TARGETS.items():
            self.assertTrue(backend.shared(self.root, target, keeper), target)
        self.assertEqual(snapshot(self.root), self.before)
        self.assertEqual(run_main(self.root, "--verify", second)[0], 0)
        third = drive(self.side / "third.manifest.json", crash_after=None)
        self.assertEqual(json.loads(third.stdout)["apply"]["note"], "nothing to do")


class CommandLineTest(unittest.TestCase):
    def test_help_and_bad_options(self):
        result = subprocess.run([sys.executable, "-B", str(TOOL), "--help"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--apply", result.stdout)
        result = subprocess.run([sys.executable, "-B", str(TOOL), "--app"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)

    def test_the_default_run_is_a_dry_run(self):
        tree = Tree()
        self.addCleanup(tree.close)
        build_standard(tree)
        before = snapshot(tree.root)
        result = subprocess.run([sys.executable, "-B", str(TOOL), "--root", str(tree.root)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("RESULT ok cmd=dedupe_media mode=dry-run", result.stdout)
        self.assertEqual(snapshot(tree.root), before)


def drive(argv):
    spec = json.loads(argv[0])
    backend = FakeBackend(store=spec["store"], crash_after=spec.get("crash_after"))
    sys.exit(dm.main(spec["args"], backend=backend))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--drive":
        drive(sys.argv[2:])
    else:
        unittest.main()
