"""Command line for the standard release tool."""

import argparse
import datetime
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

from . import STEPS, selection
from .config import load
from .errors import CheckFailed, EnvironmentError_, GuardError, GuidesStop, ReleaseError, UsageError
from .lockfile import EpisodeLock
from .paths import Project, sha_file
from .report import Reporter
from .state import State
from .steps import Steps

TOOL_HOME = Path(__file__).resolve().parents[1]


def parser():
    handle = argparse.ArgumentParser(
        prog="corner-release",
        description="The Corner standard tier-2 release for one episode",
    )
    handle.add_argument("episode", type=int, help="episode number, for example 10")
    handle.add_argument("--sha", help="the approved candidate SHA-256")
    handle.add_argument("--from", dest="from_step", choices=STEPS, help="start at this step")
    handle.add_argument("--until", dest="until_step", choices=STEPS, help="stop after this step")
    handle.add_argument("--dry-run", action="store_true", help="plan and check, write nothing")
    handle.add_argument("--json", action="store_true", help="one JSON object on stdout")
    handle.add_argument("--scratch", help="restore root, or the log directory in a dry run")
    handle.add_argument("--package", help="a specific package path for pack, rebuild or deliver")
    handle.add_argument("--compare-package", metavar="ZIP", help="compare the pack selection with a built package")
    handle.add_argument("--project", help="project root, default the current directory")
    handle.add_argument("--detach", action="store_true", help="start this run in its own session and return")
    handle.add_argument("--status", action="store_true", help="report the state and any running release")
    handle.add_argument("--lock-fd", type=int, help=argparse.SUPPRESS)
    handle.add_argument("--quiet", action="store_true")
    return handle


def git_reason(root, rel, released):
    try:
        status = subprocess.run(
            ["git", "-C", str(root), "status", "--porcelain", "--", rel],
            capture_output=True,
            text=True,
            timeout=30,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""
    if status:
        return "uncommitted working-tree change"
    try:
        stamp = subprocess.run(
            ["git", "-C", str(root), "log", "-1", "--format=%cI", "--", rel],
            capture_output=True,
            text=True,
            timeout=30,
        ).stdout.strip()
        if not stamp:
            return ""
        when = datetime.datetime.fromisoformat(stamp)
        if when.tzinfo is None:
            when = when.replace(tzinfo=datetime.timezone.utc)
        if when > released:
            return "commit " + stamp[:19] + " after the release"
    except (OSError, ValueError, subprocess.SubprocessError):
        return ""
    return ""


def compare(project, cfg, rep, path):
    archive = Path(path)
    if not archive.is_absolute():
        archive = project.root / archive
    archive = archive.resolve()
    if not archive.is_file():
        raise CheckFailed(f"missing package {archive}")
    with zipfile.ZipFile(archive) as bundle:
        if "input-manifest.json" not in bundle.namelist():
            raise CheckFailed("the package has no input-manifest.json")
        record = json.loads(bundle.read("input-manifest.json"))
    selected = set(selection.pack_files(project, cfg))
    packed = set(record)
    rep.line(f"COMPARE {len(selected)} selected, {len(packed)} in the package")
    if selected != packed:
        missing = sorted(packed - selected)
        extra = sorted(selected - packed)
        rep.line(f"PATHS differ: {len(missing)} package only, {len(extra)} selected only")
        for rel in (missing + extra)[:8]:
            rep.line("  " + rel)
        raise CheckFailed("the selected path set does not match the package")
    rep.line("PATHS match exactly")
    released = datetime.datetime.fromtimestamp(archive.stat().st_mtime, tz=datetime.timezone.utc)
    diffs = []
    for rel in sorted(selected):
        live = sha_file(project.local(rel))
        if live != record[rel]:
            diffs.append((rel, record[rel], live))
    rep.line(f"HASHES {len(diffs)} of {len(selected)} differ from the package")
    unexplained = []
    for position, (rel, old, new) in enumerate(diffs):
        reason = git_reason(project.root, rel, released)
        if not reason:
            unexplained.append(rel)
        if position < 8:
            rep.line(f"  {rel} {old[:8]}..{new[:8]} {reason or 'NO GIT EVIDENCE'}")
    for name in ("FILMMAKING.md", "PLAN_NEXT.md"):
        if name in selected and all(rel != name for rel, _, _ in diffs):
            rep.line(f"SAME     {name} is byte-identical")
    try:
        mapping, _ = selection.delivery_map(project, archive.name, cfg, strict=False)
        recorded_map = project.local(f"{project.out_rel}/verification/release/delivery-map.json")
        if recorded_map.is_file():
            expected = json.loads(recorded_map.read_text()).get("files", {})
            if mapping == expected:
                rep.line(f"MAP    {len(mapping)} destinations match the recorded delivery map")
            else:
                new = set(mapping) - set(expected)
                gone = set(expected) - set(mapping)
                rep.line(f"MAP    differs (informational): {len(new)} new, {len(gone)} absent")
    except CheckFailed as exc:
        rep.line(f"MAP    not compared: {exc}")
    if unexplained:
        raise CheckFailed(
            "hash differences without an edit after the release",
            detail=unexplained,
        )
    rep.line(f"RESULT all {len(diffs)} differences are edits after the release")


def run_release(project, cfg, rep, args):
    if project.local(f"films/part{project.n}.mp4").exists():
        raise GuardError("already released")
    if not args.sha:
        raise UsageError("--sha is required")
    state = State(project, write=not args.dry_run)
    start = args.from_step or state.first_incomplete(STEPS)
    if project.master.exists():
        actual = sha_file(project.master)
        if actual != args.sha:
            raise GuardError(
                f"{project.master_rel} already exists with {actual[:12]}, not the approved {args.sha[:12]}"
            )
    if start is not None:
        rep.step = start
    if start is None:
        raise GuardError(
            "already released",
            detail=["all seven steps are recorded as complete"],
            next=["nothing to do"],
        )
    if start == "guides" and state.status("guides") == "awaiting":
        probe_log = project.log_path("pack", scratch=args.scratch, dry_run=True)
        probe = Steps(
            project,
            cfg,
            rep,
            log=probe_log,
            sha=args.sha,
            dry_run=True,
            scratch=args.scratch,
            tool_home=TOOL_HOME,
            state=state,
        )
        try:
            probe.validate_guides()
            start = "pack"
        except ReleaseError:
            start = "guides"
    if start in ("approve", "promote") and project.master.exists() and (project.out / "delivery").exists():
        raise GuardError(
            "already released",
            detail=[f"{project.master_rel} matches the named SHA and the delivery exists"],
            next=["nothing to do"],
        )
    index = STEPS.index(start)
    if cfg.get("_carried"):
        rep.line(
            "CONFIG carried "
            + ", ".join(cfg["_carried"])
            + " from "
            + cfg.get("_carried_from", "the previous episode")
        )
    for step in STEPS[index:]:
        if args.until_step and STEPS.index(step) > STEPS.index(args.until_step):
            break
        rep.step = step
        rep.body = []
        external = (
            step == "rebuild"
            and bool(args.package)
            and not (project.out / "release" / "package.json").is_file()
        )
        log = project.log_path(
            step, scratch=None if external else args.scratch, dry_run=args.dry_run or external
        )
        rep.log = str(log)
        log.parent.mkdir(parents=True, exist_ok=True)
        log.touch(exist_ok=True)
        steps = Steps(
            project,
            cfg,
            rep,
            log=log,
            sha=args.sha,
            dry_run=args.dry_run,
            scratch=args.scratch,
            package=args.package,
            tool_home=TOOL_HOME,
            state=state,
        )
        getattr(steps, step)()
        rep.finish_step(step)
        if args.until_step == step:
            break
    if not rep.sections:
        rep.step = args.until_step or start
        rep.line("nothing to do")


def read_state(project):
    try:
        return State(project, write=False)
    except (OSError, ValueError) as exc:
        raise CheckFailed(f"cannot read {project.state_file}: {exc}") from exc


def status_report(project, rep, args):
    state = read_state(project)
    holder = EpisodeLock(args.episode).holder()
    next_step = state.first_incomplete(STEPS)
    if holder:
        result = "running"
    elif next_step is None:
        result = "released"
    elif state.status("guides") == "awaiting":
        result = "guides"
    else:
        result = "incomplete"
    logs = sorted(project.logs.glob("detached-*.log"))
    log = logs[-1] if logs else None
    last_error = None
    if log is not None:
        rep.log = str(log)
        try:
            lines = [text for text in log.read_text(errors="replace").splitlines() if text.strip()]
            if lines:
                final = lines[-1].split()
                failed = next((token[5:] for token in final if token.startswith("step=")), None)
                if (
                    final[:1] == ["RESULT"]
                    and len(final) > 1
                    and final[1] in ("fail", "refused", "error")
                    and failed == str(next_step)
                ):
                    errors = [text for text in lines if text.startswith("ERROR ")]
                    last_error = (errors[-1] if errors else lines[-1])[:160]
        except OSError:
            pass
    head = f"STATUS part {project.n} {result}"
    if holder:
        head += f" pid {holder}"
    rep.line(head)
    for step in STEPS:
        record = state.get(step)
        when = str(record.get("at", ""))[:19]
        rep.line(f"STEP {step} {record.get('status', '-')} {when}".rstrip())
    rep.line(f"STATE {project.state_file.relative_to(project.root).as_posix()}")
    rep.line(f"NEXT {next_step or '-'}")
    if log is not None:
        rep.line(f"LOG {log}")
    if last_error:
        rep.line(f"LAST {last_error}")
    rep.step = next_step
    rep.emit(
        result=result,
        code=0,
        episode=project.n,
        extra={
            "steps": {step: state.get(step) for step in STEPS if state.get(step)},
            "running": {"pid": holder} if holder else None,
            "state": project.state_file.relative_to(project.root).as_posix(),
            "next_step": next_step,
            "last_error": last_error,
        },
    )


def detach(project, rep, args, raw):
    state = read_state(project)
    start = args.from_step or state.first_incomplete(STEPS)
    if start is None:
        raise GuardError(
            "already released",
            detail=["all seven steps are recorded as complete"],
            next=["nothing to do"],
        )
    lock = EpisodeLock(args.episode).acquire()
    try:
        project.logs.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        log = project.logs / f"detached-{stamp}.log"
        counter = 2
        while True:
            try:
                fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
                break
            except FileExistsError:
                log = project.logs / f"detached-{stamp}-{counter}.log"
                counter += 1
        stream = os.fdopen(fd, "w")
        child = [a for a in raw if a not in ("--detach", "--json", "--quiet")]
        child += ["--lock-fd", str(lock.fd)]
        command = [sys.executable, "-u", "-B", str(TOOL_HOME / "corner-release"), *child]
        try:
            proc = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=stream,
                stderr=subprocess.STDOUT,
                pass_fds=(lock.fd,),
                start_new_session=True,
            )
        finally:
            os.close(lock.fd)
            lock.fd = None
            stream.close()
    except OSError as exc:
        lock.release()
        raise EnvironmentError_(f"cannot start a detached release: {exc}") from exc
    rep.line(f"DETACHED part {project.n} pid {proc.pid}")
    rep.line(f"LOG {log}")
    rep.line(f"CHECK corner-release {project.n} --status")
    rep.step = start
    rep.log = str(log)
    rep.emit(
        result="detached",
        code=0,
        episode=project.n,
        extra={"pid": proc.pid, "detached_log": str(log)},
    )


def main(argv=None):
    raw = list(sys.argv[1:] if argv is None else argv)
    args = parser().parse_args(raw)
    rep = Reporter(json_mode=args.json, quiet=args.quiet)
    try:
        if args.status and args.detach:
            raise UsageError("choose --status or --detach")
        if args.status and (
            args.from_step or args.until_step or args.dry_run or args.package or args.compare_package
        ):
            raise UsageError(
                "--status reports only; it takes no --from, --until, --dry-run, --package or --compare-package"
            )
        if args.detach and args.dry_run:
            raise UsageError("--detach cannot dry-run")
        if args.detach and args.compare_package:
            raise UsageError("--detach is for a release, not a package comparison")
        if args.detach and not args.sha:
            raise UsageError("--detach needs --sha")
        root = Path(args.project or os.environ.get("CORNER_ROOT") or Path.cwd())
        project = Project(root, args.episode)
        if args.status:
            status_report(project, rep, args)
            return 0
        if args.detach:
            detach(project, rep, args, raw)
            return 0
        cfg = load(project, TOOL_HOME / "episodes")
        if args.compare_package:
            rep.step = "compare"
            compare(project, cfg, rep, args.compare_package)
            rep.finish_step("compare")
            rep.emit(result="ok", code=0, episode=args.episode)
            return 0
        if args.dry_run:
            run_release(project, cfg, rep, args)
        elif args.lock_fd is not None:
            with EpisodeLock(args.episode).adopt(args.lock_fd):
                run_release(project, cfg, rep, args)
        else:
            with EpisodeLock(args.episode):
                run_release(project, cfg, rep, args)
        rep.emit(result="ok", code=0, episode=args.episode)
        return 0
    except GuidesStop as exc:
        for text in exc.detail[:3]:
            rep.line(str(text)[:200])
        for text in exc.next[:2]:
            rep.add_next(text)
        rep.emit(result="guides", code=10, episode=args.episode, error=str(exc))
        return 10
    except ReleaseError as exc:
        rep.line("ERROR " + str(exc))
        for text in exc.detail[:5]:
            first = str(text).splitlines()[0][:200]
            if any(first in line for line in rep.body):
                continue
            rep.line("  " + first)
        for text in exc.next[:2]:
            rep.add_next(text)
        rep.emit(result=exc.result, code=exc.code, episode=args.episode, error=str(exc))
        return exc.code
