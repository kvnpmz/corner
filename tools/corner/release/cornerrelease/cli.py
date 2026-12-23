"""Command line for the standard release tool."""

import argparse
import datetime
import json
import os
from cornerctl.errors import CornerError
import subprocess
import sys
from pathlib import Path

from . import STEPS
from .config import load
from .errors import CheckFailed, EnvironmentError_, GuardError, GuidesStop, ReleaseError, UsageError
from .lockfile import EpisodeLock
from .paths import Project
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
    handle.add_argument("--scratch", help="log directory in a dry run")
    handle.add_argument("--project", help="project root, default the current directory")
    handle.add_argument("--detach", action="store_true", help="start this run in its own session and return")
    handle.add_argument("--status", action="store_true", help="report the state and any running release")
    handle.add_argument("--lock-fd", type=int, help=argparse.SUPPRESS)
    handle.add_argument("--quiet", action="store_true")
    return handle


def run_release(project, cfg, rep, args):
    if project.local(project.rel(project.layout.film(project.n))).exists():
        raise GuardError("already released")
    if not args.sha:
        raise UsageError("--sha is required")
    state = State(project, write=not args.dry_run)
    start = args.from_step or state.first_incomplete(STEPS)
    if start is not None:
        rep.step = start
    if start is None:
        raise GuardError(
            "already released",
            detail=["all steps are recorded as complete"],
            next=["nothing to do"],
        )
    if start == "guides" and state.status("guides") == "awaiting":
        probe_log = project.log_path("deliver", scratch=args.scratch, dry_run=True)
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
            start = "deliver"
        except ReleaseError:
            start = "guides"
    index = STEPS.index(start)
    for step in STEPS[index:]:
        if args.until_step and STEPS.index(step) > STEPS.index(args.until_step):
            break
        rep.step = step
        rep.body = []
        log = project.log_path(step, scratch=args.scratch, dry_run=args.dry_run)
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
            detail=["all steps are recorded as complete"],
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
            args.from_step or args.until_step or args.dry_run
        ):
            raise UsageError(
                "--status reports only; it takes no --from, --until, --dry-run"
            )
        if args.detach and args.dry_run:
            raise UsageError("--detach cannot dry-run")
        if args.detach and not args.sha:
            raise UsageError("--detach needs --sha")
        root = Path(args.project or os.environ.get("CORNER_ROOT") or Path.cwd())
        project = Project(root, args.episode)
        film = project.local(project.rel(project.layout.film(project.n)))
        if film.exists():
            journal=project.root.parent/f'archive/corner-releases/part{project.n}.jsonl'
            if journal.exists() and (json.loads(journal.read_text().splitlines()[-1])['step']!='verified'
                                     or args.sha and not args.status and not args.dry_run):
                if args.dry_run or args.status or not args.sha:
                    raise GuardError('delivery incomplete, resume with the same SHA')
                from cornerctl.config import load_config
                from cornerctl.contracts import lock
                from .selection import resume
                with EpisodeLock(args.episode):
                    with lock(load_config(project.root)['limits']['lock_dir'], 'release'):
                        finished = resume(project,args.sha)
                    if not finished:
                        from cornerctl.contracts import validate
                        validate(project.root, project.n)
                        run_release(project, load(project, TOOL_HOME / "episodes"), rep, args)
                    else:
                        rep.line(f"DELIVERED {project.rel(film)} {args.sha}")
                rep.emit(result='ok',code=0,episode=args.episode)
                return 0
            if args.status:
                rep.line(f"STATUS part {project.n} released")
                rep.emit(result="released", code=0, episode=project.n,
                         extra={"film": project.rel(film), "next_step": None, "running": None})
                return 0
            raise GuardError("already released")
        from cornerctl import contracts
        try:
            contracts.validate(project.root,project.n)
            if args.sha and not project.state_file.exists():
                from cornerctl.production import proof
                proof(project.root)
        except Exception as exc:
            raise GuardError(str(exc)) from exc
        if project.layout.number() != project.n:
            raise GuardError(f"expected Part {project.n} in next/EPISODE.md")
        project.local(project.rel(project.state_file))
        project.local(project.rel(project.logs))
        if args.status:
            status_report(project, rep, args)
            return 0
        if args.detach:
            detach(project, rep, args, raw)
            return 0
        cfg = load(project, TOOL_HOME / "episodes")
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
    except (OSError, ValueError, KeyError, TypeError, CornerError) as exc:
        rep.line(f"ERROR {exc}")
        rep.emit(result="refused", code=3, episode=args.episode, error=str(exc))
        return 3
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
