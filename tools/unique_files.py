#!/usr/bin/env python3
"""List the files in folders or zips whose content exists nowhere else.

  unique_files.py TARGET... [--root /workspace] [--expect GLOB]... [--save DIR]

A file is kept elsewhere when a commit reachable from a branch or tag holds the same
content, or a file with the same bytes exists under --root outside every TARGET and
outside discard/, where files wait to be deleted. Empty files don't count. Files matching an --expect glob, such as '*.png' or
'tmp/*', may be unique without failing the check. With --save, the other unique
files of each target are copied into DIR/<target name>/, unless they add up to
more than --max-save megabytes. Exits 0 when every unique file is expected or saved.
"""
import argparse
import fnmatch
import hashlib
import os
import shutil
import stat
import subprocess
import sys
import zipfile
from collections import defaultdict

CHUNK = 1 << 20


def human(size):
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024:
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TB"


def entries(target):
    if os.path.isfile(target):
        archive = zipfile.ZipFile(target)
        for info in archive.infolist():
            if not info.is_dir():
                yield info.filename, info.file_size, lambda info=info: archive.open(info)
        return
    for base, folders, files in os.walk(target):
        folders.sort()
        for name in sorted(files):
            full = os.path.join(base, name)
            info = os.lstat(full)
            if stat.S_ISREG(info.st_mode):
                yield os.path.relpath(full, target), info.st_size, lambda full=full: open(full, "rb")


def digests(opener, size, kind):
    blob = hashlib.new(kind)
    blob.update(b"blob %d\0" % size)
    whole = hashlib.sha256()
    with opener() as handle:
        for chunk in iter(lambda: handle.read(CHUNK), b""):
            blob.update(chunk)
            whole.update(chunk)
    return blob.hexdigest(), whole.hexdigest()


def sha256_of(path, cache):
    if path not in cache:
        whole = hashlib.sha256()
        try:
            with open(path, "rb") as handle:
                for chunk in iter(lambda: handle.read(CHUNK), b""):
                    whole.update(chunk)
            cache[path] = whole.hexdigest()
        except OSError:
            cache[path] = None
    return cache[path]


def reachable_blobs(root):
    probe = subprocess.run(["git", "rev-parse", "--show-object-format"], cwd=root, capture_output=True, text=True)
    if probe.returncode != 0:
        return "sha1", set()
    listing = subprocess.run(["git", "rev-list", "--objects", "--all"], cwd=root, capture_output=True, check=True)
    ids = {line.split(b" ", 1)[0].decode() for line in listing.stdout.splitlines() if line}
    return probe.stdout.strip(), ids


def size_index(root, skipped, wanted):
    index = defaultdict(list)
    for base, folders, files in os.walk(root):
        folders[:] = [folder for folder in folders
                      if os.path.join(base, folder) not in skipped
                      and not (base == root and folder == ".git")]
        for name in files:
            full = os.path.join(base, name)
            if full in skipped:
                continue
            try:
                info = os.lstat(full)
            except OSError:
                continue
            if stat.S_ISREG(info.st_mode) and info.st_size in wanted:
                index[info.st_size].append(full)
    return index


def settle(path, mode, ids):
    if os.geteuid() == 0:
        os.chown(path, ids[0], ids[1], follow_symlinks=False)
    os.chmod(path, mode)


def save(target, files, destination, ids):
    base = os.path.join(destination, os.path.basename(target.rstrip("/")))
    openers = {name: opener for name, _, opener in entries(target)}
    for name, _ in files:
        full = os.path.normpath(os.path.join(base, name))
        if not full.startswith(base + "/"):
            raise SystemExit(f"refused: {name} would land outside {base}")
        missing = []
        folder = os.path.dirname(full)
        while not os.path.isdir(folder):
            missing.append(folder)
            folder = os.path.dirname(folder)
        for folder in reversed(missing):
            os.mkdir(folder)
            settle(folder, 0o755, ids)
        with openers[name]() as source, open(full, "xb") as copy:
            shutil.copyfileobj(source, copy, CHUNK)
        settle(full, 0o644, ids)
    return base


def main(argv=None):
    parser = argparse.ArgumentParser(prog="unique_files.py", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("targets", nargs="+", metavar="TARGET")
    parser.add_argument("--root", default="/workspace")
    parser.add_argument("--expect", action="append", default=[], metavar="GLOB")
    parser.add_argument("--save", metavar="DIR")
    parser.add_argument("--max-save", type=float, default=100, metavar="MB")
    args = parser.parse_args(argv)
    root = os.path.realpath(args.root)
    targets = [os.path.realpath(target) for target in args.targets]
    for target in targets:
        if not os.path.exists(target):
            parser.error(f"{target} does not exist")
        if os.path.isfile(target) and not zipfile.is_zipfile(target):
            parser.error(f"{target} is neither a folder nor a zip")
    kind, blobs = reachable_blobs(root)
    pending = {}
    for target in targets:
        found = []
        for name, size, opener in entries(target):
            if size == 0:
                continue
            blob, whole = digests(opener, size, kind)
            found.append((name, size, blob in blobs, whole))
        pending[target] = found
    wanted = {size for found in pending.values() for _, size, known, _ in found if not known}
    index = size_index(root, {*targets, os.path.join(root, "discard")}, wanted)
    cache = {}
    owner = os.stat(root)
    ids = (owner.st_uid, owner.st_gid)
    failed = False
    for target in targets:
        unique = []
        in_git = elsewhere = 0
        for name, size, known, whole in pending[target]:
            if known:
                in_git += 1
            elif any(sha256_of(path, cache) == whole for path in index.get(size, ())):
                elsewhere += 1
            else:
                unique.append((name, size))
        expected = [(name, size) for name, size in unique
                    if any(fnmatch.fnmatch(name, pattern) for pattern in args.expect)]
        allowed = set(expected)
        surprising = [(name, size) for name, size in unique if (name, size) not in allowed]
        total = sum(size for _, size in surprising)
        print(f"{os.path.relpath(target, root)}: {len(pending[target])} files, {in_git} in git, "
              f"{elsewhere} elsewhere, {len(expected)} unique as expected "
              f"({human(sum(size for _, size in expected))}), {len(surprising)} other unique ({human(total)})")
        groups = defaultdict(lambda: [0, 0])
        for name, size in surprising:
            key = "/".join(name.split("/")[:2])
            groups[key][0] += 1
            groups[key][1] += size
        for key, (count, size) in sorted(groups.items(), key=lambda item: -item[1][1])[:12]:
            print(f"    {human(size):>10} {count:6d}  {key}")
        for name, size in sorted(surprising, key=lambda item: -item[1])[:20]:
            print(f"    unique {human(size):>10}  {name}")
        if not surprising:
            continue
        if args.save and total <= args.max_save * 1024 * 1024:
            base = save(target, surprising, os.path.realpath(args.save), ids)
            print(f"    saved {len(surprising)} files to {os.path.relpath(base, root)}")
        else:
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
