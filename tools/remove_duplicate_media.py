#!/usr/bin/env python3
"""Delete redundant duplicate archive media and keep a verified copy of every distinct file.

  remove_duplicate_media.py [--root DIR] [--inventory FILE]... [options]
  remove_duplicate_media.py --apply --expect-plan-id ID [options]
  remove_duplicate_media.py --restore MANIFEST [--apply]
  remove_duplicate_media.py --verify MANIFEST

This tool is separate from dedupe_media.py, which shares disk blocks and never deletes.
Here redundant files really are deleted, so nothing happens without --apply and a plan id.

Scope. Only files named in the two inventories can ever be deleted, by default
archive/corner/optional-delete-wav.txt and optional-delete-mp4.txt, one path relative to
--root per line. Every other file is only read, as a possible surviving copy.

Surviving copies. A file is deleted only when an identical file stays behind: the same
SHA-256, and then the same bytes, compared again immediately before the deletion. The
survivor is chosen in this order:
  1. a durable file outside the lists: a finished film in corner/films, the production
     library and voice cache in corner/library, a folder named with --trust, or a file
     in an episode, alternates or early folder of the archive that is not on the lists
  2. a protected file on the lists
  3. one kept copy on the lists, the one with the shortest path
A copy that lives only in a test, experiment or work folder is never the survivor, because
those folders get cleaned out. A file with no other copy is never touched.

Protected, and kept as a possible survivor, when a file on the lists is:
  the lists themselves, archive/moves or inside .git
  outside archive/, which covers finished films, production code and assets
  named by a live document or program, found by scanning corner/, tools/corner and the
    top level for archive/ paths; a folder is kept whole, and for a named file its folder
    is kept whole unless that folder is archive/corner or higher
  anything in the newest released episode folder
  directly inside an episode folder, which is where the corner tools read it
  matched by --protect GLOB
Test files and folders named tests are not scanned: their fixtures are not dependencies.

Skipped as uncertain, never deleted: a symlink or a path through one, anything not an
ordinary file, a file with more than one name, a file below --min-size, a file changed
within --min-age seconds, a file a running program has open, a file a symlink points
at, a file that cannot be read or changed while it was read, and any file whose bytes
differ from the survivor when compared.

Finished films are guarded. Every corner/films/partN.mp4 must match the SHA-256 on its
card or --apply refuses. They are checked again afterwards.

Dry run is the default. It writes a proposal manifest (default
archive/moves/duplicate-removal-TIME-proposed.manifest.json, or --manifest FILE, or none
with --no-manifest) that records every proposed deletion with its size, checksum,
attributes, survivor and other copies. Directories are never removed.

--apply recomputes the plan and refuses unless --expect-plan-id matches the id the dry run
printed. It writes a fresh manifest and fsyncs it before the first deletion, and keeps an
fsynced journal beside it. For each file it opens by folder handle without following
symlinks, checks the file against the scan, reads it and the survivor through completely
and compares them byte for byte, checks them again, and only then unlinks the name. If the
survivor changes in the instant after, the deleted file is rebuilt from the open handle.
A signal stops it after the file in progress.

--restore recreates files from a manifest and its journal, copying from the survivor or
another verified copy. It never overwrites and does a dry run unless --apply is given.
--verify checks that every survivor in a manifest still matches its checksum.

  --limit N         apply only the N smallest deletions, for a first trial
  --min-size BYTES  leave smaller files alone (default 4096)
  --min-age SECS    leave files changed more recently alone (default 3600)
  --protect GLOB    also keep matching paths, relative to --root; repeatable
  --trust PREFIX    also accept copies under this folder as survivors; repeatable
  --report FILE     write the full report as JSON, never overwriting
  --json            print the report as JSON

Exit status: 0 ok, 1 errors or failed verification, 2 usage, 3 refused, 4 environment
problem, 130 interrupted.
"""
from __future__ import annotations

import argparse
import errno
import fcntl
import hashlib
import json
import os
import re
import signal
import stat
import sys
import time
from collections import Counter, defaultdict
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone
from fnmatch import fnmatchcase
from typing import Dict, Iterator, List, Optional, Tuple

FORMAT = "remove-duplicate-media/1"
DEFAULT_INVENTORIES = (
    "archive/corner/optional-delete-wav.txt",
    "archive/corner/optional-delete-mp4.txt",
)
LEDGER_DIR = "archive/moves"
FILMS_DIR = "corner/films"
LIBRARY_DIR = "corner/library"
CHUNK = 1 << 20
SURVIVOR_ORDER = ("film", "library", "trusted", "archive", "protected")
EPISODE_FOLDER = re.compile(r"part[1-9][0-9]*")
EPISODE_FILE = re.compile(r"archive/corner/part[1-9][0-9]*/[^/]+")
FILM_NAME = re.compile(r"part([1-9][0-9]*)\.mp4")
FILM_SHA = re.compile(r"SHA-256\W+(?:is\W+)?`?\**\s*`?([0-9a-f]{64})", re.IGNORECASE)
MENTION = re.compile(r"(?<![\w.-])(archive/[\w.@+=,{}/-]*)")
REFERENCE_SUFFIXES = {"", ".md", ".py", ".toml", ".txt", ".json", ".sh", ".yml", ".yaml", ".cfg", ".ini", ".glsl", ".rst"}
REFERENCE_SKIP = {".git", "archive", "venv", ".venv", "node_modules", "__pycache__", "library", "tests", "test",
                  "work", "out", "cache", "versions"}
REFERENCE_LIMIT = 1 << 20
CLASS_WORDS = {
    "film": "a finished film",
    "library": "the production library or voice cache",
    "trusted": "a folder you named with --trust",
    "archive": "another archive folder that is not on the lists",
    "protected": "a protected file on the lists",
    "kept": "one kept copy on the lists",
}
REASON_WORDS = {
    "invalid-path": "not a plain path inside the workspace",
    "protected": "kept by a protection rule",
    "missing": "already gone",
    "symlink": "a symlink",
    "linked-path": "reached through a symlinked folder",
    "not-regular": "not an ordinary file",
    "hard-linked": "has more than one name",
    "too-small": "smaller than the minimum size",
    "too-young": "changed too recently",
    "unreadable": "could not be read",
    "changed-while-scanning": "changed while it was read",
    "open-file": "open in a running program",
    "symlink-target": "a symlink points at it or its folder",
    "not-verified": "did not match its survivor byte for byte",
}

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_REFUSED = 3
EXIT_ENVIRONMENT = 4
EXIT_INTERRUPTED = 130


class Refusal(Exception):
    pass


class EnvironmentProblem(Exception):
    pass


class Unsafe(Exception):
    pass


class Changed(Exception):
    pass


class Differs(Exception):
    pass


class Alarm(Exception):
    pass


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def gb(size: int) -> str:
    return f"{size / 1e9:.2f} GB"


def under(rel: str, prefix: str) -> bool:
    return rel == prefix or rel.startswith(prefix + "/")


def ancestors(rel: str) -> Iterator[str]:
    parts = rel.split("/")
    for count in range(1, len(parts)):
        yield "/".join(parts[:count])


@dataclass
class Entry:
    rel: str
    size: int
    dev: int
    ino: int
    mtime_ns: int
    ctime_ns: int
    nlink: int
    mode: int
    uid: int
    gid: int
    blocks: int
    sha256: str = ""
    rule: str = ""

    def signature(self) -> Tuple[int, int, int, int, int]:
        return (self.dev, self.ino, self.size, self.mtime_ns, self.ctime_ns)

    @classmethod
    def from_stat(cls, rel: str, info: os.stat_result) -> "Entry":
        return cls(rel, info.st_size, info.st_dev, info.st_ino, info.st_mtime_ns, info.st_ctime_ns,
                   info.st_nlink, info.st_mode, info.st_uid, info.st_gid, info.st_blocks)


@dataclass
class Skip:
    rel: str
    reason: str
    detail: str
    size: int = 0


@dataclass
class Rule:
    name: str
    why: str
    prefixes: List[str] = field(default_factory=list)
    evidence: List[str] = field(default_factory=list)


@dataclass
class Group:
    size: int
    sha256: str
    cands: List[Entry] = field(default_factory=list)
    kept: List[Entry] = field(default_factory=list)
    outside: List[Entry] = field(default_factory=list)


@dataclass
class Deletion:
    entry: Entry
    survivor: Entry
    survivor_class: str
    alternates: List[Tuple[str, str]]


RULE_FILM = Rule("finished-film", "finished films are never touched")
RULE_PRODUCTION = Rule("production", "production code and assets outside the archive are never touched")
RULE_OUTSIDE = Rule("outside-archive", "only files inside the archive can be removed")
RULE_EPISODE_FILE = Rule("episode-file", "the corner tools read files directly inside an episode folder")
RULE_USER = Rule("user", "protected on the command line")


class Hooks:
    def after_scan(self, remover: "Remover") -> None:
        pass

    def after_plan(self, remover: "Remover") -> None:
        pass

    def before_compare(self, item: Deletion) -> None:
        pass

    def after_compare(self, item: Deletion) -> None:
        pass

    def after_verify(self, item: Deletion) -> None:
        pass

    def before_unlink(self, item: Deletion) -> None:
        pass

    def after_unlink(self, item: Deletion) -> None:
        pass


def stat_signature(info: os.stat_result) -> Tuple[int, int, int, int, int]:
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


class Handle:
    def __init__(self, fd: int, info: os.stat_result):
        self.fd = fd
        self.st = info

    def __enter__(self) -> "Handle":
        return self

    def __exit__(self, *_exc) -> None:
        os.close(self.fd)


class Parent:
    def __init__(self, root: str, rel: str):
        self.root = root
        self.parts = rel.split("/")
        self.fd = -1

    def __enter__(self) -> Tuple[int, str]:
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC
        self.fd = os.open(self.root, flags)
        try:
            for part in self.parts[:-1]:
                try:
                    nxt = os.open(part, flags | os.O_NOFOLLOW, dir_fd=self.fd)
                except OSError as exc:
                    if exc.errno in (errno.ELOOP, errno.ENOTDIR):
                        raise Unsafe("a folder on the path is a symlink or not a folder") from exc
                    raise
                os.close(self.fd)
                self.fd = nxt
        except BaseException:
            os.close(self.fd)
            raise
        return self.fd, self.parts[-1]

    def __exit__(self, *_exc) -> None:
        os.close(self.fd)


def lstat_safe(root: str, rel: str) -> os.stat_result:
    with Parent(root, rel) as (folder, name):
        return os.stat(name, dir_fd=folder, follow_symlinks=False)


def open_regular(root: str, rel: str) -> Handle:
    with Parent(root, rel) as (folder, name):
        before = os.stat(name, dir_fd=folder, follow_symlinks=False)
        if stat.S_ISLNK(before.st_mode):
            raise Unsafe("it is a symlink")
        if not stat.S_ISREG(before.st_mode):
            raise Unsafe("it is not an ordinary file")
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_NOCTTY | os.O_CLOEXEC
        try:
            fd = os.open(name, flags | os.O_NOATIME, dir_fd=folder)
        except PermissionError:
            fd = os.open(name, flags, dir_fd=folder)
        except OSError as exc:
            if exc.errno == errno.ELOOP:
                raise Unsafe("it is a symlink") from exc
            raise
        opened = os.fstat(fd)
        if (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino) or not stat.S_ISREG(opened.st_mode):
            os.close(fd)
            raise Unsafe("it was replaced while being opened")
        return Handle(fd, opened)


def read_exact(fd: int, offset: int, want: int) -> bytes:
    pieces = []
    got = 0
    while got < want:
        piece = os.pread(fd, want - got, offset + got)
        if not piece:
            break
        pieces.append(piece)
        got += len(piece)
    return pieces[0] if len(pieces) == 1 else b"".join(pieces)


def forget_pages(*fds: int) -> None:
    for fd in fds:
        try:
            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
        except (AttributeError, OSError):
            return


def sha256_of(fd: int) -> Tuple[str, int]:
    digest = hashlib.sha256()
    offset = 0
    while True:
        piece = os.pread(fd, CHUNK, offset)
        if not piece:
            break
        digest.update(piece)
        offset += len(piece)
    forget_pages(fd)
    return digest.hexdigest(), offset


def compare_and_hash(fd_a: int, fd_b: int, size: int) -> Optional[str]:
    digest = hashlib.sha256()
    offset = 0
    while offset < size:
        want = min(CHUNK, size - offset)
        left = read_exact(fd_a, offset, want)
        right = read_exact(fd_b, offset, want)
        if len(left) != want or left != right:
            return None
        digest.update(left)
        offset += want
    if os.pread(fd_a, 1, size) or os.pread(fd_b, 1, size):
        return None
    forget_pages(fd_a, fd_b)
    return digest.hexdigest()


def read_inventory(path: str) -> List[str]:
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        raise EnvironmentProblem(f"cannot read the inventory {path}: {exc.strerror}") from exc
    names = []
    for raw in data.split(b"\n"):
        if raw.endswith(b"\r"):
            raw = raw[:-1]
        if raw:
            names.append(os.fsdecode(raw))
    return names


def path_problem(rel: str) -> Optional[Tuple[str, str]]:
    if "\0" in rel:
        return "invalid-path", "the path holds a NUL byte"
    if rel.startswith("/"):
        return "invalid-path", "the path is absolute"
    parts = rel.split("/")
    if ".." in parts:
        return "invalid-path", "the path climbs out with .."
    if "" in parts or "." in parts:
        return "invalid-path", "the path is not a plain relative path"
    if ".git" in parts:
        return "protected", "ledger"
    return None


def adopt_owner(fd: int, folder: str) -> None:
    if os.geteuid() == 0:
        info = os.stat(folder)
        os.fchown(fd, info.st_uid, info.st_gid)


def sync_folder(folder: str) -> None:
    try:
        fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def write_new_file(path: str, text: str) -> None:
    folder = os.path.dirname(os.path.abspath(path))
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC, 0o644)
    try:
        os.fchmod(fd, 0o644)
        adopt_owner(fd, folder)
        view = memoryview(text.encode("utf-8"))
        while view:
            view = view[os.write(fd, view):]
        os.fsync(fd)
    finally:
        os.close(fd)
    sync_folder(folder)


class Journal:
    def __init__(self, path: str):
        folder = os.path.dirname(os.path.abspath(path))
        self.fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_APPEND | os.O_CLOEXEC, 0o644)
        os.fchmod(self.fd, 0o644)
        adopt_owner(self.fd, folder)
        os.fsync(self.fd)
        sync_folder(folder)

    def write(self, event: Dict, durable: bool = False) -> None:
        line = json.dumps(dict(event, time=utc_stamp()), sort_keys=True, ensure_ascii=True) + "\n"
        os.write(self.fd, line.encode("ascii"))
        if durable:
            os.fsync(self.fd)

    def close(self) -> None:
        os.close(self.fd)


class StopFlag:
    def __init__(self) -> None:
        self.requested = False
        self.signal = 0
        self.saved: Dict[int, object] = {}

    def trip(self, number, _frame) -> None:
        self.requested = True
        self.signal = number
        self.release()

    def hold(self) -> None:
        for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            try:
                self.saved[number] = signal.signal(number, self.trip)
            except ValueError:
                return

    def release(self) -> None:
        saved, self.saved = self.saved, {}
        for number, handler in saved.items():
            if handler is not None:
                signal.signal(number, handler)


class Progress:
    def __init__(self, enabled: bool, interval: float = 10.0):
        self.enabled = enabled
        self.interval = interval
        self.last = time.monotonic()

    def tick(self, label: str, done: int, total: int) -> None:
        now = time.monotonic()
        if self.enabled and now - self.last >= self.interval:
            self.last = now
            print(f"  {label}: {done / 1e9:.2f} of {total / 1e9:.2f} GB", file=sys.stderr, flush=True)


def create_copy(source_fd: int, folder: int, name: str, meta: Dict) -> None:
    temp = f".rdm-{os.getpid()}-{time.monotonic_ns()}.tmp"
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600, dir_fd=folder)
    try:
        digest = hashlib.sha256()
        offset = 0
        size = meta["size"]
        while offset < size:
            piece = os.pread(source_fd, min(CHUNK, size - offset), offset)
            if not piece:
                raise Changed("the source ended early")
            digest.update(piece)
            view = memoryview(piece)
            while view:
                view = view[os.write(fd, view):]
            offset += len(piece)
        if os.pread(source_fd, 1, size):
            raise Changed("the source is longer than recorded")
        if digest.hexdigest() != meta["sha256"]:
            raise Changed("the source does not match the recorded checksum")
        os.fsync(fd)
        os.fchmod(fd, meta["mode"] & 0o7777)
        if os.geteuid() == 0:
            os.fchown(fd, meta["uid"], meta["gid"])
        os.utime(fd, ns=(meta["mtime_ns"], meta["mtime_ns"]))
        os.link(temp, name, src_dir_fd=folder, dst_dir_fd=folder, follow_symlinks=False)
    finally:
        os.close(fd)
        try:
            os.unlink(temp, dir_fd=folder)
        except FileNotFoundError:
            pass


class Remover:
    def __init__(self, args: argparse.Namespace, hooks: Optional[Hooks] = None):
        self.args = args
        self.hooks = hooks or Hooks()
        self.root = os.path.realpath(args.root)
        self.inventories = [self.relative(name) for name in (args.inventory or DEFAULT_INVENTORIES)]
        self.trusted = [self.relative(name) for name in (args.trust or [])]
        self.globs = list(args.protect or [])
        self.min_size = args.min_size
        self.min_age = args.min_age
        self.clock = time.time()
        self.progress = Progress(sys.stderr.isatty())
        self.rules: List[Rule] = []
        self.films: Dict = {}
        self.listed: List[Tuple[str, str]] = []
        self.repeated = 0
        self.known: set = set()
        self.skipped: List[Skip] = []
        self.candidates: List[Entry] = []
        self.kept: List[Entry] = []
        self.outside: List[Entry] = []
        self.links: Dict[str, str] = {}
        self.walk: Counter = Counter()
        self.open_scan: Dict = {}
        self.hits: Counter = Counter()
        self.scanned_files = 0
        self.ignored_references = 0
        self.groups: List[Group] = []
        self.deletions: List[Deletion] = []
        self.accounting: Dict[str, int] = {}
        self.lock_fd = -1
        self.manifest_path = ""
        self.journal_path = ""

    def relative(self, name: str) -> str:
        if os.path.isabs(name):
            name = os.path.relpath(name, self.root)
        name = os.path.normpath(name)
        if name == ".." or name.startswith("../"):
            raise EnvironmentProblem(f"{name} is outside the workspace root")
        return name

    def lock(self) -> None:
        path = os.path.join(self.root, self.inventories[0])
        try:
            fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC)
        except OSError:
            return
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            os.close(fd)
            raise Refusal("refused: another run of this tool holds the lock on the first inventory") from None
        except OSError:
            pass
        self.lock_fd = fd

    def unlock(self) -> None:
        if self.lock_fd >= 0:
            os.close(self.lock_fd)
            self.lock_fd = -1

    def check_outputs(self, mode: str) -> None:
        paths = []
        if self.args.manifest:
            self.manifest_path = os.path.abspath(self.args.manifest)
        elif not (mode == "dry-run" and self.args.no_manifest):
            kind = "applied" if mode == "apply" else "proposed"
            self.manifest_path = os.path.join(self.root, LEDGER_DIR, f"duplicate-removal-{utc_stamp()}-{kind}.manifest.json")
        if self.manifest_path:
            self.journal_path = journal_name(self.manifest_path) if mode == "apply" else ""
            paths += [self.manifest_path] + ([self.journal_path] if self.journal_path else [])
        if self.args.report:
            paths.append(os.path.abspath(self.args.report))
        for path in paths:
            if os.path.lexists(path):
                raise EnvironmentProblem(f"{path} already exists; this tool never overwrites a file")
            if not os.path.isdir(os.path.dirname(path)):
                raise EnvironmentProblem(f"the folder for {path} does not exist; this tool never makes folders")
        if mode == "apply" and not self.manifest_path:
            raise Refusal("refused: --apply needs a manifest")

    def load(self) -> None:
        names: Dict[str, str] = {}
        for inventory in self.inventories:
            for name in read_inventory(os.path.join(self.root, inventory)):
                if name in names:
                    self.repeated += 1
                else:
                    names[name] = inventory
        self.listed = sorted(names.items())
        self.films = self.check_films()
        self.rules = self.build_rules()
        for rel, _inventory in self.listed:
            self.classify(rel)

    def skip(self, rel: str, reason: str, detail: str, size: int = 0) -> None:
        self.skipped.append(Skip(rel, reason, detail, size))

    def check_films(self) -> Dict:
        folder = os.path.join(self.root, FILMS_DIR)
        films: List[Dict] = []
        problems: List[str] = []
        try:
            names = sorted(os.listdir(folder))
        except OSError:
            return {"count": 0, "ok": False, "films": [], "problems": ["there is no finished films folder"], "numbers": []}
        for name in names:
            match = FILM_NAME.fullmatch(name)
            if not match:
                continue
            number = int(match[1])
            try:
                with open_regular(self.root, f"{FILMS_DIR}/{name}") as handle:
                    digest, count = sha256_of(handle.fd)
            except (OSError, Unsafe) as exc:
                problems.append(f"part{number}: cannot be read ({exc})")
                continue
            try:
                with open(os.path.join(folder, f"part{number}.md"), encoding="utf-8", errors="replace") as card:
                    named = FILM_SHA.findall(card.read())
            except OSError:
                problems.append(f"part{number}: its card is missing")
                continue
            if not named or named[0].lower() != digest:
                problems.append(f"part{number}: the film does not match the SHA-256 on its card")
            films.append({"part": number, "sha256": digest, "bytes": count})
        numbers = sorted(item["part"] for item in films)
        if not films:
            problems.append("there are no finished films")
        return {"count": len(films), "ok": not problems, "films": films, "problems": problems, "numbers": numbers}

    def build_rules(self) -> List[Rule]:
        rules = [Rule("ledger", "the lists, the move logs and Git data are never touched", self.inventories + [LEDGER_DIR])]
        latest = max(self.films["numbers"], default=0)
        if latest:
            rules.append(Rule("latest-episode", f"Part {latest} is the newest released episode and the start of the next",
                              [f"archive/corner/part{latest}"], [f"{FILMS_DIR}/part{latest}.mp4"]))
        return rules + self.reference_rules()

    def reference_files(self) -> Iterator[str]:
        me = os.path.basename(__file__)
        tops = [(self.root, False), (os.path.join(self.root, "corner"), True), (os.path.join(self.root, "tools", "corner"), True),
                (os.path.join(self.root, "tools"), False)]
        for top, deep in tops:
            stack = [top]
            while stack:
                folder = stack.pop()
                try:
                    with os.scandir(folder) as scan:
                        children = sorted(scan, key=lambda item: item.name)
                except OSError:
                    continue
                for child in children:
                    try:
                        if child.is_symlink():
                            continue
                        if child.is_dir(follow_symlinks=False):
                            if deep and child.name not in REFERENCE_SKIP:
                                stack.append(child.path)
                            continue
                        if not child.is_file(follow_symlinks=False):
                            continue
                        suffix = os.path.splitext(child.name)[1].lower()
                        if suffix not in REFERENCE_SUFFIXES or child.name.startswith("test_"):
                            continue
                        if child.stat(follow_symlinks=False).st_size > REFERENCE_LIMIT or child.name == me:
                            continue
                    except OSError:
                        continue
                    yield child.path

    def reference_prefix(self, text: str) -> Optional[str]:
        text = text.split("{")[0].rstrip(".,;:)'\"`")
        rel = text.rstrip("/")
        parts = rel.split("/")
        if len(parts) < 3 or "" in parts or ".." in parts or "." in parts:
            return None
        try:
            info = os.lstat(os.path.join(self.root, rel))
        except (OSError, ValueError):
            return None
        if stat.S_ISDIR(info.st_mode):
            return rel
        if stat.S_ISREG(info.st_mode):
            return "/".join(parts[:-1]) if len(parts) > 3 else rel
        return None

    def reference_rules(self) -> List[Rule]:
        found: Dict[str, List[str]] = defaultdict(list)
        for path in self.reference_files():
            try:
                with open(path, encoding="utf-8", errors="replace") as handle:
                    lines = handle.read().splitlines()
            except OSError:
                continue
            self.scanned_files += 1
            shown = os.path.relpath(path, self.root)
            for number, line in enumerate(lines, 1):
                if "archive/" not in line:
                    continue
                for match in MENTION.finditer(line):
                    prefix = self.reference_prefix(match.group(1))
                    if prefix:
                        found[prefix].append(f"{shown}:{number}")
                    else:
                        self.ignored_references += 1
        return [Rule("required-path", f"{evidence[0]} names it", [prefix], evidence[:3])
                for prefix, evidence in sorted(found.items())]

    def rule_for(self, rel: str) -> Optional[Rule]:
        if not under(rel, "archive"):
            if under(rel, FILMS_DIR):
                return RULE_FILM
            if under(rel, "corner") or under(rel, "tools"):
                return RULE_PRODUCTION
            return RULE_OUTSIDE
        for rule in self.rules:
            for prefix in rule.prefixes:
                if under(rel, prefix):
                    return rule
        if EPISODE_FILE.fullmatch(rel):
            return RULE_EPISODE_FILE
        for pattern in self.globs:
            if fnmatchcase(rel, pattern) or any(fnmatchcase(parent, pattern) for parent in ancestors(rel)):
                return RULE_USER
        return None

    def classify(self, rel: str) -> None:
        problem = path_problem(rel)
        if problem:
            self.skip(rel, *problem)
            return
        rule = self.rule_for(rel)
        if rule and not under(rel, "archive"):
            self.skip(rel, "protected", rule.name)
            return
        self.known.add(rel)
        try:
            info = lstat_safe(self.root, rel)
        except FileNotFoundError:
            self.skip(rel, "missing", "it is already gone")
            return
        except Unsafe as exc:
            self.skip(rel, "linked-path", str(exc))
            return
        except OSError as exc:
            self.skip(rel, "unreadable", exc.strerror or "")
            return
        if stat.S_ISLNK(info.st_mode):
            self.skip(rel, "symlink", "it is a symlink")
        elif not stat.S_ISREG(info.st_mode):
            self.skip(rel, "not-regular", "it is not an ordinary file")
        elif info.st_nlink > 1:
            self.skip(rel, "hard-linked", f"it has {info.st_nlink} names", info.st_size)
        elif info.st_size < self.min_size:
            self.skip(rel, "too-small", f"under {self.min_size} bytes", info.st_size)
        elif self.clock - info.st_mtime_ns / 1e9 < self.min_age:
            self.skip(rel, "too-young", f"changed under {self.min_age:g} seconds ago", info.st_size)
        else:
            entry = Entry.from_stat(rel, info)
            entry.rule = rule.name if rule else ""
            if rule:
                self.hits[(rule.name, rule.prefixes[0] if rule.prefixes else "")] += 1
            (self.kept if rule else self.candidates).append(entry)

    def note_link(self, path: str) -> None:
        self.walk["symlinks"] += 1
        try:
            target = os.path.realpath(path)
        except OSError:
            return
        if target == self.root or target.startswith(self.root + os.sep):
            self.links.setdefault(target[len(self.root) + 1:], os.path.relpath(path, self.root))

    def walk_workspace(self, wanted: set) -> List[Entry]:
        found: List[Entry] = []
        stack = [self.root]
        prefix = len(self.root) + 1
        root_dev = os.stat(self.root).st_dev
        while stack:
            folder = stack.pop()
            try:
                with os.scandir(folder) as scan:
                    children = list(scan)
            except OSError:
                self.walk["unreadable_folders"] += 1
                continue
            for child in children:
                try:
                    if child.is_symlink():
                        self.note_link(child.path)
                        continue
                    if child.is_dir(follow_symlinks=False):
                        if child.name == ".git":
                            continue
                        if child.stat(follow_symlinks=False).st_dev != root_dev:
                            self.walk["other_filesystems"] += 1
                            continue
                        stack.append(child.path)
                        continue
                    if not child.is_file(follow_symlinks=False):
                        continue
                    info = child.stat(follow_symlinks=False)
                except OSError:
                    continue
                self.walk["files"] += 1
                self.walk["bytes"] += info.st_size
                rel = child.path[prefix:]
                if info.st_size in wanted and rel not in self.known:
                    found.append(Entry.from_stat(rel, info))
        return found

    def open_inodes(self) -> set:
        inodes = set()
        inspected = blocked = 0
        mine = os.getpid()
        try:
            pids = [name for name in os.listdir("/proc") if name.isdigit()]
        except OSError:
            self.open_scan = {"available": False, "processes": 0, "unreadable": 0}
            return inodes
        for pid in pids:
            if int(pid) == mine:
                continue
            fd_dir = f"/proc/{pid}/fd"
            try:
                names = os.listdir(fd_dir)
            except FileNotFoundError:
                continue
            except OSError:
                blocked += 1
                continue
            inspected += 1
            for name in names:
                try:
                    info = os.stat(f"{fd_dir}/{name}")
                except OSError:
                    continue
                if stat.S_ISREG(info.st_mode):
                    inodes.add((info.st_dev, info.st_ino))
        self.open_scan = {"available": True, "processes": inspected, "unreadable": blocked}
        return inodes

    def precheck(self) -> None:
        busy = self.open_inodes()
        keep = []
        for entry in self.candidates:
            if (entry.dev, entry.ino) in busy:
                self.skip(entry.rel, "open-file", "a running program has it open", entry.size)
                continue
            linked = next((self.links[name] for name in [entry.rel, *ancestors(entry.rel)] if name in self.links), "")
            if linked:
                self.skip(entry.rel, "symlink-target", f"{linked} points at it or its folder", entry.size)
                continue
            keep.append(entry)
        self.candidates = keep

    def hash_entries(self, entries: List[Entry], label: str, note: bool) -> List[Entry]:
        good = []
        total = sum(entry.size for entry in entries)
        done = 0
        for entry in entries:
            try:
                with open_regular(self.root, entry.rel) as handle:
                    if stat_signature(handle.st) != entry.signature():
                        raise Changed("it changed after it was listed")
                    digest, count = sha256_of(handle.fd)
                    if count != entry.size or stat_signature(os.fstat(handle.fd)) != entry.signature():
                        raise Changed("it changed while it was read")
            except (OSError, Unsafe, Changed) as exc:
                if note:
                    self.skip(entry.rel, "changed-while-scanning" if isinstance(exc, Changed) else "unreadable", str(exc), entry.size)
                else:
                    self.walk["unreadable_elsewhere"] += 1
                continue
            entry.sha256 = digest
            good.append(entry)
            done += entry.size
            self.progress.tick(label, done, total)
        return good

    def scan(self) -> None:
        wanted = {entry.size for entry in self.candidates + self.kept}
        found = self.walk_workspace(wanted)
        self.precheck()
        usable = self.hash_entries(sorted(self.candidates + self.kept, key=lambda item: item.rel), "hashing the lists", True)
        self.candidates = [entry for entry in usable if not entry.rule]
        self.kept = [entry for entry in usable if entry.rule]
        sizes = {entry.size for entry in usable}
        matches = sorted((entry for entry in found if entry.size in sizes), key=lambda item: item.rel)
        self.walk["same_size"] = len(matches)
        self.outside = self.hash_entries(matches, "hashing same-size files elsewhere", False)
        table: Dict[Tuple[int, str], Group] = {}
        for entry in usable:
            group = table.setdefault((entry.size, entry.sha256), Group(entry.size, entry.sha256))
            (group.kept if entry.rule else group.cands).append(entry)
        for entry in self.outside:
            group = table.get((entry.size, entry.sha256))
            if group:
                group.outside.append(entry)
        self.groups = [table[key] for key in sorted(table)]

    def survivor_class(self, rel: str) -> str:
        if under(rel, FILMS_DIR):
            return "film"
        if under(rel, LIBRARY_DIR):
            return "library"
        if any(under(rel, prefix) for prefix in self.trusted):
            return "trusted"
        parts = rel.split("/")
        if len(parts) > 3 and parts[0] == "archive" and parts[1] == "corner" and (
                EPISODE_FOLDER.fullmatch(parts[2]) or parts[2] in ("alternates", "early")):
            return "archive"
        return ""

    @staticmethod
    def rank(cls: str, entry: Entry) -> Tuple[int, int, int, str]:
        return (SURVIVOR_ORDER.index(cls), entry.rel.count("/"), len(entry.rel), entry.rel)

    def decide(self, group: Group) -> List[Deletion]:
        cands = sorted(group.cands, key=lambda item: item.rel)
        durable: List[Tuple[str, Entry]] = []
        loose: List[Entry] = []
        for ref in group.outside:
            cls = self.survivor_class(ref.rel)
            if cls:
                durable.append((cls, ref))
            else:
                loose.append(ref)
        durable += [("protected", entry) for entry in group.kept]
        inventory_copies = len(cands) + len(group.kept)
        ceiling = (inventory_copies if group.outside else inventory_copies - 1) * group.size if inventory_copies else 0
        if durable:
            cls, survivor = min(durable, key=lambda pair: self.rank(*pair))
            doomed = cands
        elif len(cands) >= 2:
            survivor = min(cands, key=lambda item: (item.rel.count("/"), len(item.rel), item.rel))
            cls = "kept"
            doomed = [entry for entry in cands if entry is not survivor]
        else:
            survivor, cls, doomed = None, "", []
        held = group.size if (not durable and loose and cands) else 0
        residual = ceiling - len(doomed) * group.size - held
        self.accounting["ceiling"] = self.accounting.get("ceiling", 0) + ceiling
        self.accounting["held_back"] = self.accounting.get("held_back", 0) + held
        key = "protected_kept" if group.kept else "unexplained"
        self.accounting[key] = self.accounting.get(key, 0) + residual
        if not doomed:
            return []
        others: List[Tuple[str, str]] = []
        for pair_cls, entry in durable:
            if entry is not survivor:
                others.append((entry.rel, pair_cls))
        others += [(entry.rel, "loose") for entry in loose]
        return [Deletion(entry, survivor, cls, sorted(others)) for entry in doomed]

    @contextmanager
    def verified_pair(self, item: Deletion) -> Iterator[Tuple[Handle, Handle]]:
        cand, surv = item.entry, item.survivor
        with self.open_expected(cand.rel, "the file") as hc:
            if stat_signature(hc.st) != cand.signature():
                raise Changed("it changed since the scan")
            if hc.st.st_nlink != 1:
                raise Changed("it gained another name")
            with self.open_expected(surv.rel, "the surviving copy") as hs:
                if stat_signature(hs.st) != surv.signature():
                    raise Changed("the surviving copy changed since the scan")
                if (hc.st.st_dev, hc.st.st_ino) == (hs.st.st_dev, hs.st.st_ino):
                    raise Unsafe("the surviving copy is the same file")
                self.hooks.before_compare(item)
                digest = compare_and_hash(hc.fd, hs.fd, cand.size)
                self.hooks.after_compare(item)
                if digest is None:
                    raise Differs("its bytes differ from the surviving copy")
                if digest != cand.sha256:
                    raise Changed("its checksum no longer matches the scan")
                if stat_signature(os.fstat(hc.fd)) != cand.signature() or stat_signature(os.fstat(hs.fd)) != surv.signature():
                    raise Changed("a file changed while the two were compared")
                yield hc, hs

    def open_expected(self, rel: str, what: str) -> Handle:
        try:
            return open_regular(self.root, rel)
        except FileNotFoundError:
            raise Changed(f"{what} is gone") from None

    def plan(self) -> None:
        planned: List[Deletion] = []
        for group in self.groups:
            planned += self.decide(group)
        self.hooks.after_scan(self)
        verified: List[Deletion] = []
        for item in sorted(planned, key=lambda d: d.entry.rel):
            try:
                with self.verified_pair(item):
                    pass
            except (OSError, Unsafe, Changed, Differs) as exc:
                self.skip(item.entry.rel, "not-verified", str(exc), item.entry.size)
                self.accounting["not_verified"] = self.accounting.get("not_verified", 0) + item.entry.size
                continue
            verified.append(item)
        self.deletions = verified
        self.assert_safe()
        self.hooks.after_plan(self)

    def assert_safe(self) -> None:
        doomed = {item.entry.rel for item in self.deletions}
        for item in self.deletions:
            survivor = item.survivor.rel
            if survivor in doomed or item.entry.sha256 != item.survivor.sha256 or item.entry.size != item.survivor.size:
                raise Refusal(f"refused: internal check failed for {item.entry.rel}")
            if item.entry.rel in self.known and not (self.rule_for(item.entry.rel) is None):
                raise Refusal(f"refused: internal check found a protected file in the plan: {item.entry.rel}")

    def plan_id(self) -> str:
        rows = sorted([d.entry.rel, d.entry.size, d.entry.sha256, d.survivor.rel] for d in self.deletions)
        return hashlib.sha256(json.dumps(rows, separators=(",", ":"), ensure_ascii=True).encode("ascii")).hexdigest()[:16]

    def summary(self) -> Dict:
        by_class: Dict[str, Dict[str, int]] = {}
        for item in self.deletions:
            row = by_class.setdefault(item.survivor_class, {"files": 0, "bytes": 0})
            row["files"] += 1
            row["bytes"] += item.entry.size
        proposed = sum(d.entry.size for d in self.deletions)
        skipped: Dict[str, Dict] = {}
        for item in self.skipped:
            label = f"protected:{item.detail}" if item.reason == "protected" else item.reason
            row = skipped.setdefault(label, {"files": 0, "bytes": 0})
            row["files"] += 1
            row["bytes"] += item.size
        unique = [g for g in self.groups if not g.outside and len(g.cands) + len(g.kept) == 1]
        listed_only = [g for g in self.groups if not g.outside]
        accounting = dict(self.accounting)
        accounting.setdefault("not_verified", 0)
        accounting["proposed"] = proposed
        return {
            "inventories": {"files": self.inventories, "listed": len(self.listed) + self.repeated, "repeated": self.repeated,
                            "readable": len(self.candidates) + len(self.kept)},
            "content": {"distinct": len(self.groups), "alone": len(unique), "alone_bytes": sum(g.size for g in unique),
                        "listed_only": len(listed_only), "listed_only_bytes": sum(g.size for g in listed_only),
                        "inventory_bytes": sum(e.size for e in self.candidates + self.kept)},
            "plan": {"id": self.plan_id(), "deletions": len(self.deletions), "bytes": proposed,
                     "allocated": sum(d.entry.blocks * 512 for d in self.deletions),
                     "survivors": by_class, "groups": len({(d.entry.size, d.entry.sha256) for d in self.deletions})},
            "accounting": accounting,
            "skipped": skipped,
            "films": {"count": self.films["count"], "ok": self.films["ok"], "problems": self.films["problems"]},
            "protections": [{"name": r.name, "why": r.why, "prefixes": r.prefixes, "evidence": r.evidence,
                             "files": self.hits[(r.name, r.prefixes[0] if r.prefixes else "")]} for r in self.rules],
            "protected_files": dict(Counter(e.rule for e in self.kept)),
            "safety": {"open_files": self.open_scan, "symlinks": self.walk["symlinks"], "other_filesystems": self.walk["other_filesystems"],
                       "walked_files": self.walk["files"], "same_size_files": self.walk["same_size"],
                       "documents_scanned": self.scanned_files, "references_ignored": self.ignored_references},
        }

    def describe(self, item: Deletion) -> Dict:
        entry, survivor = item.entry, item.survivor
        return {
            "path": entry.rel, "size": entry.size, "sha256": entry.sha256, "allocated": entry.blocks * 512,
            "mode": entry.mode, "mode_octal": format(entry.mode & 0o7777, "04o"), "uid": entry.uid, "gid": entry.gid, "mtime_ns": entry.mtime_ns, "inode": entry.ino,
            "survivor": {"path": survivor.rel, "class": item.survivor_class, "size": survivor.size,
                         "sha256": survivor.sha256, "inode": survivor.ino},
            "alternates": [{"path": path, "class": cls} for path, cls in item.alternates],
        }

    def manifest(self, kind: str, chosen: List[Deletion]) -> Dict:
        summary = self.summary()
        return {
            "format": FORMAT, "kind": kind, "created": utc_stamp(), "root": self.root, "plan_id": summary["plan"]["id"],
            "tool": {"name": "remove_duplicate_media", "python": sys.version.split()[0]},
            "policy": {"min_size": self.min_size, "min_age_seconds": self.min_age, "inventories": self.inventories,
                       "trust": self.trusted, "protect": self.globs, "limit": self.args.limit},
            "protections": summary["protections"], "films": {"count": self.films["count"], "ok": self.films["ok"],
                                                             "items": self.films["films"]},
            "totals": {"deletions": len(chosen), "bytes": sum(d.entry.size for d in chosen),
                       "allocated": sum(d.entry.blocks * 512 for d in chosen)},
            "deletions": [self.describe(item) for item in chosen],
            "skipped": [{"path": s.rel, "reason": s.reason, "detail": s.detail} for s in sorted(self.skipped, key=lambda s: s.rel)],
        }

    def report(self, mode: str) -> Dict:
        report = self.summary()
        report.update({"tool": "remove_duplicate_media", "mode": mode, "root": self.root, "time": utc_stamp(),
                       "manifest": self.manifest_path or None})
        return report

    def free_bytes(self) -> int:
        info = os.statvfs(self.root)
        return info.f_bavail * info.f_frsize

    def remove(self, item: Deletion, journal: Journal) -> None:
        cand = item.entry
        journal.write({"event": "intent", "path": cand.rel, "survivor": item.survivor.rel}, durable=True)
        with self.verified_pair(item) as (handle, _survivor):
            self.hooks.after_verify(item)
            with Parent(self.root, cand.rel) as (folder, name):
                try:
                    now = os.stat(name, dir_fd=folder, follow_symlinks=False)
                    current = lstat_safe(self.root, item.survivor.rel)
                except FileNotFoundError:
                    raise Changed("the file or its surviving copy is gone") from None
                if (now.st_dev, now.st_ino) != (cand.dev, cand.ino) or now.st_nlink != 1:
                    raise Changed("the name now points at something else")
                if stat_signature(current) != item.survivor.signature():
                    raise Changed("the surviving copy changed")
                self.hooks.before_unlink(item)
                os.unlink(name, dir_fd=folder)
                try:
                    self.hooks.after_unlink(item)
                    wrong = stat_signature(lstat_safe(self.root, item.survivor.rel)) != item.survivor.signature()
                except (OSError, Unsafe):
                    wrong = True
                if wrong:
                    meta = {"size": cand.size, "sha256": cand.sha256, "mode": cand.mode, "uid": cand.uid,
                            "gid": cand.gid, "mtime_ns": cand.mtime_ns}
                    try:
                        create_copy(handle.fd, folder, name, meta)
                        rebuilt = "the deleted file was recreated from the open copy"
                    except (OSError, Changed) as exc:
                        rebuilt = f"the deleted file could NOT be recreated ({exc}); restore it from the manifest"
                    raise Alarm(f"the surviving copy of {cand.rel} changed right after the deletion; {rebuilt}")

    def apply(self, plan_id: str) -> Tuple[int, Dict]:
        films = self.check_films()
        if not films["ok"] or films["films"] != self.films["films"]:
            raise Refusal("refused: the finished films do not all match their cards: " + "; ".join(films["problems"] or ["they changed during the scan"]))
        chosen = sorted(self.deletions, key=lambda d: (d.entry.size, d.entry.rel))
        if self.args.limit:
            chosen = chosen[:self.args.limit]
        result: Dict = {"deleted": 0, "bytes": 0, "allocated": 0, "skipped": Counter(), "errors": [], "interrupted": False,
                        "manifest": self.manifest_path, "journal": self.journal_path, "free_before": self.free_bytes()}
        if not chosen:
            result["free_after"] = result["free_before"]
            result["skipped"] = {}
            return EXIT_OK, result
        write_new_file(self.manifest_path, json.dumps(self.manifest("applied", chosen), indent=1, sort_keys=True, ensure_ascii=True) + "\n")
        journal = Journal(self.journal_path)
        journal.write({"event": "start", "plan": plan_id, "manifest": self.manifest_path, "planned": len(chosen)}, durable=True)
        stop = StopFlag()
        stop.hold()
        try:
            for item in chosen:
                if stop.requested:
                    result["interrupted"] = True
                    break
                cand = item.entry
                try:
                    self.remove(item, journal)
                except Alarm as exc:
                    result["errors"].append(str(exc))
                    journal.write({"event": "alarm", "path": cand.rel, "message": str(exc)}, durable=True)
                    break
                except (Changed, Differs, Unsafe) as exc:
                    reason = "gone" if "is gone" in str(exc) else "changed" if isinstance(exc, Changed) else "not-verified"
                    result["skipped"][reason] += 1
                    journal.write({"event": "skipped", "path": cand.rel, "reason": reason, "detail": str(exc)}, durable=True)
                except OSError as exc:
                    result["errors"].append(f"{cand.rel}: {exc.strerror or exc}")
                    journal.write({"event": "error", "path": cand.rel, "message": str(exc)}, durable=True)
                else:
                    result["deleted"] += 1
                    result["bytes"] += cand.size
                    result["allocated"] += cand.blocks * 512
                    journal.write({"event": "deleted", "path": cand.rel, "sha256": cand.sha256, "survivor": item.survivor.rel}, durable=True)
        finally:
            stop.release()
            after = self.check_films()
            result["films_after"] = {"count": after["count"], "ok": after["ok"] and after["films"] == self.films["films"],
                                     "problems": after["problems"]}
            if not result["films_after"]["ok"]:
                result["errors"].append("the finished films changed or no longer match their cards")
            result["free_after"] = self.free_bytes()
            result["skipped"] = dict(result["skipped"])
            journal.write({"event": "finish", "deleted": result["deleted"], "skipped": result["skipped"],
                           "errors": len(result["errors"]), "interrupted": result["interrupted"]}, durable=True)
            journal.close()
        code = EXIT_INTERRUPTED if result["interrupted"] else EXIT_FAILED if result["errors"] else EXIT_OK
        return code, result


def journal_name(manifest: str) -> str:
    suffix = ".manifest.json"
    return manifest[:-len(suffix)] + ".journal.jsonl" if manifest.endswith(suffix) else manifest + ".journal.jsonl"


def load_manifest(path: str) -> Dict:
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        raise EnvironmentProblem(f"cannot read the manifest {path}: {exc}") from exc
    if not isinstance(data, dict) or data.get("format") != FORMAT or not isinstance(data.get("deletions"), list):
        raise EnvironmentProblem(f"{path} is not a manifest from this tool")
    return data


def read_journal(path: str) -> Optional[Dict[str, str]]:
    states: Dict[str, str] = {}
    try:
        with open(path, encoding="ascii", errors="replace") as handle:
            lines = handle.read().splitlines()
    except OSError:
        return None
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("path") and event.get("event") in ("intent", "deleted", "skipped", "error", "alarm"):
            states[event["path"]] = event["event"]
    return states


def verified_source(root: str, rel: str, size: int, sha256: str) -> Optional[Handle]:
    try:
        handle = open_regular(root, rel)
    except (OSError, Unsafe):
        return None
    try:
        if handle.st.st_size == size and sha256_of(handle.fd) == (sha256, size):
            return handle
    except OSError:
        pass
    os.close(handle.fd)
    return None


def run_verify(args: argparse.Namespace) -> int:
    manifest = load_manifest(args.verify)
    root = os.path.realpath(args.root)
    counts: Counter = Counter()
    problems: List[Dict] = []
    for row in manifest["deletions"]:
        source = row["survivor"]
        handle = verified_source(root, source["path"], source["size"], source["sha256"])
        if handle:
            os.close(handle.fd)
            counts["survivors_ok"] += 1
        else:
            counts["survivors_bad"] += 1
            problems.append({"path": row["path"], "problem": f"the survivor {source['path']} is missing or differs"})
        counts["gone" if not os.path.lexists(os.path.join(root, row["path"])) else "present"] += 1
    films = Remover(args).check_films()
    recorded = manifest.get("films", {}).get("items", [])
    if recorded and recorded != films["films"]:
        problems.append({"path": FILMS_DIR, "problem": "the finished films differ from the manifest"})
    if not films["ok"]:
        problems.append({"path": FILMS_DIR, "problem": "; ".join(films["problems"])})
    result = {"manifest": args.verify, "entries": len(manifest["deletions"]), "counts": dict(counts), "films_ok": films["ok"], "problems": problems}
    lines = [f"checked {result['entries']:,} entries in {args.verify}",
             f"  survivors intact {counts['survivors_ok']:,}, damaged or missing {counts['survivors_bad']:,}",
             f"  files now gone {counts['gone']:,}, still present {counts['present']:,}",
             f"  finished films {'match their cards' if films['ok'] else 'DO NOT match'}"]
    lines += [f"  {item['path']}: {item['problem']}" for item in problems[:20]]
    return finish(args, lines, result, EXIT_FAILED if problems else EXIT_OK, "fail" if problems else "ok",
                  f"mode=verify entries={result['entries']} problems={len(problems)}")


def run_restore(args: argparse.Namespace) -> int:
    manifest = load_manifest(args.restore)
    if manifest.get("kind") != "applied":
        raise Refusal("refused: this manifest is only a proposal; nothing was deleted under it")
    root = os.path.realpath(args.root)
    states = read_journal(journal_name(args.restore))
    counts: Counter = Counter()
    problems: List[str] = []
    for row in manifest["deletions"]:
        rel = row["path"]
        if states is not None and states.get(rel) not in ("deleted", "intent"):
            counts["never deleted"] += 1
            continue
        if os.path.lexists(os.path.join(root, rel)):
            handle = verified_source(root, rel, row["size"], row["sha256"])
            if handle:
                os.close(handle.fd)
                counts["already present"] += 1
            else:
                counts["conflict"] += 1
                problems.append(f"{rel}: a different file is in the way, left alone")
            continue
        source = None
        for candidate in [row["survivor"]] + [dict(a, size=row["size"], sha256=row["sha256"]) for a in row["alternates"]]:
            source = verified_source(root, candidate["path"], row["size"], row["sha256"])
            if source:
                break
        if not source:
            counts["no source"] += 1
            problems.append(f"{rel}: no verified copy is left to restore it from")
            continue
        if not args.apply:
            os.close(source.fd)
            counts["restorable"] += 1
            continue
        try:
            with Parent(root, rel) as (folder, name):
                create_copy(source.fd, folder, name, {"size": row["size"], "sha256": row["sha256"], "mode": row["mode"],
                                                     "uid": row["uid"], "gid": row["gid"], "mtime_ns": row["mtime_ns"]})
            counts["restored"] += 1
        except (OSError, Unsafe, Changed) as exc:
            counts["failed"] += 1
            problems.append(f"{rel}: {exc}")
        finally:
            os.close(source.fd)
    result = {"manifest": args.restore, "counts": dict(counts), "problems": problems, "applied": bool(args.apply)}
    head = "restored" if args.apply else "RESTORE DRY RUN, nothing was written"
    lines = [f"{head}: " + (", ".join(f"{name} {value:,}" for name, value in sorted(counts.items())) or "nothing to do")]
    lines += [f"  {text}" for text in problems[:20]]
    bad = counts["failed"] or counts["conflict"] or counts["no source"]
    return finish(args, lines, result, EXIT_FAILED if bad else EXIT_OK, "fail" if bad else "ok",
                  f"mode={'restore' if args.apply else 'restore-dry-run'} restored={counts['restored']} problems={len(problems)}")


def plural(count: int, word: str) -> str:
    return f"{count:,} {word}" + ("" if count == 1 else "s")


def render(report: Dict, result: Optional[Dict]) -> List[str]:
    plan, content, acct = report["plan"], report["content"], report["accounting"]
    lines = []
    if report["mode"] == "apply":
        lines.append("Duplicate media removal: APPLIED")
    else:
        lines.append("Duplicate media removal: DRY RUN, nothing was deleted")
    inv = report["inventories"]
    lines.append(f"  lists            {inv['listed']:,} files named, {inv['readable']:,} readable and checked, {gb(content['inventory_bytes'])}")
    lines.append(f"  distinct files   {content['distinct']:,} different files; {content['listed_only']:,} have no copy outside the lists ({gb(content['listed_only_bytes'])}), "
                 f"{content['alone']:,} of those have no duplicate at all; one copy of every one always stays")
    lines.append(f"  ceiling          {gb(acct.get('ceiling', 0))} if every copy elsewhere counted and nothing were protected; a ceiling, not a target")
    lines.append(f"  proposed         {plural(plan['deletions'], 'file')}, {gb(plan['bytes'])}, freeing {gb(plan['allocated'])} of disk, in {plural(plan['groups'], 'group')}")
    for cls, row in sorted(plan["survivors"].items(), key=lambda pair: -pair[1]["bytes"]):
        lines.append(f"    survivor       {row['files']:,} files ({gb(row['bytes'])}) rely on {CLASS_WORDS[cls]}")
    if acct.get("held_back"):
        lines.append(f"  held back        {gb(acct['held_back'])}: the only other copy is in a test or work folder, so one list copy stays")
    if acct.get("protected_kept"):
        lines.append(f"  protected        {gb(acct['protected_kept'])} of redundant copies stay because a rule protects them")
    if acct.get("not_verified"):
        lines.append(f"  not verified     {gb(acct['not_verified'])} did not match its survivor byte for byte and stays")
    if acct.get("unexplained"):
        lines.append(f"  unexplained      {gb(acct['unexplained'])}")
    for item in report["protections"]:
        if item["files"] and item["name"] in ("required-path", "latest-episode"):
            lines.append(f"  protected path   {item['prefixes'][0]}: {plural(item['files'], 'listed file')} kept ({item['why']})")
    if report["protected_files"]:
        lines.append("  protected files  " + ", ".join(f"{count:,} by {name}" for name, count in sorted(report["protected_files"].items())))
    for label, row in sorted(report["skipped"].items()):
        word = label.split(":")[0]
        extra = f" ({label.split(':')[1]})" if ":" in label else ""
        lines.append(f"  skipped          {row['files']:,} {REASON_WORDS.get(word, word)}{extra}, {gb(row['bytes'])}")
    films = report["films"]
    lines.append(f"  finished films   {films['count']} found, " + ("all match their cards" if films["ok"] else "PROBLEM: " + "; ".join(films["problems"])))
    safety = report["safety"]
    opened = safety["open_files"]
    if opened.get("available"):
        lines.append(f"  open files       checked {opened['processes']} programs" + (f", {opened['unreadable']} could not be inspected" if opened["unreadable"] else ""))
    else:
        lines.append("  open files       could not be checked here")
    lines.append(f"  plan id          {plan['id']}")
    if report.get("manifest") and os.path.exists(report["manifest"]):
        lines.append(f"  manifest         {report['manifest']}")
    if result:
        lines.append(f"  deleted          {result['deleted']:,} files, {gb(result['bytes'])}; free space {gb(result['free_before'])} -> {gb(result['free_after'])}")
        if result["skipped"]:
            lines.append("  skipped          " + ", ".join(f"{name} {count}" for name, count in sorted(result["skipped"].items())))
        if "films_after" in result:
            lines.append("  films afterwards " + ("unchanged and matching" if result["films_after"]["ok"] else "PROBLEM"))
        if result["interrupted"]:
            lines.append("  interrupted      stopped after the file in progress")
        lines += [f"  ERROR            {text}" for text in result["errors"][:10]]
    elif report["mode"] == "dry-run" and plan["deletions"]:
        lines.append(f"  to delete        remove_duplicate_media.py --apply --expect-plan-id {plan['id']}   (try --limit 5 first)")
    return lines


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="remove_duplicate_media.py", description=__doc__, allow_abbrev=False,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--inventory", action="append", metavar="FILE")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--expect-plan-id", metavar="ID")
    ap.add_argument("--manifest", metavar="FILE")
    ap.add_argument("--no-manifest", action="store_true")
    ap.add_argument("--report", metavar="FILE")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--limit", type=int, default=0, metavar="N")
    ap.add_argument("--min-size", type=int, default=4096, metavar="BYTES")
    ap.add_argument("--min-age", type=float, default=3600.0, metavar="SECS")
    ap.add_argument("--protect", action="append", metavar="GLOB")
    ap.add_argument("--trust", action="append", metavar="PREFIX")
    ap.add_argument("--restore", metavar="MANIFEST")
    ap.add_argument("--verify", metavar="MANIFEST")
    return ap


def finish(args: argparse.Namespace, lines: List[str], payload: Dict, code: int, verdict: str, fields: str) -> int:
    if args.json:
        print(json.dumps(payload, indent=1, sort_keys=True, ensure_ascii=True))
    else:
        print("\n".join(lines))
        print(f"RESULT {verdict} cmd=remove_duplicate_media {fields}")
    return code


def run(args: argparse.Namespace, hooks: Optional[Hooks]) -> int:
    if args.verify and args.restore:
        raise EnvironmentProblem("use --verify or --restore, not both")
    if args.verify:
        return run_verify(args)
    if args.restore:
        return run_restore(args)
    if args.min_size < 1 or args.limit < 0 or args.min_age < 0:
        raise EnvironmentProblem("--min-size must be at least 1 and --limit and --min-age cannot be negative")
    mode = "apply" if args.apply else "dry-run"
    if args.apply and not args.expect_plan_id:
        raise Refusal("refused: --apply needs --expect-plan-id from a dry run you have reviewed")
    if args.apply and args.no_manifest:
        raise Refusal("refused: --apply always records a manifest; --no-manifest is for dry runs")
    remover = Remover(args, hooks)
    try:
        remover.check_outputs(mode)
        remover.lock()
        remover.load()
        remover.scan()
        remover.plan()
        report = remover.report(mode)
        plan_id = report["plan"]["id"]
        result = None
        code = EXIT_OK
        if args.apply:
            if args.expect_plan_id != plan_id:
                raise Refusal(f"refused: the plan is {plan_id} but --expect-plan-id says {args.expect_plan_id}; run a dry run again and review it")
            code, result = remover.apply(plan_id)
            report["apply"] = result
        elif remover.manifest_path:
            write_new_file(remover.manifest_path, json.dumps(remover.manifest("proposed", remover.deletions), indent=1, sort_keys=True, ensure_ascii=True) + "\n")
    finally:
        remover.unlock()
    if args.report:
        try:
            write_new_file(args.report, json.dumps(report, indent=1, sort_keys=True, ensure_ascii=True) + "\n")
        except OSError as exc:
            raise EnvironmentProblem(f"cannot write the report {args.report}: {exc.strerror}") from exc
    verdict = {EXIT_OK: "ok", EXIT_FAILED: "fail"}.get(code, "interrupted")
    fields = f"mode={mode} plan={plan_id} deletions={report['plan']['deletions']} bytes={report['plan']['bytes']}"
    if result:
        fields += f" deleted={result['deleted']} skipped={sum(result['skipped'].values())} errors={len(result['errors'])}"
    return finish(args, render(report, result), report, code, verdict, fields)


def stop_with(args: argparse.Namespace, verdict: str, message: str, code: int) -> int:
    mode = "apply" if args.apply else "dry-run"
    if args.json:
        print(json.dumps({"tool": "remove_duplicate_media", "result": verdict, "message": message}, indent=1, sort_keys=True, ensure_ascii=True))
    else:
        print(message)
        print(f"RESULT {verdict} cmd=remove_duplicate_media mode={mode}")
    return code


def main(argv=None, hooks: Optional[Hooks] = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    args = parser().parse_args(argv)
    try:
        return run(args, hooks)
    except Refusal as exc:
        return stop_with(args, "refused", str(exc), EXIT_REFUSED)
    except EnvironmentProblem as exc:
        return stop_with(args, "error", f"error: {exc}", EXIT_ENVIRONMENT)
    except KeyboardInterrupt:
        return stop_with(args, "interrupted", "interrupted while reading; no file was changed", EXIT_INTERRUPTED)


if __name__ == "__main__":
    sys.exit(main())
