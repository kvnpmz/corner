"""Where the learning files live, and the only way anything writes to them."""
import contextlib
import fcntl
import hashlib
import json
import os
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
SHORT = re.compile(r'(?<![\w/.`-])showrunner (?=[a-z])')
TZ = ZoneInfo('America/Chicago')


def typed(text):
    """Spell out every command of this program, so that it can be copied from the screen and run anywhere."""
    return SHORT.sub(f'{HERE / "showrunner"} ', text)


class Problem(Exception):
    """Something a person or an agent can fix. The message says what to do."""


class Place:
    """The folders of one workspace. Tests and replays point it somewhere else."""

    def __init__(self, root=None, learning=None, now=None):
        self.root = Path(root or os.environ.get('SHOWRUNNER_ROOT') or HERE.parents[1]).resolve()
        workspace = self.root.parents[1] if self.root == HERE.parents[1] else self.root
        self.analytics = workspace / 'realkevbase_analytics'
        chosen = learning or os.environ.get('SHOWRUNNER_LEARNING')
        self.learning = Path(chosen).resolve() if chosen else self.analytics / 'learning'
        self.corner = self.root / 'corner'
        self.archive = workspace / 'archive' / 'corner'
        self.hands_off = workspace / 'test' / 'hands_off'
        self._now = now or (when(os.environ['SHOWRUNNER_NOW']) if os.environ.get('SHOWRUNNER_NOW') else None)

    def now(self):
        return (self._now or datetime.now(TZ)).replace(microsecond=0)

    def shown(self, path):
        """The path as people should type it, from the top of the workspace."""
        try:
            return str(Path(path).relative_to(self.root))
        except ValueError:
            return str(path)


def own(place, path):
    """Hand a new file to whoever owns the workspace, since agents often run as root."""
    if os.geteuid() == 0:
        owner = place.root.stat()
        os.chown(path, owner.st_uid, owner.st_gid)


def folder(place, path):
    """Make a private folder inside the learning store."""
    path = Path(path)
    missing = []
    while not path.exists():
        missing.append(path)
        path = path.parent
    for new in reversed(missing):
        new.mkdir(mode=0o700, exist_ok=True)
        own(place, new)
    private = place.learning / '.gitignore'
    if place.learning.exists() and not private.exists():
        private.write_text('*\n')
        own(place, private)


def write(place, path, text):
    """Replace one file of the learning store in a single step. Anything outside it is refused."""
    path = Path(path)
    if not path.is_absolute():
        path = place.learning / path
    if place.learning not in path.resolve().parents:
        raise Problem(f'Refusing to write outside {place.learning}: {path}')
    folder(place, path.parent)
    part = path.with_name(f'.{path.name}.{os.getpid()}.tmp')
    part.write_text(text, encoding='utf-8')
    os.chmod(part, 0o600)
    own(place, part)
    os.replace(part, path)
    return path


def write_json(place, path, value):
    return write(place, path, json.dumps(value, indent=1, ensure_ascii=False) + '\n')


def read_json(path, default=None):
    path = Path(path)
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except json.JSONDecodeError as exc:
        raise Problem(f'{path} is not valid JSON ({exc}). Nothing was changed. Restore it from a backup.') from exc


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as f:
        while block := f.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def text_sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


@contextlib.contextmanager
def lock(place, name, wait=True):
    """Hold one named lock. Without waiting, a busy lock raises BlockingIOError."""
    path = place.learning / '.locks' / name
    folder(place, path.parent)
    with path.open('a') as f:
        own(place, path)
        fcntl.flock(f, fcntl.LOCK_EX | (0 if wait else fcntl.LOCK_NB))
        yield f


def is_locked(path):
    """Whether some running process holds this lock file."""
    path = Path(path)
    if not path.exists():
        return False
    with path.open('a') as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


def when(text):
    """Read a saved time and give it the owner's time zone."""
    stamp = datetime.fromisoformat(text)
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=TZ)
