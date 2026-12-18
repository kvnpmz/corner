"""Project paths, hashing and exclusive file operations."""

import hashlib
import os
import re
import stat
import tempfile
from pathlib import Path

from .errors import EnvironmentError_, GuardError, UsageError

HEX64 = re.compile(r"^[0-9a-f]{64}$")
UNSAFE = ("\\", "\x00", "\n", "\r", ":")
SKIP_PARTS = {"__pycache__", ".hypothesis", ".ruff_cache"}


def is_sha(value):
    return bool(value) and bool(HEX64.match(value))


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path, chunk=1 << 20):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(chunk), b""):
            digest.update(block)
    return digest.hexdigest()


def safe_rel(name):
    raw = str(name)
    pure = Path(raw)
    if (
        not raw
        or pure.is_absolute()
        or ".." in pure.parts
        or any(char in raw for char in UNSAFE)
        or pure.as_posix() != raw
    ):
        raise GuardError(f"unsafe path {raw!r}")
    return pure


def is_cache(rel):
    """True for bytecode and tool caches, which never belong to a source tree."""
    pure = Path(str(rel))
    return bool(SKIP_PARTS & set(pure.parts)) or pure.suffix in (".pyc", ".pyo")


def walk_files(root, rel="."):
    """Sorted files under root/rel as POSIX paths relative to root."""
    base = Path(root) / rel
    if not base.is_dir():
        return []
    found = []
    for path in sorted(base.rglob("*")):
        if path.is_symlink():
            raise GuardError(f"refusing symlink {path}")
        if path.is_file():
            if is_cache(path.relative_to(root)):
                continue
            found.append(path.relative_to(root).as_posix())
    return found


def tree_hashes(root):
    return {rel: sha_file(Path(root) / rel) for rel in walk_files(root)}


def seal(root):
    root = Path(root)
    for path in [root, *root.rglob("*")]:
        path.chmod(0o555 if path.is_dir() else 0o444)


def copy_tree(src, dest, skip=None):
    """Copy a directory tree with new regular files, never following symlinks.

    skip(rel) may leave out paths relative to src, for example is_cache.
    """
    src, dest = Path(src), Path(dest)
    dest.mkdir(parents=True)
    for path in sorted(src.rglob("*")):
        if path.is_symlink():
            raise GuardError(f"refusing symlink {path}")
        if skip is not None and skip(path.relative_to(src)):
            continue
        target = dest / path.relative_to(src)
        if path.is_dir():
            target.mkdir()
        elif path.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "rb") as reader, open(target, "xb") as writer:
                while True:
                    block = reader.read(1 << 20)
                    if not block:
                        break
                    writer.write(block)
        else:
            raise GuardError(f"refusing special file {path}")


def exclusive_link(source, target):
    """Publish a finished temporary file, refusing any existing target."""
    try:
        os.link(source, target)
    except FileExistsError as exc:
        raise GuardError(f"refusing to overwrite {target}") from exc


class Project:
    def __init__(self, root, episode):
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise EnvironmentError_(f"project root does not exist: {self.root}")
        if self.root.is_relative_to("/mnt"):
            raise GuardError("refusing to work under /mnt")
        self.n = int(episode)
        if self.n < 1:
            raise UsageError(f"bad episode number {episode}")
        self.part_rel = f"part{self.n}"
        self.out_rel = f"out/part{self.n}"
        self.master_rel = f"out/part{self.n}.mp4"
        self.part = self.root / self.part_rel
        self.out = self.root / self.out_rel
        self.master = self.root / self.master_rel
        self.frozen = self.part / "frozen"
        self.release = self.out / "release"
        self.verification = self.out / "verification"
        self.logs = self.release / "logs"
        self.state_file = self.release / "state.json"

    def local(self, rel):
        rel = safe_rel(rel)
        raw = self.root / rel
        target = self.root
        for part in rel.parts:
            target = target / part
            if target.is_symlink():
                raise GuardError(f"refusing symlink {target}")
        resolved = raw.resolve()
        if not resolved.is_relative_to(self.root):
            raise GuardError(f"path escapes the project: {rel}")
        return resolved

    def output(self, rel):
        resolved = self.local(rel)
        if not resolved.is_relative_to(self.root / "out") or resolved == self.root / "out":
            raise GuardError(f"not inside the project out directory: {rel}")
        return resolved

    def rel(self, path):
        return Path(path).resolve().relative_to(self.root).as_posix()

    def exists(self, rel):
        return self.local(rel).exists()

    def read_bytes(self, rel):
        return self.local(rel).read_bytes()

    def write_new(self, rel, data, mode=0o444):
        target = self.local(rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "xb") as stream:
            stream.write(data)
        target.chmod(mode)
        return target

    def write_json_new(self, rel, data, mode=0o444):
        import json

        text = json.dumps(data, indent=2, sort_keys=True) + "\n"
        return self.write_new(rel, text.encode(), mode)

    def replace(self, rel, data, mode=0o444):
        target = self.local(rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, str):
            data = data.encode()
        temporary = target.with_name(target.name + ".new")
        with open(temporary, "wb") as stream:
            stream.write(data)
        os.replace(temporary, target)
        target.chmod(mode)
        return target

    def log_path(self, step, scratch=None, dry_run=False):
        import datetime

        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        if dry_run:
            base = Path(scratch or "/dev/shm/corner-release-work") / f"part{self.n}" / "logs"
        else:
            base = self.logs
        base.mkdir(parents=True, exist_ok=True)
        return base / f"{step}-{stamp}.log"


def mode_is_regular(path):
    return stat.S_ISREG(os.stat(path).st_mode)
