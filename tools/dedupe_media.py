#!/usr/bin/env python3
"""Share the disk blocks of duplicate archived media without changing any file.

  dedupe_media.py [--root DIR] [--inventory FILE]... [--apply] [options]
  dedupe_media.py --verify MANIFEST [--root DIR]

Only files named in the inventories are ever candidates: by default
archive/corner/optional-delete-wav.txt and optional-delete-mp4.txt, one path
relative to --root per line. Each candidate is compared with every other regular
file under --root, except .git folders, by SHA-256 and then byte for byte.

Copies that match are made to share one set of disk blocks with the kernel call
FIDEDUPERANGE. The kernel compares the data itself while both files are locked and
shares nothing that differs, so a bug here cannot change what a file contains. Names,
paths, contents, times, owners and modes stay as they are. Every file stays
independent: the first write to a copy gives that copy new blocks of its own.

Nothing changes without --apply. The filesystem check in a dry run writes two
unnamed temporary files of 4 MiB that never get a directory entry and vanish when
closed. --no-probe skips even that.

The tool never deletes, renames, truncates, hard links, symlinks or copies a file.
When the filesystem cannot share blocks, as on ext4 or tmpfs, --apply stops and says
why. It does not fall back to anything else.

  --apply           act on the plan; needs a filesystem that passes the probe
  --manifest FILE   record SHA-256 and attributes before acting (default
                    archive/moves/dedupe-TIME.manifest.json); the run log is FILE.log.jsonl
  --report FILE     write the full dry-run or run report as JSON, never overwriting
  --json            print the report as JSON instead of text
  --expect-plan-id  refuse to apply unless the plan matches the one a dry run printed
  --limit N         act on only the N smallest planned files, for a first trial
  --min-size BYTES  leave files smaller than this alone (default 4096)
  --min-age SECS    leave files modified more recently than this alone (default 60)
  --probe-only      check the filesystem and stop
  --no-probe        dry run without the temporary probe files
  --verify FILE     recheck every file in a manifest against its recorded checksum

A second run finds the copies already sharing blocks and does nothing. An interrupt
stops after the file in progress; every request to the kernel is atomic, so stopping
at any moment leaves each file complete and unchanged.

The folder for the manifest must already exist and no record or report file is ever
overwritten; both are checked before anything is read. Typical use:

  dedupe_media.py                                         dry run, writes nothing
  dedupe_media.py --apply --expect-plan-id ID --limit 5   first trial on the 5 smallest files
  dedupe_media.py --apply --expect-plan-id ID             the whole plan
  dedupe_media.py --verify archive/moves/dedupe-TIME.manifest.json

Exit status: 0 ok, 1 failed verification or errors, 2 usage, 3 refused, 4 environment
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
import struct
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

DEFAULT_INVENTORIES = (
    "archive/corner/optional-delete-wav.txt",
    "archive/corner/optional-delete-mp4.txt",
)
CHUNK = 1 << 20
STEP = 16 << 20
PROBE_BYTES = 4 << 20
FIDEDUPERANGE = 0xC0189436
FS_IOC_FIEMAP = 0xC020660B
DEDUPE_HEADER = struct.Struct("=QQHHI")
DEDUPE_INFO = struct.Struct("=qQQiI")
FIEMAP_HEADER = struct.Struct("=QQIIII")
FIEMAP_EXTENT = struct.Struct("=QQQ16xI12x")
FIEMAP_BATCH = 256
FIEMAP_FLAG_SYNC = 0x1
EXTENT_LAST = 0x1
EXTENT_UNKNOWN = 0x2
EXTENT_DELALLOC = 0x4
EXTENT_NOT_ALIGNED = 0x100
EXTENT_INLINE = 0x200
EXTENT_TAIL = 0x400
EXTENT_SHARED = 0x2000
UNMAPPED = EXTENT_UNKNOWN | EXTENT_DELALLOC | EXTENT_NOT_ALIGNED | EXTENT_INLINE | EXTENT_TAIL
NOT_SUPPORTED = (errno.EOPNOTSUPP, errno.ENOTTY, errno.ENOSYS)
NOT_ACCEPTED = NOT_SUPPORTED + (errno.EINVAL, errno.EPERM, errno.EXDEV)
SKIPPABLE = (errno.EINVAL, errno.EXDEV, errno.EPERM, errno.EACCES, errno.EBUSY, errno.ETXTBSY)
SUPPORTED_FILESYSTEMS = "btrfs or XFS with reflink=1"

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_REFUSED = 3
EXIT_ENVIRONMENT = 4
EXIT_INTERRUPTED = 130


class Refusal(Exception):
    pass


class Unsupported(Refusal):
    def __init__(self, message: str, code: Optional[int] = None):
        super().__init__(message)
        self.code = code


class EnvironmentProblem(Exception):
    pass


class Differs(Exception):
    pass


class Unsafe(Exception):
    pass


class Changed(Exception):
    pass


def errname(code: Optional[int]) -> str:
    return errno.errorcode.get(code, str(code)) if code else ""


def gb(size: int) -> str:
    return f"{size / 1e9:.2f} GB"


def amount(size: int) -> str:
    return f"{size:,} bytes ({gb(size)})"


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


@dataclass
class Entry:
    rel: str
    role: str
    inventory: Optional[str] = None
    dev: int = 0
    ino: int = 0
    size: int = 0
    allocated: int = 0
    mtime_ns: int = 0
    ctime_ns: int = 0
    nlink: int = 1
    mode: int = 0
    uid: int = 0
    gid: int = 0
    sha256: Optional[str] = None
    ineligible: Optional[str] = None

    @property
    def key(self) -> Tuple[int, int]:
        return (self.dev, self.ino)

    def signature(self) -> Tuple[int, int, int, int]:
        return (self.dev, self.ino, self.size, self.mtime_ns)

    @classmethod
    def from_stat(cls, rel: str, role: str, info: os.stat_result, inventory: Optional[str] = None) -> "Entry":
        return cls(rel, role, inventory, info.st_dev, info.st_ino, info.st_size, info.st_blocks * 512,
                   info.st_mtime_ns, info.st_ctime_ns, info.st_nlink, info.st_mode, info.st_uid, info.st_gid)


@dataclass
class Skip:
    rel: str
    reason: str
    detail: str = ""
    phase: str = "inventory"


@dataclass
class Group:
    size: int
    sha256: str
    candidates: List[Entry]
    references: List[Entry]
    keeper: Optional[Entry] = None


@dataclass
class Action:
    target: Entry
    keeper: Entry
    state: str = "unknown"


@dataclass
class Outcome:
    status: str
    detail: str = ""
    shared_bytes: int = 0


@dataclass
class Probe:
    state: str
    detail: str
    code: str = ""


@dataclass
class Extent:
    logical: int
    physical: int
    length: int
    flags: int


def stat_signature(info: os.stat_result) -> Tuple[int, int, int, int]:
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)


def attribute_signature(info: os.stat_result) -> Tuple[int, ...]:
    return (info.st_ino, info.st_size, info.st_mtime_ns, info.st_mode, info.st_uid, info.st_gid, info.st_nlink)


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
            raise Unsafe("it is not a regular file")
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


def sha256_of(fd: int) -> Tuple[str, int]:
    digest = hashlib.sha256()
    offset = 0
    while True:
        piece = os.pread(fd, CHUNK, offset)
        if not piece:
            break
        digest.update(piece)
        offset += len(piece)
    return digest.hexdigest(), offset


def same_bytes(fd_a: int, fd_b: int, size: int) -> bool:
    offset = 0
    while offset < size:
        want = min(CHUNK, size - offset)
        left = read_exact(fd_a, offset, want)
        right = read_exact(fd_b, offset, want)
        if len(left) != want or left != right:
            return False
        offset += want
    return not os.pread(fd_a, 1, size) and not os.pread(fd_b, 1, size)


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


def path_problem(rel: str, protected: set) -> Optional[Tuple[str, str]]:
    if "\0" in rel:
        return "invalid-path", "the path holds a NUL byte"
    if rel.startswith("/"):
        return "outside-root", "the path is absolute"
    parts = rel.split("/")
    if ".." in parts:
        return "outside-root", "the path climbs out with .."
    if "" in parts or "." in parts:
        return "invalid-path", "the path is not a plain relative path"
    if ".git" in parts:
        return "protected", "the path is inside .git"
    if rel in protected:
        return "protected", "the path is an inventory"
    return None


def unescape_mount(text: str) -> str:
    return re.sub(r"\\([0-7]{3})", lambda match: chr(int(match.group(1), 8)), text)


def describe_filesystem(path: str) -> Dict[str, str]:
    info = {"type": "unknown", "source": "", "mount_point": "", "mount_root": "", "device": "", "kernel": os.uname().release}
    try:
        device = os.stat(path).st_dev
        real = os.path.realpath(path)
        with open("/proc/self/mountinfo", encoding="utf-8", errors="replace") as handle:
            lines = handle.read().splitlines()
    except OSError:
        return info
    wanted = f"{os.major(device)}:{os.minor(device)}"
    best = None
    for line in lines:
        left, _, right = line.partition(" - ")
        fields = left.split(" ")
        rest = right.split(" ")
        if len(fields) < 6 or len(rest) < 2:
            continue
        mount_point = unescape_mount(fields[4])
        under = real == mount_point or real.startswith(mount_point.rstrip("/") + "/")
        if fields[2] == wanted and under and (best is None or len(mount_point) >= len(best["mount_point"])):
            best = {"type": rest[0], "source": unescape_mount(rest[1]), "mount_point": mount_point,
                    "mount_root": unescape_mount(fields[3]), "device": fields[2], "kernel": info["kernel"]}
    return best or info


def fiemap(fd: int) -> List[Extent]:
    found: List[Extent] = []
    start = 0
    flags = FIEMAP_FLAG_SYNC
    while True:
        request = bytearray(FIEMAP_HEADER.size + FIEMAP_BATCH * FIEMAP_EXTENT.size)
        FIEMAP_HEADER.pack_into(request, 0, start, 0xFFFFFFFFFFFFFFFF - start, flags, 0, FIEMAP_BATCH, 0)
        fcntl.ioctl(fd, FS_IOC_FIEMAP, request, True)
        mapped = FIEMAP_HEADER.unpack_from(request, 0)[3]
        last = False
        for index in range(mapped):
            logical, physical, length, extent_flags = FIEMAP_EXTENT.unpack_from(
                request, FIEMAP_HEADER.size + index * FIEMAP_EXTENT.size)
            found.append(Extent(logical, physical, length, extent_flags))
            last = bool(extent_flags & EXTENT_LAST)
        if mapped == 0 or last:
            return found
        start = found[-1].logical + found[-1].length
        flags = 0


def merged_runs(extents: List[Extent]) -> List[Tuple[int, int, int]]:
    runs: List[List[int]] = []
    for extent in sorted(extents, key=lambda item: item.logical):
        if runs and runs[-1][0] + runs[-1][2] == extent.logical and runs[-1][1] + runs[-1][2] == extent.physical:
            runs[-1][2] += extent.length
        else:
            runs.append([extent.logical, extent.physical, extent.length])
    return [(logical, physical, length) for logical, physical, length in runs]


def physical_ranges(extents: List[Extent]) -> List[Tuple[int, int]]:
    return sorted((item.physical, item.physical + item.length) for item in extents if not item.flags & UNMAPPED)


def physical_union(extent_lists: List[List[Extent]]) -> int:
    ranges = sorted(pair for extents in extent_lists for pair in physical_ranges(extents))
    total = 0
    reach = -1
    for begin, end in ranges:
        begin = max(begin, reach)
        if end > begin:
            total += end - begin
            reach = end
    return total


def sharing_state(keeper: List[Extent], target: List[Extent]) -> str:
    if not keeper or not target:
        return "unknown"
    if any(item.flags & UNMAPPED for item in keeper + target):
        return "unknown"
    if merged_runs(keeper) == merged_runs(target):
        return "shared"
    return "partial" if physical_union([keeper, target]) < physical_union([keeper]) + physical_union([target]) else "private"


class KernelBackend:
    name = "Linux FIDEDUPERANGE"

    def probe(self, directory: str) -> Probe:
        opened = []
        try:
            for _ in range(2):
                opened.append(os.open(directory, os.O_TMPFILE | os.O_RDWR, 0o600))
        except OSError as exc:
            for fd in opened:
                os.close(fd)
            return Probe("unknown", f"cannot make an unnamed temporary file in {directory}: {exc.strerror}", errname(exc.errno))
        try:
            return self.probe_pair(opened[0], opened[1])
        finally:
            for fd in opened:
                os.close(fd)

    def probe_pair(self, first: int, second: int) -> Probe:
        data = os.urandom(PROBE_BYTES)
        try:
            for fd in (first, second):
                view = memoryview(data)
                while view:
                    view = view[os.write(fd, view):]
                os.fsync(fd)
        except OSError as exc:
            return Probe("unknown", f"cannot write the probe files: {exc.strerror}", errname(exc.errno))
        try:
            done = self.dedupe(first, second, 0, PROBE_BYTES)
        except Unsupported as exc:
            return Probe("unsupported", str(exc), errname(exc.code))
        except Differs:
            return Probe("unknown", "the kernel found identical probe files different")
        except OSError as exc:
            state = "unsupported" if exc.errno in NOT_ACCEPTED else "unknown"
            return Probe(state, f"the kernel refused to share the probe files: {errname(exc.errno)}, {exc.strerror}", errname(exc.errno))
        if done != PROBE_BYTES:
            return Probe("unknown", f"the kernel shared only {done:,} of {PROBE_BYTES:,} probe bytes")
        try:
            state = sharing_state(self.extents(first), self.extents(second))
        except OSError as exc:
            return Probe("unknown", f"the kernel shared the probe files but cannot map their extents: {exc.strerror}", errname(exc.errno))
        if state != "shared":
            return Probe("unknown", f"the kernel accepted the request but does not report the probe extents as shared ({state})")
        return Probe("supported", "two 4 MiB probe files shared the same extents")

    def extents(self, fd: int) -> List[Extent]:
        return fiemap(fd)

    def dedupe(self, src_fd: int, dst_fd: int, offset: int, length: int) -> int:
        request = bytearray(DEDUPE_HEADER.pack(offset, length, 1, 0, 0) + DEDUPE_INFO.pack(dst_fd, offset, 0, 0, 0))
        try:
            fcntl.ioctl(src_fd, FIDEDUPERANGE, request, True)
        except OSError as exc:
            raise self.refusal(exc.errno) from exc
        _, _, done, status, _ = DEDUPE_INFO.unpack_from(request, DEDUPE_HEADER.size)
        if status == 0:
            return done
        if status == 1:
            raise Differs()
        raise self.refusal(-status)

    @staticmethod
    def refusal(code: int) -> Exception:
        if code in NOT_SUPPORTED:
            return Unsupported(f"the kernel refused FIDEDUPERANGE: {errname(code)}, {os.strerror(code)}", code)
        return OSError(code, os.strerror(code))


class Journal:
    def __init__(self, path: str):
        self.fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_APPEND | os.O_CLOEXEC, 0o644)

    def write(self, event: Dict, durable: bool = False) -> None:
        line = json.dumps(dict(event, time=utc_stamp()), sort_keys=True, ensure_ascii=True) + "\n"
        os.write(self.fd, line.encode("ascii"))
        if durable:
            os.fsync(self.fd)

    def close(self) -> None:
        os.close(self.fd)


def write_new_file(path: str, text: str) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC, 0o644)
    try:
        view = memoryview(text.encode("utf-8"))
        while view:
            view = view[os.write(fd, view):]
        os.fsync(fd)
    finally:
        os.close(fd)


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


class Deduper:
    def __init__(self, args: argparse.Namespace, backend):
        self.args = args
        self.backend = backend
        self.root = os.path.realpath(args.root)
        self.progress = Progress(not args.json)
        self.inventories: Dict[str, Dict] = {}
        self.candidates: List[Entry] = []
        self.skipped: List[Skip] = []
        self.notes: List[Skip] = []
        self.references: List[Entry] = []
        self.groups: List[Group] = []
        self.actions: List[Action] = []
        self.probes: Dict[int, Probe] = {}
        self.filesystems: Dict[int, Dict[str, str]] = {}
        self.walk = {"files": 0, "bytes": 0, "size_matches": 0, "hashed": 0}
        self.now = time.time()
        self.interrupted = False
        self.manifest_path = args.manifest or os.path.join(self.root, "archive", "moves", f"dedupe-{utc_stamp()}.manifest.json")

    def check_outputs(self) -> None:
        taken = []
        if self.args.report and os.path.lexists(self.args.report):
            taken.append(f"the report file {self.args.report} already exists")
        if self.args.apply:
            for path in (self.manifest_path, self.manifest_path + ".log.jsonl"):
                if os.path.lexists(path):
                    taken.append(f"the record file {path} already exists")
            folder = os.path.dirname(self.manifest_path)
            if not os.path.isdir(folder):
                taken.append(f"the folder {folder} for the manifest does not exist and this tool never makes folders")
        if taken:
            raise EnvironmentProblem("; ".join(taken) + "; nothing was changed and no existing file is ever overwritten")

    def inventory_paths(self) -> List[str]:
        return list(self.args.inventory or DEFAULT_INVENTORIES)

    def load(self) -> None:
        protected = set()
        listed: List[Tuple[str, List[str]]] = []
        for name in self.inventory_paths():
            rel = os.path.relpath(os.path.join(self.root, name), self.root)
            if rel == ".." or rel.startswith("../") or rel == ".":
                raise EnvironmentProblem(f"the inventory {name} is not inside {self.root}")
            protected.add(rel)
            listed.append((rel, read_inventory(os.path.join(self.root, rel))))
        seen = set()
        for inventory, names in listed:
            self.inventories[inventory] = {"path": inventory, "entries": len(names), "bytes": 0}
            for rel in names:
                if rel in seen:
                    self.skipped.append(Skip(rel, "listed-twice", f"already listed before {inventory}"))
                    continue
                seen.add(rel)
                self.add_candidate(inventory, rel, protected)

    def add_candidate(self, inventory: str, rel: str, protected: set) -> None:
        problem = path_problem(rel, protected)
        if problem:
            self.skipped.append(Skip(rel, problem[0], problem[1]))
            return
        try:
            info = lstat_safe(self.root, rel)
        except FileNotFoundError:
            self.skipped.append(Skip(rel, "missing", "the path does not exist"))
            return
        except Unsafe as exc:
            self.skipped.append(Skip(rel, "symlink-in-path", str(exc)))
            return
        except OSError as exc:
            self.skipped.append(Skip(rel, "unreadable", exc.strerror or ""))
            return
        if stat.S_ISLNK(info.st_mode):
            self.skipped.append(Skip(rel, "symlink", "the path is a symlink"))
        elif not stat.S_ISREG(info.st_mode):
            self.skipped.append(Skip(rel, "not-regular", "the path is not a regular file"))
        elif info.st_size == 0:
            self.skipped.append(Skip(rel, "empty", "the file has no content"))
        else:
            entry = Entry.from_stat(rel, "candidate", info, inventory)
            self.inventories[inventory]["bytes"] += entry.size
            if entry.size < self.args.min_size:
                entry.ineligible = "too-small"
            elif entry.nlink > 1:
                entry.ineligible = "hard-linked"
            elif self.now - info.st_mtime < self.args.min_age:
                entry.ineligible = "recently-modified"
            self.candidates.append(entry)

    def probe(self) -> None:
        folders: Dict[int, str] = {}
        for entry in self.candidates:
            folders.setdefault(entry.dev, os.path.join(self.root, os.path.dirname(entry.rel)))
        if not folders:
            folders[os.stat(self.root).st_dev] = self.root
        for dev, folder in folders.items():
            self.filesystems[dev] = describe_filesystem(folder)
            if self.args.no_probe and not self.args.apply:
                self.probes[dev] = Probe("unknown", "not probed because --no-probe was given")
            else:
                self.probes[dev] = self.backend.probe(folder)

    def dedupe_state(self) -> str:
        states = {probe.state for probe in self.probes.values()}
        if states == {"supported"}:
            return "supported"
        return "unsupported" if "unsupported" in states else "unknown"

    def limitation(self) -> List[str]:
        return ["This tool shares blocks with FIDEDUPERANGE and with nothing else. It never falls back to hard links,",
                "symlinks, deleting, renaming or copying, because each of those changes what the files are.",
                f"To go on, put the files on {SUPPORTED_FILESYSTEMS} and run the same command there."]

    def explain_refusal(self) -> str:
        lines = ["refused: this filesystem has not been shown to share disk blocks between files, so nothing was changed."]
        for dev, probe in self.probes.items():
            if probe.state != "supported":
                fs = self.filesystems[dev]
                lines.append(f"  filesystem  {fs['type']} on {fs['source'] or 'an unknown device'} mounted at {fs['mount_point'] or 'an unknown place'}")
                lines.append(f"  probe       {probe.state}: {probe.detail}")
        lines.extend("  " + line for line in self.limitation())
        return "\n".join(lines)

    def note(self, entry: Entry, reason: str, detail: str) -> None:
        target = self.skipped if entry.role == "candidate" else self.notes
        target.append(Skip(entry.rel, reason, detail, "scan"))

    def hash_entries(self, entries: List[Entry], label: str) -> List[Entry]:
        good = []
        total = sum(entry.size for entry in entries)
        done = 0
        for entry in entries:
            try:
                with open_regular(self.root, entry.rel) as handle:
                    if stat_signature(handle.st) != entry.signature():
                        raise Changed("it changed after it was listed")
                    digest, count = sha256_of(handle.fd)
                    after = os.fstat(handle.fd)
                    if count != entry.size or stat_signature(after) != entry.signature():
                        raise Changed("it changed while it was read")
            except (OSError, Unsafe, Changed) as exc:
                self.note(entry, "changed-while-scanning" if isinstance(exc, Changed) else "unreadable", str(exc))
                continue
            entry.sha256 = digest
            good.append(entry)
            done += entry.size
            self.progress.tick(label, done, total)
        return good

    def scan_workspace(self, wanted: set, known: set) -> Dict[int, List[Entry]]:
        found: Dict[int, List[Entry]] = defaultdict(list)
        stack = [self.root]
        prefix = len(self.root) + 1
        while stack:
            folder = stack.pop()
            try:
                with os.scandir(folder) as scan:
                    children = list(scan)
            except OSError as exc:
                self.notes.append(Skip(folder[prefix:] or ".", "unreadable-folder", exc.strerror or "", "scan"))
                continue
            for child in children:
                try:
                    if child.is_symlink():
                        continue
                    if child.is_dir(follow_symlinks=False):
                        if child.name != ".git":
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
                if info.st_size in wanted and rel not in known:
                    found[info.st_size].append(Entry.from_stat(rel, "reference", info))
        return found

    def scan(self) -> None:
        usable = self.hash_entries(sorted(self.candidates, key=lambda item: item.rel), "hashing the inventories")
        self.candidates = usable
        known = {entry.rel for entry in usable} | {skip.rel for skip in self.skipped}
        found = self.scan_workspace({entry.size for entry in usable}, known)
        matches = [entry for size in sorted(found) for entry in sorted(found[size], key=lambda item: item.rel)]
        self.walk["size_matches"] = len(matches)
        hashed = self.hash_entries(matches, "hashing same-size files")
        self.walk["hashed"] = len(hashed)
        self.references = hashed
        table: Dict[Tuple[int, str], Group] = {}
        for entry in usable:
            table.setdefault((entry.size, entry.sha256), Group(entry.size, entry.sha256, [], [])).candidates.append(entry)
        for entry in hashed:
            group = table.get((entry.size, entry.sha256))
            if group:
                group.references.append(entry)
        self.groups = [table[key] for key in sorted(table, key=lambda item: (item[0], item[1]))]
        for group in self.groups:
            self.verify_group(group)

    def verify_group(self, group: Group) -> None:
        refs = sorted(group.references, key=lambda item: item.rel)
        cands = sorted(group.candidates, key=lambda item: (item.ineligible is not None, item.rel))
        keeper = None
        keeper_handle = None
        for member in refs + cands:
            try:
                handle = open_regular(self.root, member.rel)
            except (OSError, Unsafe):
                continue
            if stat_signature(handle.st) != member.signature():
                os.close(handle.fd)
                continue
            keeper, keeper_handle = member, handle
            break
        group.keeper = keeper
        if keeper is None or keeper_handle is None:
            for member in cands:
                self.note(member, "unreadable", "no member of its group could be reopened")
            group.candidates, group.references = [], []
            return
        with keeper_handle:
            good_refs, good_cands = [], []
            for member in refs + cands:
                if member is not keeper and member.key != keeper.key:
                    if not self.matches_keeper(keeper_handle, member):
                        continue
                (good_refs if member.role == "reference" else good_cands).append(member)
        group.references, group.candidates = good_refs, good_cands

    def matches_keeper(self, keeper_handle: Handle, member: Entry) -> bool:
        try:
            with open_regular(self.root, member.rel) as handle:
                equal = same_bytes(keeper_handle.fd, handle.fd, member.size)
                unchanged = stat_signature(os.fstat(handle.fd)) == member.signature()
        except (OSError, Unsafe) as exc:
            self.note(member, "unreadable", str(exc))
            return False
        if not equal:
            self.note(member, "content-differs", "its bytes do not match the group despite an equal SHA-256")
        elif not unchanged:
            self.note(member, "changed-while-scanning", "it changed while it was compared")
        return equal and unchanged

    def build_plan(self) -> None:
        for group in self.groups:
            keeper = group.keeper
            if keeper is None:
                continue
            claimed = {keeper.key}
            for entry in group.candidates:
                if entry is keeper:
                    continue
                if entry.key in claimed:
                    self.skipped.append(Skip(entry.rel, "same-inode", "it is already the same file as the copy that stays", "plan"))
                elif entry.ineligible:
                    self.skipped.append(Skip(entry.rel, entry.ineligible, f"left alone: {entry.ineligible}", "plan"))
                elif entry.dev != keeper.dev:
                    self.skipped.append(Skip(entry.rel, "different-device", "it is on another filesystem than its copy", "plan"))
                else:
                    claimed.add(entry.key)
                    self.actions.append(Action(entry, keeper))
        self.actions.sort(key=lambda item: (item.target.size, item.target.rel))
        if self.dedupe_state() == "unsupported":
            return
        for action in list(self.actions):
            action.state = self.measure_sharing(action)
            if action.state == "shared":
                self.actions.remove(action)
                self.skipped.append(Skip(action.target.rel, "already-shared", "it already shares blocks with its copy", "plan"))

    def measure_sharing(self, action: Action) -> str:
        try:
            with open_regular(self.root, action.keeper.rel) as keeper, open_regular(self.root, action.target.rel) as target:
                return sharing_state(self.backend.extents(keeper.fd), self.backend.extents(target.fd))
        except (OSError, Unsafe):
            return "unknown"

    def plan_id(self) -> str:
        lines = [f"{item.target.rel}\t{item.keeper.rel}\t{item.target.size}\t{item.target.sha256}\n" for item in self.actions]
        return hashlib.sha256("".join(lines).encode("utf-8", "surrogateescape")).hexdigest()[:16]

    def content_summary(self) -> Dict:
        tally = Counter()
        for group in self.groups:
            names = len(group.candidates)
            if not names:
                continue
            inodes = {entry.key for entry in group.candidates}
            tally["distinct"] += 1
            tally["files"] += names
            tally["bytes"] += names * group.size
            if len(group.candidates) + len(group.references) > 1:
                tally["groups"] += 1
            if group.references:
                tally["outside_groups"] += 1
                tally["outside_files"] += names
                tally["outside_bytes"] += names * group.size
                tally["ceiling"] += len(inodes - {entry.key for entry in group.references}) * group.size
                continue
            tally["alone_assets"] += 1
            tally["alone_files"] += names
            tally["alone_bytes"] += group.size
            tally["ceiling"] += (len(inodes) - 1) * group.size
            if names == 1:
                tally["single_files"] += 1
                tally["single_bytes"] += group.size
            else:
                tally["inside_groups"] += 1
                tally["inside_files"] += names - 1
                tally["inside_bytes"] += (names - 1) * group.size
        return {
            "candidate_files": tally["files"],
            "candidate_bytes": tally["bytes"],
            "distinct_contents": tally["distinct"],
            "unique_files": {"files": tally["single_files"], "bytes": tally["single_bytes"]},
            "no_outside_copy": {"assets": tally["alone_assets"], "files": tally["alone_files"], "bytes": tally["alone_bytes"]},
            "with_outside_copy": {"groups": tally["outside_groups"], "files": tally["outside_files"], "bytes": tally["outside_bytes"]},
            "inside_only_duplicates": {"groups": tally["inside_groups"], "extra_files": tally["inside_files"], "bytes": tally["inside_bytes"]},
            "duplicate_groups": tally["groups"],
            "ceiling_bytes": tally["ceiling"],
        }

    def plan_summary(self) -> Dict:
        counts = Counter((skip.phase, skip.reason) for skip in self.skipped)
        return {
            "id": self.plan_id(),
            "actions": len(self.actions),
            "action_bytes": sum(item.target.size for item in self.actions),
            "estimated_recoverable_bytes": sum(item.target.allocated for item in self.actions),
            "skipped": {f"{phase}:{reason}": count for (phase, reason), count in sorted(counts.items())},
        }

    def report(self, mode: str) -> Dict:
        listed = sum(item["entries"] for item in self.inventories.values())
        probe_state = self.dedupe_state()
        first = next(iter(self.probes.values()), Probe("unknown", "no probe"))
        biggest = sorted((group for group in self.groups if len(group.candidates) + len(group.references) > 1),
                         key=lambda group: -group.size * len(group.candidates))[:5]
        return {
            "tool": "dedupe_media",
            "mode": mode,
            "root": self.root,
            "backend": self.backend.name,
            "filesystems": [dict(self.filesystems[dev], device_number=dev) for dev in self.filesystems],
            "dedupe": {"state": probe_state, "detail": first.detail, "code": first.code,
                       "limitation": self.limitation() if probe_state != "supported" else []},
            "inventories": list(self.inventories.values()),
            "listed": listed,
            "usable": len(self.candidates),
            "workspace": dict(self.walk),
            "content": self.content_summary(),
            "plan": self.plan_summary(),
            "largest_groups": [{"size": group.size, "candidates": len(group.candidates), "outside": len(group.references),
                                "keeper": group.keeper.rel if group.keeper else None, "sha256": group.sha256} for group in biggest],
            "skipped": [{"path": skip.rel, "reason": skip.reason, "phase": skip.phase, "detail": skip.detail} for skip in self.skipped],
            "notes": [{"path": skip.rel, "reason": skip.reason, "detail": skip.detail} for skip in self.notes],
            "actions": [{"target": item.target.rel, "keeper": item.keeper.rel, "size": item.target.size,
                         "sha256": item.target.sha256, "sharing": item.state} for item in self.actions],
        }

    def manifest(self, plan_id: str, chosen: List[Action]) -> Dict:
        records = {entry.rel: entry for entry in self.candidates}
        for item in chosen:
            records.setdefault(item.keeper.rel, item.keeper)
        targets = {item.target.rel for item in chosen}
        keepers = {item.keeper.rel for item in chosen}
        files = []
        for rel in sorted(records):
            entry = records[rel]
            role = "target" if rel in targets else "keeper" if rel in keepers else "preserved"
            files.append({"path": rel, "role": role, "size": entry.size, "sha256": entry.sha256, "mtime_ns": entry.mtime_ns,
                          "mode": entry.mode, "uid": entry.uid, "gid": entry.gid, "inode": entry.ino, "nlink": entry.nlink})
        return {"tool": "dedupe_media", "version": 1, "created": utc_stamp(), "root": self.root, "plan_id": plan_id,
                "backend": self.backend.name, "limit": self.args.limit, "files": files,
                "actions": [{"target": item.target.rel, "keeper": item.keeper.rel} for item in chosen]}

    def free_bytes(self) -> int:
        info = os.statvfs(self.root)
        return info.f_bavail * info.f_frsize

    def physical_bytes(self, actions: List[Action]) -> Optional[int]:
        lists = []
        seen = set()
        try:
            for item in actions:
                for entry in (item.keeper, item.target):
                    if entry.rel in seen:
                        continue
                    seen.add(entry.rel)
                    with open_regular(self.root, entry.rel) as handle:
                        lists.append(self.backend.extents(handle.fd))
        except (OSError, Unsafe):
            return None
        return physical_union(lists)

    def process(self, action: Action, stop: StopFlag) -> Outcome:
        keeper, target = action.keeper, action.target
        try:
            with open_regular(self.root, keeper.rel) as k, open_regular(self.root, target.rel) as t:
                if k.st.st_dev != t.st.st_dev:
                    return Outcome("skipped:different-device", "keeper and target are on different filesystems")
                if k.st.st_ino == t.st.st_ino:
                    return Outcome("skipped:same-inode", "keeper and target are one file")
                if stat_signature(k.st) != keeper.signature():
                    return Outcome("skipped:keeper-changed", "the copy that stays changed since it was scanned")
                if stat_signature(t.st) != target.signature():
                    return Outcome("skipped:changed", "the file changed since it was scanned")
                if t.st.st_nlink != 1:
                    return Outcome("skipped:hard-linked", "the file gained another name")
                if time.time() - t.st.st_mtime < self.args.min_age:
                    return Outcome("skipped:recently-modified", "the file was modified moments ago")
                if not same_bytes(k.fd, t.fd, target.size):
                    return Outcome("skipped:content-differs", "the bytes no longer match")
                if stat_signature(os.fstat(k.fd)) != keeper.signature() or stat_signature(os.fstat(t.fd)) != target.signature():
                    return Outcome("skipped:changed", "a file changed during revalidation")
                before = attribute_signature(t.st)
                if sharing_state(self.backend.extents(k.fd), self.backend.extents(t.fd)) == "shared":
                    return Outcome("already-shared", "the file already shares its blocks")
                done = 0
                while done < target.size:
                    if stop.requested:
                        return Outcome("interrupted", f"stopped after {done:,} of {target.size:,} bytes", done)
                    moved = self.backend.dedupe(k.fd, t.fd, done, min(STEP, target.size - done))
                    if moved <= 0:
                        return Outcome("error:no-progress", f"the kernel shared 0 bytes at offset {done:,}", done)
                    done += moved
                os.fsync(t.fd)
                if attribute_signature(os.fstat(t.fd)) != before:
                    return Outcome("error:attributes-changed", "the file's size, time, mode, owner or links changed", done)
                final = sharing_state(self.backend.extents(k.fd), self.backend.extents(t.fd))
                if final != "shared":
                    return Outcome("error:not-shared", f"the kernel accepted the request but the extents are {final}", done)
                return Outcome("shared", "", done)
        except Differs:
            return Outcome("skipped:kernel-differs", "the kernel found the data different")
        except Unsafe as exc:
            return Outcome("skipped:unsafe", str(exc))
        except Unsupported:
            raise
        except OSError as exc:
            name = errname(exc.errno).lower()
            if isinstance(exc, FileNotFoundError):
                return Outcome("skipped:missing", "the file is gone")
            if exc.errno in SKIPPABLE:
                return Outcome(f"skipped:refused-{name}", exc.strerror or "")
            return Outcome(f"error:{name}", exc.strerror or "")

    def apply(self, plan_id: str) -> Tuple[int, Dict]:
        args = self.args
        manifest_path = self.manifest_path
        chosen = self.actions[: args.limit] if args.limit else list(self.actions)
        lock = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise Refusal("refused: another dedupe_media --apply is running on this workspace") from exc
            if not chosen:
                return EXIT_OK, {"shared": 0, "bytes_shared": 0, "skipped": {}, "errors": [], "interrupted": False, "note": "nothing to do"}
            before_free = self.free_bytes()
            before_physical = self.physical_bytes(chosen)
            manifest = self.manifest(plan_id, chosen)
            try:
                write_new_file(manifest_path, json.dumps(manifest, indent=1, sort_keys=True, ensure_ascii=True) + "\n")
                journal = Journal(manifest_path + ".log.jsonl")
            except OSError as exc:
                raise EnvironmentProblem(f"cannot write the manifest {manifest_path}: {exc.strerror}") from exc
            journal.write({"event": "start", "plan_id": plan_id, "actions": len(chosen), "manifest": manifest_path}, True)
            outcomes, refused = self.run_actions(chosen, journal)
            os.sync()
            after_free = self.free_bytes()
            after_physical = self.physical_bytes(chosen)
            verification = verify_files(self.root, manifest["files"])
            shared = [outcome for _, outcome in outcomes if outcome.status == "shared"]
            errors = [{"path": action.target.rel, "status": outcome.status, "detail": outcome.detail}
                      for action, outcome in outcomes if outcome.status.startswith("error:")]
            summary = {
                "shared": len(shared),
                "bytes_shared": sum(outcome.shared_bytes for outcome in shared),
                "already_shared": sum(1 for _, outcome in outcomes if outcome.status == "already-shared"),
                "skipped": dict(Counter(outcome.status.split(":", 1)[1] for _, outcome in outcomes if outcome.status.startswith("skipped:"))),
                "errors": errors,
                "interrupted": self.interrupted,
                "refused": refused,
                "not_attempted": len(chosen) - len(outcomes),
                "free_before": before_free,
                "free_after": after_free,
                "free_gained": after_free - before_free,
                "physical_before": before_physical,
                "physical_after": after_physical,
                "physical_released": None if before_physical is None or after_physical is None else before_physical - after_physical,
                "verification": verification,
                "manifest": manifest_path,
                "log": manifest_path + ".log.jsonl",
            }
            journal.write(dict(summary, event="finish", errors=len(errors)), True)
            journal.close()
            if errors or not verification["ok"]:
                return EXIT_FAILED, summary
            if refused:
                return EXIT_REFUSED, summary
            return (EXIT_INTERRUPTED if self.interrupted else EXIT_OK), summary
        finally:
            os.close(lock)

    def run_actions(self, chosen: List[Action], journal: Journal) -> Tuple[List[Tuple[Action, Outcome]], Optional[str]]:
        stop = StopFlag()
        stop.hold()
        outcomes: List[Tuple[Action, Outcome]] = []
        refused = None
        total = sum(item.target.size for item in chosen)
        done = 0
        try:
            for action in chosen:
                if stop.requested:
                    break
                try:
                    outcome = self.process(action, stop)
                except Unsupported as exc:
                    refused = f"the filesystem stopped accepting FIDEDUPERANGE after {len(outcomes)} files ({exc}); nothing else was tried"
                    journal.write({"event": "refused", "detail": refused}, True)
                    break
                outcomes.append((action, outcome))
                journal.write({"event": "file", "target": action.target.rel, "keeper": action.keeper.rel,
                               "status": outcome.status, "detail": outcome.detail, "bytes": outcome.shared_bytes}, True)
                done += action.target.size
                self.progress.tick("sharing", done, total)
                if outcome.status.startswith("error:"):
                    break
        except KeyboardInterrupt:
            stop.requested = True
        finally:
            stop.release()
        self.interrupted = stop.requested
        return outcomes, refused


def verify_files(root: str, files: List[Dict]) -> Dict:
    problems = []
    checked = 0
    for record in files:
        rel = record["path"]
        try:
            with open_regular(root, rel) as handle:
                digest, count = sha256_of(handle.fd)
                info = handle.st
        except (OSError, Unsafe) as exc:
            problems.append({"path": rel, "problem": f"cannot be reopened: {exc}"})
            continue
        checked += 1
        wrong = []
        if digest != record["sha256"] or count != record["size"]:
            wrong.append("content")
        for field, value in (("size", info.st_size), ("mtime_ns", info.st_mtime_ns), ("mode", info.st_mode),
                             ("uid", info.st_uid), ("gid", info.st_gid), ("inode", info.st_ino), ("nlink", info.st_nlink)):
            if record[field] != value:
                wrong.append(field)
        if wrong:
            problems.append({"path": rel, "problem": "changed: " + ", ".join(wrong)})
    return {"files": len(files), "checked": checked, "problems": problems, "ok": not problems}


def render(report: Dict, result: Optional[Dict]) -> List[str]:
    lines = []
    fs = report["filesystems"][0] if report["filesystems"] else {}
    lines.append(f"dedupe_media {report['mode']}  root {report['root']}")
    lines.append(f"filesystem   {fs.get('type', '?')} on {fs.get('source') or '?'} at {fs.get('mount_point') or '?'}  kernel {fs.get('kernel', '?')}")
    dedupe = report["dedupe"]
    lines.append(f"block sharing {dedupe['state'].upper()}: {dedupe['detail']}")
    for item in report["inventories"]:
        lines.append(f"inventory    {item['path']}: {item['entries']:,} entries, {amount(item['bytes'])}")
    content = report["content"]
    lines.append(f"candidates   {report['listed']:,} listed, {report['usable']:,} usable, {amount(content['candidate_bytes'])}")
    walk = report["workspace"]
    lines.append(f"workspace    {walk['files']:,} files scanned outside .git; {walk['size_matches']:,} non-candidates share a candidate's size and {walk['hashed']:,} were hashed")
    unique, outside = content["unique_files"], content["no_outside_copy"]
    lines.append(f"unique       {unique['files']:,} files have no other copy anywhere, {amount(unique['bytes'])}")
    lines.append(f"only copies  {outside['assets']:,} distinct assets in {outside['files']:,} files have no copy outside the inventories, {amount(outside['bytes'])} to preserve")
    withc, inside = content["with_outside_copy"], content["inside_only_duplicates"]
    lines.append(f"duplicates   {content['duplicate_groups']:,} groups hold more than one copy")
    lines.append(f"             {withc['files']:,} files (in {withc['groups']:,} groups) also exist outside the inventories, {amount(withc['bytes'])}")
    lines.append(f"             {inside['extra_files']:,} extra files (in {inside['groups']:,} groups) repeat each other only inside the inventories, {amount(inside['bytes'])}")
    lines.append(f"ceiling      {amount(content['ceiling_bytes'])} of duplicate content: an estimate, never a quota")
    plan = report["plan"]
    lines.append(f"plan {plan['id']}  {plan['actions']:,} files to share, {amount(plan['action_bytes'])}; about {amount(plan['estimated_recoverable_bytes'])} allocated")
    for key, count in plan["skipped"].items():
        lines.append(f"             {count:>6,} not planned: {key}")
    if report["notes"]:
        lines.append(f"             {len(report['notes']):,} workspace files or folders could not be read or compared; see the JSON report")
    for group in report["largest_groups"]:
        lines.append(f"largest      {group['size']:,} bytes x {group['candidates']} candidates, {group['outside']} outside copies, keeper {group['keeper']}")
    if dedupe["state"] != "supported":
        lines.extend("             " + line for line in dedupe["limitation"])
        lines.append("note         the plan and the allocated figure above are what a filesystem that can share blocks would recover; here --apply would refuse and change nothing")
    if result:
        lines.append(f"applied      {result['shared']:,} shared ({amount(result['bytes_shared'])}), {result.get('already_shared', 0):,} already shared, {sum(result['skipped'].values()):,} skipped, {len(result['errors']):,} errors, {result.get('not_attempted', 0):,} not attempted")
        for key, count in result["skipped"].items():
            lines.append(f"             {count:>6,} skipped: {key}")
        for error in result["errors"][:10]:
            lines.append(f"             error {error['status']}: {error['path']} ({error['detail']})")
        if result.get("refused"):
            lines.append(f"refused      {result['refused']}")
        if "free_gained" in result:
            released = result["physical_released"]
            lines.append(f"disk saved   free space changed by {result['free_gained']:+,} bytes; shared extents released {'unknown' if released is None else format(released, ',') + ' bytes'}")
            verification = result["verification"]
            lines.append(f"verification {verification['checked']:,} of {verification['files']:,} files rechecked, {len(verification['problems'])} problems")
            for problem in verification["problems"][:10]:
                lines.append(f"             {problem['path']}: {problem['problem']}")
            lines.append(f"records      {result['manifest']} and {result['log']}")
        if result.get("interrupted"):
            lines.append("interrupted  stopped early; run the same command again to finish")
    return lines


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="dedupe_media.py", description=__doc__, allow_abbrev=False,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--inventory", action="append", metavar="FILE")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--manifest", metavar="FILE")
    ap.add_argument("--report", metavar="FILE")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--expect-plan-id", metavar="ID")
    ap.add_argument("--limit", type=int, default=0, metavar="N")
    ap.add_argument("--min-size", type=int, default=4096, metavar="BYTES")
    ap.add_argument("--min-age", type=float, default=60.0, metavar="SECS")
    ap.add_argument("--probe-only", action="store_true")
    ap.add_argument("--no-probe", action="store_true")
    ap.add_argument("--verify", metavar="MANIFEST")
    return ap


def finish(args: argparse.Namespace, lines: List[str], payload: Dict, code: int, verdict: str, fields: str) -> int:
    if args.json:
        print(json.dumps(payload, indent=1, sort_keys=True, ensure_ascii=True))
    else:
        print("\n".join(lines))
        print(f"RESULT {verdict} cmd=dedupe_media {fields}")
    return code


def run_verify(args: argparse.Namespace) -> int:
    try:
        with open(args.verify, encoding="utf-8") as handle:
            manifest = json.load(handle)
        files = manifest["files"]
    except (OSError, ValueError, KeyError) as exc:
        raise EnvironmentProblem(f"cannot use the manifest {args.verify}: {exc}") from exc
    result = verify_files(os.path.realpath(args.root), files)
    lines = [f"verified {result['checked']:,} of {result['files']:,} files in {args.verify}: {len(result['problems'])} problems"]
    lines += [f"  {item['path']}: {item['problem']}" for item in result["problems"][:20]]
    return finish(args, lines, result, EXIT_OK if result["ok"] else EXIT_FAILED, "ok" if result["ok"] else "fail",
                  f"mode=verify files={result['files']} problems={len(result['problems'])}")


def run(args: argparse.Namespace, backend) -> int:
    if args.verify:
        return run_verify(args)
    if args.min_size < 1 or args.limit < 0 or args.min_age < 0:
        raise EnvironmentProblem("--min-size must be at least 1 and --limit and --min-age cannot be negative")
    deduper = Deduper(args, backend)
    mode = "apply" if args.apply else "dry-run"
    deduper.load()
    deduper.probe()
    state = deduper.dedupe_state()
    if args.probe_only:
        fs = deduper.filesystems[next(iter(deduper.filesystems))]
        probe = deduper.probes[next(iter(deduper.probes))]
        lines = [f"filesystem   {fs['type']} on {fs['source'] or '?'} at {fs['mount_point'] or '?'}  kernel {fs['kernel']}",
                 f"block sharing {state.upper()}: {probe.detail}"]
        return finish(args, lines, {"dedupe": {"state": state, "detail": probe.detail}, "filesystems": list(deduper.filesystems.values())},
                      EXIT_OK if state == "supported" else EXIT_REFUSED, "ok" if state == "supported" else "refused", f"mode=probe dedupe={state}")
    if args.apply and state != "supported":
        raise Unsupported(deduper.explain_refusal())
    deduper.check_outputs()
    deduper.scan()
    deduper.build_plan()
    report = deduper.report(mode)
    plan_id = report["plan"]["id"]
    result = None
    code = EXIT_OK
    if args.apply:
        if args.expect_plan_id and args.expect_plan_id != plan_id:
            raise Refusal(f"refused: the plan is {plan_id} but --expect-plan-id says {args.expect_plan_id}; run a dry run again and review it")
        code, result = deduper.apply(plan_id)
        report["apply"] = result
    if args.report:
        try:
            write_new_file(args.report, json.dumps(report, indent=1, sort_keys=True, ensure_ascii=True) + "\n")
        except OSError as exc:
            raise EnvironmentProblem(f"cannot write the report {args.report}: {exc.strerror}") from exc
    verdict = {EXIT_OK: "ok", EXIT_FAILED: "fail", EXIT_REFUSED: "refused"}.get(code, "interrupted")
    fields = f"mode={mode} dedupe={state} plan={plan_id} actions={report['plan']['actions']}"
    if result:
        fields += f" shared={result['shared']} skipped={sum(result['skipped'].values())} errors={len(result['errors'])}"
    return finish(args, render(report, result), report, code, verdict, fields)


def stop_with(args: argparse.Namespace, verdict: str, message: str, code: int) -> int:
    if args.json:
        print(json.dumps({"tool": "dedupe_media", "result": verdict, "message": message}, indent=1, sort_keys=True, ensure_ascii=True))
    else:
        print(message)
        print(f"RESULT {verdict} cmd=dedupe_media mode={'apply' if args.apply else 'dry-run'}")
    return code


def main(argv=None, backend=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    args = parser().parse_args(argv)
    try:
        return run(args, backend or KernelBackend())
    except Refusal as exc:
        return stop_with(args, "refused", str(exc), EXIT_REFUSED)
    except EnvironmentProblem as exc:
        return stop_with(args, "error", f"error: {exc}", EXIT_ENVIRONMENT)
    except KeyboardInterrupt:
        return stop_with(args, "interrupted", "interrupted while reading; no file was changed", EXIT_INTERRUPTED)


if __name__ == "__main__":
    sys.exit(main())
