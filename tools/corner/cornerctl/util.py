"""Small shared helpers."""

import datetime
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

SHA_RE = re.compile(r'^[0-9a-fA-F]{64}$')
HEX64_RE = re.compile(r'\b([0-9a-f]{64})\b', re.I)


def sha256_file(path, chunk=1024 * 1024):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        while True:
            block = handle.read(chunk)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def sidecar_parts(path):
    """Return (sha, relative path) parsed from a sha256sum sidecar."""
    try:
        line = Path(path).read_text().splitlines()[0].strip()
    except (OSError, IndexError):
        return None, None
    if not line:
        return None, None
    token, _, rest = line.partition(' ')
    rel = rest.strip()
    if rel.startswith('*'):
        rel = rel[1:]
    return token.strip().lower(), rel or None


def parse_utc(text):
    if isinstance(text, (int, float)):
        return float(text)
    text = str(text).strip()
    if text.endswith('Z'):
        text = text[:-1] + '+00:00'
    dt = datetime.datetime.fromisoformat(text)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt.timestamp()


def parse_minute(text):
    dt = datetime.datetime.strptime(text, '%Y-%m-%d %H:%M')
    return dt.replace(tzinfo=datetime.timezone.utc).timestamp()


def iso_utc(ts=None):
    if ts is None:
        ts = datetime.datetime.now(datetime.timezone.utc).timestamp()
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def utc_stamp(ts=None):
    if ts is None:
        ts = datetime.datetime.now(datetime.timezone.utc).timestamp()
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')


def human_bytes(n):
    n = float(n)
    for unit in ('B', 'KiB', 'MiB', 'GiB', 'TiB'):
        if abs(n) < 1024 or unit == 'TiB':
            if unit == 'B':
                return f"{int(n)} B"
            return f"{n:.1f} {unit}"
        n /= 1024.0
    return f"{n:.1f} TiB"


def short_lines(lines, n):
    lines = [str(x) for x in lines]
    return lines[:n]


def same_inode(fd, path):
    try:
        a = os.fstat(fd)
        b = os.stat(path)
    except OSError:
        return False
    return a.st_dev == b.st_dev and a.st_ino == b.st_ino


def owned(path, folder):
    """Sessions often run as root. Give a new file to whoever owns the folder it lands in."""
    info = os.stat(folder)
    if os.geteuid() == 0 and (info.st_uid, info.st_gid) != (0, 0):
        os.chown(path, info.st_uid, info.st_gid)


def hand_back(*folders):
    """Give what a root session wrote below these folders to the owner of the folder it lies in. Links stay as they are."""
    if os.geteuid():
        return
    for folder in folders:
        for top, dirs, files in os.walk(folder):
            try:
                owner = os.stat(top)
            except OSError:
                continue
            for name in (*dirs, *files) if owner.st_uid else ():
                path = os.path.join(top, name)
                try:
                    if not os.lstat(path).st_uid:
                        os.lchown(path, owner.st_uid, owner.st_gid)
                except OSError:
                    continue


def records(path):
    """Every complete line of a JSON-lines record, oldest first. A line cut short by a crash is left out."""
    rows = []
    for line in path.read_text(errors='replace').splitlines() if path.is_file() else []:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            rows.append(row)
    return rows


def append(path, row):
    """Add one line to a record in a single write, so two commands at once never mix theirs."""
    torn = path.is_file() and path.stat().st_size and not path.read_bytes().endswith(b'\n')
    with path.open('ab', buffering=0) as out:
        out.write((('\n' if torn else '') + json.dumps(row, sort_keys=True) + '\n').encode())
    owned(path, path.parent)


def place(folder, name, data, mode=0o644, replace=False):
    """Write one complete file or nothing. Without replace an existing file is never touched."""
    folder = Path(folder)
    handle, temp = tempfile.mkstemp(dir=folder)
    try:
        with os.fdopen(handle, 'wb') as out:
            out.write(data)
            out.flush()
            os.fchmod(out.fileno(), mode)
            owned(temp, folder)
            os.fsync(out.fileno())
        if replace:
            os.replace(temp, folder/name)
        else:
            os.link(temp, folder/name)
    finally:
        if os.path.lexists(temp):
            os.unlink(temp)
