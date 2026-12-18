#!/usr/bin/env python3
"""Move or delete paths under a root folder with a log, and move logged paths back.

  move.py LIST --log NAME [--dry-run]       move each old<TAB>new line of LIST
  move.py --delete LIST --log NAME [--yes]  delete each path in LIST, only with --yes
  move.py --undo LOG [--commit REV]         move everything in LOG back

Paths are relative to --root, /workspace by default. Logs go to archive/moves/.
With --commit, the undo also returns every tracked file that commit changed to its
state in the commit before, and stages the result.
"""
import argparse
import os
import re
import shutil
import stat
import subprocess
import sys
import time
from bisect import bisect_left

MOVE_HEADER = ["action", "old", "new", "inode", "size"]
DELETE_HEADER = ["path", "size", "files"]
NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


class Refusal(Exception):
    pass


def inside(child, parent):
    return child == parent or child.startswith(parent + "/")


def relative(root, value):
    if not value.strip():
        raise Refusal("an empty path")
    if any(mark in value for mark in "\t\r\n"):
        raise Refusal(f"{value!r} holds a tab or line break")
    full = os.path.normpath(os.path.join(root, value))
    if not full.startswith(root + "/"):
        raise Refusal(f"{value} is not inside {root}")
    path = os.path.relpath(full, root)
    if ".git" in path.split("/"):
        raise Refusal(f"{value} is inside .git")
    return path


def read_lines(path):
    with open(path, encoding="utf-8") as handle:
        return [line.rstrip("\r\n") for line in handle]


def size_of(full):
    info = os.lstat(full)
    if not stat.S_ISDIR(info.st_mode):
        return info.st_size, 1
    total = 0
    count = 0
    for base, _folders, files in os.walk(full):
        for name in files:
            try:
                total += os.lstat(os.path.join(base, name)).st_size
            except OSError:
                continue
            count += 1
    return total, count


def human(size):
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024:
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TB"


def owner_of(root):
    info = os.stat(root)
    return info.st_uid, info.st_gid


def settle(path, mode, ids):
    if os.geteuid() == 0:
        os.chown(path, ids[0], ids[1], follow_symlinks=False)
    os.chmod(path, mode)


def make_parents(root, path, ids):
    missing = []
    current = os.path.dirname(os.path.join(root, path))
    while not os.path.lexists(current):
        missing.append(current)
        current = os.path.dirname(current)
    made = []
    for folder in reversed(missing):
        os.mkdir(folder)
        settle(folder, 0o755, ids)
        made.append(os.path.relpath(folder, root))
    return made


def through_link(root, path):
    current = root
    for part in path.split("/")[:-1]:
        current = os.path.join(current, part)
        if os.path.islink(current):
            return os.path.relpath(current, root)
        if not os.path.lexists(current):
            return None
    return None


def blocked_by_file(root, path):
    current = root
    for part in path.split("/")[:-1]:
        current = os.path.join(current, part)
        if not os.path.lexists(current):
            return None
        if not os.path.isdir(current):
            return os.path.relpath(current, root)
    return None


def device_of(full):
    while not os.path.lexists(full):
        full = os.path.dirname(full)
    return os.lstat(full).st_dev


class Log:
    def __init__(self, root, name, header, ids):
        self.root = root
        self.path = os.path.join(root, "archive", "moves", name + ".tsv")
        self.header = header
        self.ids = ids

    def add(self, fields):
        make_parents(self.root, os.path.relpath(self.path, self.root), self.ids)
        fresh = not os.path.exists(self.path)
        with open(self.path, "a", encoding="utf-8") as handle:
            if fresh:
                handle.write("\t".join(self.header) + "\n")
            handle.write("\t".join(str(field) for field in fields) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        if fresh:
            settle(self.path, 0o644, self.ids)


def git(root, *args, data=None):
    environment = dict(os.environ, GIT_LITERAL_PATHSPECS="1")
    result = subprocess.run(["git", *args], cwd=root, input=data, capture_output=True, env=environment)
    if result.returncode != 0:
        message = result.stderr.decode("utf-8", "replace").strip()
        raise Refusal(f"git {' '.join(args)} failed: {message}")
    return result.stdout


def git_paths(root, *args):
    return [path for path in os.fsdecode(git(root, *args)).split("\0") if path]


def tracked_list(root):
    probe = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=root, capture_output=True)
    if probe.returncode != 0:
        return None
    return sorted(git_paths(root, "ls-files", "-z"))


def is_tracked(tracked, path):
    index = bisect_left(tracked, path)
    if index < len(tracked) and tracked[index] == path:
        return True
    index = bisect_left(tracked, path + "/")
    return index < len(tracked) and tracked[index].startswith(path + "/")


def read_moves(root, list_path):
    moves = []
    for number, line in enumerate(read_lines(list_path), 1):
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) != 2:
            raise Refusal(f"{list_path} line {number}: expected old<TAB>new")
        moves.append((relative(root, parts[0]), relative(root, parts[1])))
    if not moves:
        raise Refusal(f"{list_path} lists no moves")
    return moves


def check_moves(root, moves):
    problems = []
    sources = [source for source, _ in moves]
    targets = [target for _, target in moves]
    for index, (source, target) in enumerate(moves):
        full_source = os.path.join(root, source)
        full_target = os.path.join(root, target)
        if not os.path.lexists(full_source):
            problems.append(f"{source}: missing")
        if os.path.lexists(full_target):
            problems.append(f"{target}: already exists")
        for other_index, other in enumerate(sources):
            if other_index != index and inside(source, other):
                problems.append(f"{source}: overlaps {other}, which is also in the list")
            if inside(target, other):
                problems.append(f"{target}: is inside {other}, which is moving")
        for other_index, other in enumerate(targets):
            if other_index != index and (inside(target, other) or inside(other, target)):
                problems.append(f"{target}: overlaps the destination {other}")
        link = through_link(root, source) or through_link(root, target)
        if link:
            problems.append(f"{source} -> {target}: goes through the symlink {link}")
        blocker = blocked_by_file(root, target)
        if blocker:
            problems.append(f"{target}: {blocker} is a file, not a folder")
        if os.path.lexists(full_source) and device_of(full_source) != device_of(full_target):
            problems.append(f"{source} -> {target}: crosses to another disk")
    return problems


def move_paths(root, list_path, name, dry_run):
    moves = read_moves(root, list_path)
    problems = check_moves(root, moves)
    sizes = []
    for source, target in moves:
        full = os.path.join(root, source)
        size = size_of(full)[0] if os.path.lexists(full) else 0
        sizes.append(size)
        print(f"{'would move' if dry_run else 'move'} {source} -> {target}  {human(size)}")
    print(f"{len(moves)} moves, {human(sum(sizes))}")
    if problems:
        for problem in problems:
            print(f"problem: {problem}", file=sys.stderr)
        raise Refusal(f"{len(problems)} problems, nothing moved")
    if dry_run:
        return
    ids = owner_of(root)
    log = Log(root, name, MOVE_HEADER, ids)
    for (source, target), size in zip(moves, sizes):
        full_source = os.path.join(root, source)
        full_target = os.path.join(root, target)
        if os.path.lexists(full_target):
            raise Refusal(f"{target} appeared before it could be moved, stopped there")
        inode = os.lstat(full_source).st_ino
        for folder in make_parents(root, target, ids):
            log.add(["mkdir", "", folder, "", ""])
        os.rename(full_source, full_target)
        log.add(["move", source, target, inode, size])
    print(f"logged in {os.path.relpath(log.path, root)}")


def read_log(path):
    lines = read_lines(path)
    if not lines or lines[0].split("\t") != MOVE_HEADER:
        raise Refusal(f"{path} is not a move log")
    rows = []
    for number, line in enumerate(lines[1:], 2):
        if not line:
            continue
        fields = line.split("\t")
        if len(fields) != 5 or fields[0] not in ("move", "mkdir"):
            raise Refusal(f"{path} line {number} is not a log row")
        rows.append(fields)
    return rows


def find_log(root, value):
    for candidate in (value, os.path.join(root, value)):
        if os.path.isfile(candidate):
            return os.path.realpath(candidate)
    raise Refusal(f"{value}: no such log")


def undo(root, log_path, commit, dry_run):
    rows = read_log(log_path)
    moves = [(old, new, int(inode)) for action, old, new, inode, _ in rows if action == "move"]
    folders = [new for action, _, new, _, _ in rows if action == "mkdir"]
    log_name = os.path.relpath(log_path, root)
    changed = []
    reference = "HEAD"
    if commit:
        top = os.path.realpath(os.fsdecode(git(root, "rev-parse", "--show-toplevel")).strip())
        if top != root:
            raise Refusal(f"--commit needs --root to be the top of the repository, {top}")
        target = os.fsdecode(git(root, "rev-parse", "--verify", commit + "^{commit}")).strip()
        reference = os.fsdecode(git(root, "rev-parse", "--verify", target + "~1")).strip()
        probe = subprocess.run(["git", "merge-base", "--is-ancestor", target, "HEAD"], cwd=root)
        if probe.returncode != 0:
            raise Refusal(f"{commit} is not part of the current branch")
        changed = [path for path in git_paths(root, "diff", "--name-only", "--no-renames", "-z", reference, target)
                   if not inside(path, "archive/moves")]
        wanted = set(changed)
        later = sorted(wanted & set(git_paths(root, "diff", "--name-only", "--no-renames", "-z", target, "HEAD")))
        if later:
            shown = ", ".join(later[:10])
            raise Refusal(f"{len(later)} files changed after {commit}, undo the later commits first: {shown}")
        dirty = sorted(wanted & set(git_paths(root, "diff", "--name-only", "--no-renames", "-z", "HEAD")))
        if dirty:
            shown = ", ".join(dirty[:10])
            raise Refusal(f"{len(dirty)} of those files have uncommitted changes: {shown}")
    before = set()
    probe = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=root, capture_output=True)
    if probe.returncode == 0:
        before = set(git_paths(root, "ls-tree", "-r", "--name-only", "-z", reference))
    added = [path for path in changed if path not in before]
    problems = []
    for old, new, inode in reversed(moves):
        full_old = os.path.join(root, old)
        full_new = os.path.join(root, new)
        if os.path.lexists(full_old):
            problems.append(f"{old}: something is already there")
        if not os.path.lexists(full_new):
            problems.append(f"{new}: missing, so it can't go back")
        elif os.lstat(full_new).st_ino != inode and old not in before:
            problems.append(f"{new}: not the item that was moved there")
        clash = next((path for path in added if inside(path, old)), None)
        if clash:
            problems.append(f"{old}: {clash} was added there by {commit}")
    if problems:
        for problem in problems:
            print(f"problem: {problem}", file=sys.stderr)
        raise Refusal(f"{len(problems)} problems, nothing moved back")
    for old, new, _ in reversed(moves):
        print(f"{'would move back' if dry_run else 'move back'} {new} -> {old}")
    if commit:
        print(f"{'would restore' if dry_run else 'restore'} {len(changed)} tracked files to {reference[:12]}")
    if dry_run:
        return
    ids = owner_of(root)
    for old, new, _ in reversed(moves):
        make_parents(root, old, ids)
        os.rename(os.path.join(root, new), os.path.join(root, old))
    for folder in reversed(folders):
        try:
            os.rmdir(os.path.join(root, folder))
        except OSError:
            continue
    if changed:
        data = b"\0".join(os.fsencode(path) for path in changed)
        git(root, "restore", f"--source={reference}", "--staged", "--worktree",
            "--pathspec-from-file=-", "--pathspec-file-nul", data=data)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    done = log_path[:-len(".tsv")] + f".undone-{stamp}.tsv" if log_path.endswith(".tsv") else log_path + f".undone-{stamp}"
    os.rename(log_path, done)
    if commit:
        if git_paths(root, "ls-files", "-z", "--", log_name):
            git(root, "rm", "--cached", "--quiet", "--", log_name)
        git(root, "add", "-f", "--", os.path.relpath(done, root))
        print(f"moved {len(moves)} items back and staged the undo, commit it next")
    else:
        print(f"moved {len(moves)} items back")
    print(f"the log is now {os.path.relpath(done, root)}")


def delete_paths(root, list_path, name, yes):
    paths = [relative(root, line) for line in read_lines(list_path) if line.strip()]
    if not paths:
        raise Refusal(f"{list_path} lists no paths")
    problems = []
    listed = set(paths)
    if len(listed) != len(paths):
        problems.append("the list repeats a path")
    for path in paths:
        parent = os.path.dirname(path)
        while parent:
            if parent in listed:
                problems.append(f"{path} is inside {parent}, which is also listed")
                break
            parent = os.path.dirname(parent)
        if not os.path.lexists(os.path.join(root, path)):
            problems.append(f"{path}: missing")
        link = through_link(root, path)
        if link:
            problems.append(f"{path}: goes through the symlink {link}")
    tracked = tracked_list(root)
    if tracked is not None:
        for path in paths:
            if is_tracked(tracked, path):
                problems.append(f"{path}: tracked by git, use git rm for tracked files")
    sizes = {}
    groups = {}
    for path in paths:
        full = os.path.join(root, path)
        sizes[path] = size_of(full) if os.path.lexists(full) else (0, 0)
        folder = os.path.dirname(path) or "."
        groups[folder] = groups.get(folder, 0) + sizes[path][0]
    total = sum(size for size, _ in sizes.values())
    files = sum(count for _, count in sizes.values())
    print(f"{len(paths)} paths, {files} files, {human(total)}")
    for folder, size in sorted(groups.items(), key=lambda item: -item[1])[:15]:
        print(f"  {human(size):>10}  {folder}")
    if len(groups) > 15:
        print(f"  and {len(groups) - 15} more folders")
    if problems:
        for problem in problems[:50]:
            print(f"problem: {problem}", file=sys.stderr)
        raise Refusal(f"{len(problems)} problems, nothing deleted")
    if not yes:
        print("dry run, nothing deleted, add --yes to delete")
        return
    log = Log(root, name + "-deleted", DELETE_HEADER, owner_of(root))
    for path in paths:
        full = os.path.join(root, path)
        if os.path.isdir(full) and not os.path.islink(full):
            shutil.rmtree(full)
        else:
            os.unlink(full)
        log.add([path, sizes[path][0], sizes[path][1]])
    print(f"deleted {len(paths)} paths, {human(total)}, logged in {os.path.relpath(log.path, root)}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="move.py", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("list", nargs="?", help="moves, one old<TAB>new per line")
    parser.add_argument("--log", help="log name, written to archive/moves/NAME.tsv")
    parser.add_argument("--dry-run", action="store_true", help="show what would happen")
    parser.add_argument("--delete", metavar="LIST", help="paths to delete, one per line")
    parser.add_argument("--yes", action="store_true", help="really delete")
    parser.add_argument("--undo", metavar="LOG", help="move everything in a log back")
    parser.add_argument("--commit", metavar="REV", help="with --undo, the commit that recorded the moves")
    parser.add_argument("--root", default="/workspace")
    args = parser.parse_args(argv)
    root = os.path.realpath(args.root)
    modes = [bool(args.list), bool(args.delete), bool(args.undo)]
    if sum(modes) != 1:
        parser.error("give one of: a move list, --delete LIST or --undo LOG")
    if args.commit and not args.undo:
        parser.error("--commit only goes with --undo")
    if args.yes and not args.delete:
        parser.error("--yes only goes with --delete")
    if args.delete and args.dry_run:
        parser.error("--delete is a dry run unless you add --yes")
    if not args.undo and not (args.log and NAME.match(args.log)):
        parser.error("--log NAME is needed, using letters, digits, dots, dashes and underscores")
    try:
        if args.undo:
            undo(root, find_log(root, args.undo), args.commit, args.dry_run)
        elif args.delete:
            delete_paths(root, args.delete, args.log, args.yes)
        else:
            move_paths(root, args.list, args.log, args.dry_run)
    except Refusal as error:
        print(f"refused: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
