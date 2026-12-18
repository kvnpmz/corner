"""One release per episode, even when a tool call times out and is retried."""

import fcntl
import os
from pathlib import Path

from .errors import EnvironmentError_, GuardError


class EpisodeLock:
    def __init__(self, episode, folder="/dev/shm/corner-locks"):
        self.episode = int(episode)
        self.path = Path(folder) / f"part{self.episode}.lock"
        self.fd = None

    def acquire(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o644)
        except OSError as exc:
            raise EnvironmentError_(
                f"cannot open the release lock {self.path}",
                detail=[str(exc)],
                next=["make /dev/shm writable or rerun with --dry-run"],
            ) from exc
        try:
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            os.lseek(self.fd, 0, 0)
            holder = os.read(self.fd, 64).decode(errors="replace").strip()
            os.close(self.fd)
            self.fd = None
            detail = f" (pid {holder})" if holder else ""
            raise GuardError(
                f"another corner-release is running for part {self.episode}{detail}",
                detail=["wait for it to finish, or check its log before retrying"],
            ) from exc
        os.ftruncate(self.fd, 0)
        os.write(self.fd, str(os.getpid()).encode())
        return self

    def release(self):
        if self.fd is None:
            return
        try:
            os.ftruncate(self.fd, 0)
            fcntl.flock(self.fd, fcntl.LOCK_UN)
        finally:
            os.close(self.fd)
            self.fd = None

    def holder(self):
        """The pid holding this episode's lock, or None. Never blocks, never takes it."""
        if not self.path.is_file():
            return None
        try:
            fd = os.open(self.path, os.O_RDONLY)
        except OSError:
            return None
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                os.lseek(fd, 0, 0)
                return os.read(fd, 64).decode(errors="replace").strip() or "?"
            fcntl.flock(fd, fcntl.LOCK_UN)
            return None
        finally:
            os.close(fd)

    def adopt(self, fd):
        """Continue with the lock descriptor that --detach passed to this process."""
        try:
            mine = os.fstat(fd)
            named = os.stat(self.path)
        except OSError as exc:
            raise EnvironmentError_(
                f"cannot adopt the release lock {self.path}", detail=[str(exc)]
            ) from exc
        if (mine.st_dev, mine.st_ino) != (named.st_dev, named.st_ino):
            raise EnvironmentError_(f"the inherited lock is not {self.path}")
        self.fd = fd
        os.ftruncate(fd, 0)
        os.lseek(fd, 0, 0)
        os.write(fd, str(os.getpid()).encode())
        return self

    def __enter__(self):
        if self.fd is not None:
            return self
        return self.acquire()

    def __exit__(self, *exc):
        self.release()
