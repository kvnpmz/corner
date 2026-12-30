"""Make the films of a planned batch, one recorded step at a time. What is on disk decides what comes next, so a restart never repeats a finished step."""
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

import batch as plans
import fresh
import learn
import records
from store import HERE, Problem, is_locked, lock, own, sha256, write

LOCK = '.running'
STOP = 'stop'
BUSY = 75
"""What produce.sh answers when another chat is already making this episode."""
STAGES = {'write': 'writing the script', 'plan': 'writing the brief', 'build': 'making the film', 'describe': 'noting what the film contains'}
DONE = ('candidate-ready', 'releasing', 'released')
"""Corner's words for a film that nobody has to work on any more."""
TICK = float(os.environ.get('SHOWRUNNER_TICK', 5))
STARTED = []
"""Background programs this one has started. Keeping them here is all that is needed, they live on by themselves."""


def limits():
    return learn.settings()['batch']


def running(place, name):
    return is_locked(plans.home(place, name) / LOCK)


def note(place, name, text):
    path = plans.home(place, name) / 'log.txt'
    old = path.read_text(encoding='utf-8') if path.exists() else ''
    write(place, path, old + f'{place.now():%Y-%m-%d %H:%M:%S} {text}\n')


def ready(place, part):
    """The finished review movie or released film of one episode, or None. Corner decides what counts as finished."""
    if not ((place.corner / 'films' / f'part{part}.mp4').exists() or (place.corner / 'episodes' / f'part{part}' / 'candidate.mp4').exists()):
        return None
    says = plans.corner(place, 'status', part)
    if says.get('stage') not in DONE:
        return None
    movie = says.get('candidate') or says.get('master') or {}
    path = movie.get('path') or (says.get('media') or {}).get('path')
    if not path:
        return None
    return dict(movie=path, sha256=movie.get('sha256') or sha256(path), seconds=round((says.get('media') or {}).get('duration') or 0, 2))


def over(place, part):
    """A finished film that needs nothing more from produce.sh, or None. Its last step looks for broken bodies, and a restart must not skip that."""
    found, mark = ready(place, part), place.hands_off / f'part{part}' / 'done'
    released = (place.corner / 'films' / f'part{part}.mp4').exists()
    return found if released or mark.exists() and mark.read_text().strip() == 'finished' else None


def stage(place, part, mine):
    """The next step for one episode, from what exists. None means it is done."""
    if mine.get('stopped'):
        return None
    if mine.get('finished'):
        return None if mine.get('described') or tries(mine, 'describe') >= limits()['tries'] else 'describe'
    if plans.written(plans.brief(place, part)):
        return 'build'
    return 'plan' if plans.written(plans.script(place, part)) else 'write'


def tries(mine, step):
    return sum(1 for t in mine.get('tries', []) if t['step'] == step and not t['ok'] and not t.get('quick'))


def command(place, part, step, mine):
    if step == 'describe':
        return [sys.executable, '-B', str(HERE / 'cli.py'), 'describe', str(part)]
    page = [mine['page']] if mine.get('page') and step in ('write', 'plan') else []
    return [str(place.hands_off / 'produce.sh'), str(part), step, *page]


def begin(place, part, step, mine):
    """Start one chat in its own session, so it can be stopped as a whole and outlives a crash of this program."""
    env = dict(os.environ, HANDS_OFF_BUILD_SECONDS=str(int(limits()['film_hours'] * 3600)))
    return dict(step=step, since=time.time(), work=subprocess.Popen(
        command(place, part, step, mine), cwd=place.root, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL, start_new_session=True))


def result(place, part, step):
    """Whether a step left behind what it was for."""
    if step == 'write':
        return plans.written(plans.script(place, part))
    if step == 'plan':
        return plans.corner(place, 'prompt', 'check', part).get('state') in ('planned', 'production', 'interrupted')
    if step == 'build':
        return ready(place, part)
    record = records.load(place, part)
    return bool(record) and records.state(record) == 'current'


def settle(place, batch, part, job, code):
    """Write down how a step ended and decide whether to try again, wait or give up.

    A chat that ends within two minutes without a result most likely never got an answer from its service,
    for example because a usage limit was reached. That costs a pause and not one of its tries.
    """
    mine, step, took = batch['episodes'][str(part)], job['step'], time.time() - job['since']
    if code == BUSY:
        mine['wait_until'] = time.time() + limits()['busy_seconds']
        note(place, batch['name'], f'Part {part}: another chat is already busy with it, looking again soon')
        return
    got = result(place, part, step)
    entry = dict(step=step, at=place.now().isoformat(), minutes=round(took / 60, 1), ok=bool(got), code=code)
    if got:
        mine.pop('wait_until', None)
        if step == 'build':
            mine['finished'] = dict(got, at=place.now().isoformat())
        if step == 'describe':
            mine['described'] = True
        note(place, batch['name'], f'Part {part}: {STAGES[step]} took {took / 60:.0f} min')
    elif took < limits()['quick_seconds'] and step != 'describe':
        entry['quick'] = True
        first = mine.setdefault('quick_since', time.time())
        waited = (time.time() - first) / 3600
        if waited > limits()['patience_hours']:
            mine['stopped'] = f'{STAGES[step]} kept ending at once for {waited:.0f} hours. Is the service signed in and within its limits?'
        else:
            mine['wait_until'] = time.time() + limits()['pause_minutes'] * 60
        note(place, batch['name'], f'Part {part}: {STAGES[step]} ended after {took:.0f} s without a result, '
             + ('giving up' if mine.get('stopped') else f"trying again in {limits()['pause_minutes']} min"))
    else:
        failed = tries(mine, step) + 1
        if failed >= limits()['tries'] and step != 'describe':
            mine['stopped'] = f'{STAGES[step]} failed {failed} times'
        note(place, batch['name'], f'Part {part}: {STAGES[step]} failed after {took / 60:.0f} min'
             + (', giving up on this episode' if mine.get('stopped') else ''))
    if got or not entry.get('quick'):
        mine.pop('quick_since', None)
    mine.setdefault('tries', []).append(entry)


def room(jobs):
    """Whether one more episode may be worked on now. Corner itself lets heavy work such as rendering take turns."""
    return len(jobs) < limits()['films_at_once']


def work(place, name):
    """The loop that sees a batch through. Holds the batch's lock for as long as it lives."""
    with lock(place, plans.home(place, name) / LOCK, wait=False):
        batch, jobs = plans.load(place, name), {}
        (plans.home(place, name) / STOP).unlink(missing_ok=True)
        for part, mine in batch['episodes'].items():
            if not mine.get('finished') and (found := over(place, int(part))):
                mine['finished'] = dict(found, at=place.now().isoformat())
        note(place, name, 'working on ' + fresh.parts([int(n) for n in batch['episodes']]))
        shown = None
        while True:
            stop = (plans.home(place, name) / STOP).read_text().strip() if (plans.home(place, name) / STOP).exists() else ''
            if stop == 'now':
                for part, job in jobs.items():
                    end(job)
                    note(place, name, f"Part {part}: {STAGES[job['step']]} was stopped by hand")
                jobs = {}
            for part, job in list(jobs.items()):
                code = job['work'].poll()
                if code is not None:
                    del jobs[part]
                    settle(place, batch, part, job, code)
            order = {'describe': 0, 'build': 1, 'plan': 2, 'write': 3}
            waiting = [(order[s], int(n), s) for n, mine in batch['episodes'].items()
                       if int(n) not in jobs and (s := stage(place, int(n), mine))]
            for _, part, step in sorted(waiting) if not stop else []:
                mine = batch['episodes'][str(part)]
                if not room(jobs) or mine.get('wait_until', 0) > time.time():
                    continue
                if step == 'build' and (found := over(place, part)):
                    mine['finished'] = dict(found, at=place.now().isoformat())
                    continue
                jobs[part] = begin(place, part, step, mine)
                note(place, name, f'Part {part}: {STAGES[step]} starts')
            batch['now'] = {str(n): dict(step=j['step'], since=j['since']) for n, j in jobs.items()}
            batch['state'] = 'started' if waiting or jobs else 'finished'
            if batch['state'] == 'finished':
                batch['guides_after'] = plans.guides(place)
            if shown != (shown := json.dumps(batch, sort_keys=True)):
                plans.save(place, batch)
            if not jobs and (stop or not waiting):
                note(place, name, 'stopped by hand' if waiting else 'finished')
                return batch
            time.sleep(TICK)


def family(first):
    """A program and everything it started, also what has moved to a session of its own."""
    children, found = defaultdict(list), [first]
    for entry in filter(str.isdigit, os.listdir('/proc')):
        try:
            children[int(Path(f'/proc/{entry}/stat').read_text().rpartition(')')[2].split()[1])].append(int(entry))
            if os.getsid(int(entry)) == first:
                found.append(int(entry))
        except (OSError, ValueError):
            continue
    for pid in found:
        found += [c for c in children[pid] if c not in found]
    return list(dict.fromkeys(found))


def end(job):
    """Stop everything a chat started."""
    for pid in family(job['work'].pid):
        try:
            os.kill(pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            continue
    try:
        job['work'].wait(20)
    except subprocess.TimeoutExpired:
        job['work'].kill()


def start(place, name):
    """Begin or continue a batch in the background. Says whether it was already running."""
    batch = plans.load(place, name)
    if not batch:
        raise Problem(f'There is no batch {name}. Run showrunner prepare {name} first.')
    if running(place, name):
        (plans.home(place, name) / STOP).unlink(missing_ok=True)
        return batch, True
    if not (place.hands_off / 'produce.sh').exists() or not shutil.which('goose'):
        raise Problem('Films can only be made where goose and test/hands_off/produce.sh are available.')
    if batch['state'] == 'planning':
        raise Problem(f'The plan of batch {name} has not been checked. Run showrunner check {name} first.')
    if batch['state'] == 'finished' and not any(m.get('stopped') for m in batch['episodes'].values()):
        return batch, False
    if batch['state'] == 'planned':
        plans.claim(place, [int(n) for n in batch['episodes']], name)
        for n, mine in batch['episodes'].items():
            if mine.get('page') and text_changed(mine):
                raise Problem(f'The page of Part {n} was changed after the check. Run showrunner check {name} again.')
        wrong = [f"{c['name']}: {c['detail']}" for c in plans.corner(place, 'doctor').get('capabilities', []) if not c['ok']]
        if wrong:
            raise Problem('Corner is not ready to make films. Ask for a repair first:\n- ' + '\n- '.join(wrong))
        batch['guides'] = plans.guides(place)
        batch['began'] = place.now().isoformat()
    for mine in batch['episodes'].values():
        mine['earlier'] = mine.get('earlier', []) + mine.pop('tries', [])
        for old in ('stopped', 'wait_until', 'quick_since'):
            mine.pop(old, None)
    batch['state'] = 'started'
    batch.pop('guides_after', None)
    plans.save(place, batch)
    with (plans.home(place, name) / 'runner.txt').open('a') as out:
        own(place, out.name)
        STARTED.append(subprocess.Popen([sys.executable, '-B', str(HERE / 'cli.py'), 'work', name], cwd=place.root, stdin=subprocess.DEVNULL,
                                        stdout=out, stderr=subprocess.STDOUT, start_new_session=True))
    for _ in range(100):
        if running(place, name) or plans.load(place, name)['state'] == 'finished':
            return batch, False
        time.sleep(0.1)
    raise Problem(f"The batch did not start. See {plans.home(place, name) / 'runner.txt'}.")


def text_changed(mine):
    return sha256(mine['page']) != mine['page_sha']


def stop(place, name, now=False):
    if not running(place, name):
        raise Problem(f'Batch {name} is not running.')
    write(place, plans.home(place, name) / STOP, 'now' if now else 'soon')


def drop(place, name):
    """Give up a batch. Finished films stay and its folder is set aside. Returns what is there already for each of the other numbers."""
    batch = plans.load(place, name)
    if not batch:
        raise Problem(f'There is no batch {name}.')
    if running(place, name):
        raise Problem(f'Batch {name} is running. Stop it first with: showrunner stop {name} --now')
    unfinished = {int(n): plans.begun(place, int(n))[0] for n, m in batch['episodes'].items() if not m.get('finished')}
    for n in unfinished:
        records.unplan(place, n)
    plans.save(place, dict(batch, state='dropped'))
    home = plans.home(place, name)
    home.rename(home.with_name(f'{name}.dropped-{place.now():%Y-%m-%d-%H%M%S}'))
    return unfinished


def rows(place, batch):
    """One line per episode on where it stands."""
    out, alive = [], running(place, batch['name'])
    for n, mine in batch['episodes'].items():
        job = batch.get('now', {}).get(n) if alive else None
        if job:
            text = f"{STAGES[job['step']]}, {(time.time() - job['since']) / 60:.0f} min so far"
        elif mine.get('stopped'):
            text = f"stopped: {mine['stopped']}"
        elif mine.get('finished'):
            text = f"review movie ready, {mine['finished']['seconds']:.1f} s"
        elif mine.get('wait_until', 0) > time.time():
            text = f"waits {(mine['wait_until'] - time.time()) / 60:.0f} min before the next try"
        else:
            step = stage(place, int(n), mine)
            text = {'write': 'not started', 'plan': 'script ready, the brief comes next', 'build': 'brief ready, waits for its turn'}[step]
        out.append(f'Part {n}: {text}')
    return out


def standing(place, name):
    """The state of a batch in one word: planning, planned, running, interrupted, incomplete or finished."""
    batch = plans.load(place, name)
    if running(place, name):
        return batch, 'running'
    if batch['state'] == 'started':
        return batch, 'interrupted'
    if batch['state'] == 'finished' and any(m.get('stopped') for m in batch['episodes'].values()):
        return batch, 'incomplete'
    return batch, batch['state']


def watch(place, name, minutes):
    """Come back as soon as an episode moves on, the batch ends or the time is up."""
    end_at = time.monotonic() + minutes * 60
    if not plans.load(place, name):
        raise Problem(f'There is no batch {name}.')

    def steps():
        batch, word = standing(place, name)
        return word, [(n, bool(m.get('finished')), bool(m.get('stopped')), (batch.get('now', {}).get(n) or {}).get('step')) for n, m in batch['episodes'].items()]

    first = steps()
    while time.monotonic() < end_at and first[0] == 'running' and steps() == first:
        time.sleep(min(TICK, 5))
    return standing(place, name)
