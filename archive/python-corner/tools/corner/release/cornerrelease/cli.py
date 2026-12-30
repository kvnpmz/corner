"""Command line for the standard release tool."""

import argparse
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

from cornerctl.config import load_config
from cornerctl.errors import CornerError
from cornerctl.util import hand_back

from . import STEPS
from .config import load
from .errors import CheckFailed, EnvironmentError_, GuardError, ReleaseError, UsageError
from .lockfile import EpisodeLock
from .paths import Project
from .report import Reporter
from .state import State
from .steps import Steps

TOOL_HOME = Path(__file__).resolve().parents[1]


def episode_lock(project):
    """The lock corner's own jobs take, in the configured folder."""
    return EpisodeLock(project.n, load_config(project.root)["limits"]["lock_dir"])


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
    handle.add_argument("--withdraw", action="store_true",
                        help="only at the owner's word, take back an approval that is not published yet")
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
        raise GuardError("already released", detail=["all steps are recorded as complete"],
                         next=[f"corner status {project.n}"])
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


def following(project, state, holder):
    """The one safe command in this state. Before an approval that is the read-only check, never the approval."""
    from cornerctl import recovery
    if holder:
        return f"corner release {project.n} --status"
    if not state.get("approve"):
        return f"corner release {project.n} --preflight"
    command, why = recovery.carry_on(recovery.situation(load_config(project.root), project.root, project.n))
    return command or f"stop, {why}"


def status_report(project, rep, args):
    state = read_state(project)
    holder = episode_lock(project).holder()
    next_step = state.first_incomplete(STEPS)
    if holder:
        result = "running"
    elif next_step is None:
        result = "released"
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
    if next_step and not holder:
        rep.line(f"WAITING at {next_step}")
    if log is not None:
        rep.line(f"LOG {log}")
    if last_error:
        rep.line(f"LAST {last_error}")
    rep.add_next(following(project, state, holder))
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
        raise GuardError("already released", detail=["all steps are recorded as complete"],
                         next=[f"corner status {project.n}"])
    lock = episode_lock(project).acquire()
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
    rep.line(f"CHECK corner release {project.n} --status")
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
    root = Path(args.project or os.environ.get("CORNER_ROOT") or Path.cwd())
    try:
        return run(raw, args, rep, root)
    finally:
        if not args.status and not args.dry_run and args.episode > 0:
            hand_back(root / f"episodes/part{args.episode}", root / "films", root.parent / ".git",
                      root.parent / "archive/corner-releases", root.parent / f"archive/corner/part{args.episode}",
                      root.parent / "discard")


def run(raw, args, rep, root):
    try:
        if args.status and args.detach:
            raise UsageError("choose --status or --detach")
        if args.withdraw and (args.status or args.detach or args.dry_run or args.from_step or args.until_step):
            raise UsageError("--withdraw takes only --sha")
        if args.withdraw and not args.sha:
            raise UsageError("--withdraw needs --sha, the movie whose approval the owner takes back")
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
        project = Project(root, args.episode)
        if args.withdraw:
            from .selection import withdraw
            with episode_lock(project):
                kept = withdraw(project, args.sha.strip().lower())
            rep.line(f"WITHDRAWN approval of {args.sha} for part {project.n}")
            rep.line(f"KEPT {project.rel(kept)}")
            rep.line("Any movie of this part, this one too, needs a new yes from the owner")
            rep.add_next(f"corner status {project.n}")
            rep.emit(result="ok", code=0, episode=args.episode)
            return 0
        film = project.local(project.rel(project.layout.film(project.n)))
        if film.exists():
            journal=project.root.parent/f'archive/corner-releases/part{project.n}.jsonl'
            if journal.exists() and (json.loads(journal.read_text().splitlines()[-1])['step']!='verified'
                                     or args.sha and not args.status and not args.dry_run):
                if args.dry_run or args.status or not args.sha:
                    raise GuardError('delivery incomplete, resume with the same SHA')
                from cornerctl.contracts import lock
                from .selection import resume, whereabouts
                with episode_lock(project):
                    with lock(load_config(project.root)['limits']['lock_dir'], 'release'):
                        finished = resume(project,args.sha)
                    if not finished:
                        from cornerctl.contracts import validate
                        validate(project.root, project.n)
                        run_release(project, load(project, TOOL_HOME / "episodes"), rep, args)
                    else:
                        rep.line(f"DELIVERED {project.rel(film)} {args.sha}")
                        rep.line(whereabouts(project))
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
            raise GuardError(f"{project.part_rel}/EPISODE.md does not begin with # Part {project.n}")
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
            with episode_lock(project).adopt(args.lock_fd):
                run_release(project, cfg, rep, args)
        else:
            with episode_lock(project):
                run_release(project, cfg, rep, args)
        rep.emit(result="ok", code=0, episode=args.episode)
        return 0
    except (OSError, ValueError, KeyError, TypeError, CornerError) as exc:
        rep.line(f"ERROR {exc}")
        rep.add_next(f"corner release {args.episode} --preflight")
        rep.emit(result="refused", code=3, episode=args.episode, error=str(exc))
        return 3
    except ReleaseError as exc:
        rep.line("ERROR " + str(exc))
        for text in exc.detail[:5]:
            first = str(text).splitlines()[0][:200]
            if any(first in line for line in rep.body):
                continue
            rep.line("  " + first)
        usual = "corner help release" if isinstance(exc, UsageError) else f"corner release {args.episode} --preflight"
        for text in exc.next[:2] or [usual]:
            rep.add_next(text)
        rep.emit(result=exc.result, code=exc.code, episode=args.episode, error=str(exc))
        return exc.code
