"""Commit the approved release, then retire the working directory."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from cornerctl.errors import RefusedError
from cornerctl.ratchet import release_record, validate

from .errors import GuardError
from .paths import exclusive_link


def git(project, *args, env=None):
    result = subprocess.run(["git", *args], cwd=project.root, env=env,
                            text=True, capture_output=True)
    if result.returncode:
        raise GuardError(f"git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def revision(project, approved=None):
    head = git(project, "rev-parse", "--verify", "HEAD")
    sources = ["engine", "next", "library", ":!next/EPISODE.md"]
    if (git(project, "diff", "--name-only", approved or head, "--", *sources)
            or git(project, "ls-files", "--others", "--exclude-standard", "--", *sources)
            or git(project, "diff", "--cached", "--name-only", "--", "next")
            or not git(project, "ls-files", "--", "next")):
        raise GuardError("commit the episode sources before release")
    return head


def ship(project, verified):
    layout, n = project.layout, project.n
    try:
        record = release_record(layout, n, verified)
    except RefusedError as exc:
        raise GuardError(str(exc)) from exc
    revision(project, record["approval"]["commit"])
    targets = layout.film(n), layout.released_card(n), layout.record(n)
    names = [project.rel(path) for path in targets]
    if any(project.local(name).exists() for name in names) or git(project, "ls-files", "--", *names):
        raise GuardError("refusing to overwrite a released file")
    destination = layout.archived(n)
    if destination.resolve() != destination or destination.exists() or destination.is_symlink():
        raise GuardError(f"refusing an existing or linked archive at {destination}")
    for path in (layout.work, layout.versions, layout.checks):
        project.local(project.rel(path))
    layout.archive.mkdir(parents=True, exist_ok=True)
    layout.films.mkdir(exist_ok=True)
    if layout.archive.stat().st_dev != layout.next.stat().st_dev:
        raise GuardError("episode and archive must be on the same filesystem")
    created = []
    try:
        for src, target in zip((layout.candidate, layout.card), targets):
            exclusive_link(src, target)
            created.append(target)
        created.append(project.write_json_new(names[2], record, mode=0o644))
        with tempfile.TemporaryDirectory() as temp:
            env = dict(os.environ, GIT_INDEX_FILE=str(Path(temp) / "index"))
            git(project, "read-tree", "HEAD", env=env)
            git(project, "rm", "-qr", "--cached", "--", "next", env=env)
            git(project, "add", "-f", "--", *names, env=env)
            try:
                validate(record, n, targets[0], names[0])
            except RefusedError as exc:
                raise GuardError(str(exc)) from exc
            git(project, "commit", "-qm", f"Release The Corner Part {n}", env=env)
    except Exception:
        for target in created:
            target.unlink()
        raise
    git(project, "reset", "-q", "HEAD", "--", "next", *names)
    layout.candidate.unlink()
    layout.card.unlink()
    return destination


def archive(project, destination):
    layout = project.layout
    if layout.work.exists():
        shutil.rmtree(layout.work)
    for folder in (layout.checks, layout.versions, layout.next):
        if folder.is_symlink():
            raise GuardError(f"refusing linked output directory {folder}")
        files = folder.glob("*") if folder == layout.next else folder.rglob("*")
        for path in files:
            if path.is_file() and path.suffix.lower() in {".png", ".jpg", ".jpeg", ".rgb", ".npy"}:
                path.unlink()
    layout.next.rename(destination)
