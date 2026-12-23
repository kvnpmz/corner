"""Git operations in the Corner checkout, including HOME-less verification."""
import os
from pathlib import Path
import subprocess
import sys

from . import contracts
from .config import Layout, load_config
from .errors import CornerError, RefusedError

GENERATED = {"performance.json", "shots.json", "cameras.json", "animation.json",
             "articulation.json", "candidate.srt", "direction.json", "prepared.json"}


def git_command(project, *args):
    # The host owns the bind mount. Do not trust arbitrary --project paths,
    # edit global config, or depend on HOME being inherited by a worker.
    options = []
    if os.geteuid() == 0 and Path(project).resolve() == Path("/workspace/corner"):
        options = ["-c", "safe.directory=/workspace"]
    return ["git", *options, *args]


def active(root, n):
    from .production import wiring
    contracts.select(root, n)
    layout = Layout(root)
    contracts.validate(root, n)
    contracts.insist(not any(os.path.lexists(p) for p in (
        layout.film(n), layout.archived(n), layout.release / "state.json",
        layout.release / "approval.json", layout.next / "release/approval.json")),
        "prepare requires an active episode outside release")
    wiring(layout)
    return layout


def git(root, *args):
    result = subprocess.run(git_command(root, "--literal-pathspecs", *args), cwd=root,
                            capture_output=True, text=True)
    if result.returncode:
        raise RefusedError(f"git {args[0]} failed: {result.stderr.strip() or result.stdout.strip()}")
    return result.stdout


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
        # Intent-to-add lets --only name new files without staging their contents.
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
        raise RefusedError(f"{exc}. Run corner prepare {n}") from exc


def prepare(root, n, candidate):
    layout = active(root, n)
    # Share only the Git transaction with delivery. Other episodes keep rendering.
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
