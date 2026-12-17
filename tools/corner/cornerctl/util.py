"""Small shared helpers."""

import datetime
import hashlib
import os
import re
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
