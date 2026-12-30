"""Git operations in the Corner checkout, including HOME-less verification."""
import json
import os
from pathlib import Path
import subprocess
import sys

from . import contracts, series
from .config import Layout, load_config
from .errors import CornerError, RefusedError

GENERATED = {"performance.json", "shots.json", "cameras.json", "animation.json",
             "articulation.json", "candidate.srt", "direction.json", "prepared.json"}


def git_command(project, *args):
    options = []
    if os.geteuid() == 0 and Path(project).resolve() == Path("/workspace/archive/python-corner/corner"):
        options = ["-c", "safe.directory=/workspace"]
    return ["git", "--no-optional-locks", *options, *args]


def active(root, n):
    from .production import wiring
    contracts.select(root, n)
    layout = Layout(root)
    if os.path.lexists(layout.film(n)) or os.path.lexists(layout.archived(n)):
        _, why, hint = series.state(root, n)
        raise RefusedError(why, next_hint=hint)
    contracts.validate(root, n)
    series.insist_unapproved(layout, n)
    wiring(layout)
    return layout


def git(root, *args):
    result = subprocess.run(git_command(root, "--literal-pathspecs", *args), cwd=root,
                            capture_output=True, text=True)
    if result.returncode:
        raise RefusedError(f"git {args[0]} failed: {result.stderr.strip() or result.stdout.strip()}")
    return result.stdout


def source(root, commit):
    """The commit that a film's record names, under the ID it has today. history/commits.json has the new IDs of
    older commits, because a cleanup of the Git history gave them new ones and a released record never changes."""
    renamed = contracts.local(root, "history/commits.json")
    today = json.loads(contracts.read(renamed)).get(commit, commit) if renamed.exists() else commit
    found = subprocess.run(git_command(root, "cat-file", "-e", today + "^{commit}"), cwd=root, capture_output=True)
    contracts.insist(found.returncode == 0, f"this repository has no commit {commit[:12]}, see history/README.md")
    return today


def commit(layout, *, outputs):
    """Git's path-limited commit locks the real index and preserves unrelated staging."""
    root, part = layout.root, layout.relative
    contracts.insist(not any(k in os.environ for k in ("GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE")),
                     "use the normal workspace checkout")
    contracts.insist(git(root, "rev-parse", "--show-toplevel").strip() == str(root.parent),
                     "expected the workspace repository")
    contracts.insist(not git(root, "diff", "--cached", "--name-only", "HEAD", "--", part),
                     f"resolve staged changes in {part} before preparing")
    new = set(git(root, "ls-files", "-zo", "--exclude-standard", "--", part).split("\0")) - {""}
    changed = set(git(root, "ls-files", "-zm", "--", part).split("\0")) - {""}
    paths = []
    for path in sorted(new | changed):
        relative = Path(path).relative_to(part)
        if (relative.parts[0] in ("work", "checks", "audio", "versions", "release")
                or relative.parts[0] == "media" and relative.as_posix() != "media/manifest.json"
                or relative.name in ("candidate.mp4", "candidate.sha256")
                or "__pycache__" in relative.parts or relative.suffix in (".mp4", ".pyc")):
            continue
        if (relative.as_posix() in GENERATED) == outputs:
            contracts.insist(not (root / path).is_dir(), f"unexpected directory {path}")
            paths.append(path)
    label = "conform" if outputs else "sources"
    if paths:
        untracked = sorted(new.intersection(paths))
        if untracked:
            git(root, "add", "-N", "--", *untracked)
        git(root, "commit", "--only", "-qm", f"Record Part {layout.number()} {label}", "--", *paths)
    print(f"PASS {label} {len(paths)} changes at {git(root, 'rev-parse', 'HEAD').strip()}", flush=True)


def committed(root, n):
    from . import releaselib
    lib = releaselib.load(load_config(root))
    try:
        return lib.selection.revision(lib.project(root, n))
    except lib.errors.ReleaseError as exc:
        raise RefusedError(str(exc)) from exc


def prepare(root, n, candidate):
    layout = active(root, n)
    directory = load_config(root)["limits"]["lock_dir"]
    with contracts.lock(directory, "release"):
        commit(layout, outputs=False)
    subprocess.run(["bash", layout.relative + "/build.sh", "prep"], cwd=root, check=True)
    from .production import sources
    sources(root)
    with contracts.lock(directory, "release"):
        commit(layout, outputs=True)
    committed(root, n)
    if candidate:
        subprocess.run(["sh", layout.relative + "/run", "engine/render_cut.py", "candidate"],
                       cwd=root, check=True)


if __name__ == "__main__":
    try:
        prepare(Path.cwd(), int(sys.argv[1]), sys.argv[2:] == ["--candidate"])
    except (CornerError, OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"FAIL prepare: {exc}")
