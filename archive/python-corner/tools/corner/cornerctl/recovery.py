"""What is true about one film right now, and what may safely be done about a failure.

The same failure needs different advice at different moments. A film whose release has begun is never
rebuilt, a job that is running is joined and not started twice, an interrupted delivery carries on with
the SHA-256 the owner approved, and a film from other production rules is left alone. Nothing here
writes, and nothing here can stand in for the owner's yes.
"""
import json
import os
from pathlib import Path
import tomllib

from . import contracts, jobs, repairs, series
from .config import Layout
from .errors import CornerError
from .production import wiring
from .util import SHA_RE, records, sha256_file

WITHDRAW = (' Only the owner can take an approval back. If they do, corner release {n} --withdraw --sha {sha} keeps the '
            'record and reopens the film.')
CLOSED = ('verified', 'withdrawn')
RESUMES = ('release-started', 'delivery-incomplete')
CARD = 'card-unfinished'


def approved(layout):
    """The SHA-256 in the release state, or None. It proves nothing about who said yes."""
    try:
        steps = json.loads((layout.release/'state.json').read_bytes())['steps']
        sha = str(steps['approve']['approved_sha256']).lower()
        return sha if SHA_RE.match(sha) else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def journal(layout, n):
    """The last recorded step of this film's delivery as (step, SHA-256), or None before one began."""
    rows = records(contracts.workspace(layout.root)/f'archive/corner-releases/part{n}.jsonl')
    return (rows[-1].get('step'), rows[-1].get('sha')) if rows else None


def _contract(root, n):
    """(name on the stamp, known to this Corner, why Corner refuses the film's files or None)."""
    path = contracts.slot(root, n)/'contract.toml'
    try:
        stamp = tomllib.loads(contracts.read(path).decode())
        known = stamp == contracts.identity(n)
    except (CornerError, OSError, ValueError) as exc:
        return None, not os.path.lexists(path), str(exc)
    try:
        wiring(Layout(root), n)
        return stamp.get('contract'), known, None
    except (CornerError, OSError, ValueError) as exc:
        return stamp.get('contract'), known, str(exc)


def trouble(now):
    """The known failure behind files that Corner refuses, or None. Until it is repaired every command that works
    on the film stops there. A delivery moves the files away itself, so it has none."""
    if not now['wiring'] or now['delivery']:
        return None
    if not now['known']:
        return repairs.BY_KEY['contract-unknown']
    return next((e for e in repairs.match(now['wiring']) if e.probe in ('wrapper', 'engine')), repairs.BY_KEY['wiring-changed'])


def hint(cfg, root, n, text):
    """(command, sentence) for a failure that just happened. No command and no sentence when it is not a known one."""
    entry = next((e for e in repairs.match(text) if e.key != 'traceback'), None)
    if not entry:
        return None, ''
    commands, _, stop = advise(entry, situation(cfg, root, n), root)
    return (commands[0] if commands else None), f'Stop, {stop}' if stop else ''


def situation(cfg, root, n):
    """Everything advice depends on, read from disk."""
    root = Path(root).resolve()
    contracts.select(root, n)
    layout = Layout(root)
    word, why, following = series.state(root, n)
    now = dict(episode=n, state=word, why=why, next=following, contract=None, known=True, wiring=None, candidate=None,
               approved=None, delivery=None, job=None if os.environ.get('CORNER_JOB_LOG') else jobs.last(cfg, root, n))
    delivery = journal(layout, n)
    if delivery and delivery[0] not in CLOSED:
        now['delivery'] = dict(step=delivery[0], sha=delivery[1])
    if word in ('production', 'releasing'):
        now['contract'], now['known'], now['wiring'] = _contract(root, n)
        now['approved'] = approved(layout)
        now['candidate'] = sha256_file(layout.candidate) if layout.candidate.is_file() else None
        if (layout.release/'state.json').exists() or now['delivery']:
            now['state'] = 'releasing'
    elif word == 'released':
        from .durable import complete
        try:
            complete(layout, n)
        except (CornerError, OSError, ValueError, KeyError) as exc:
            now.update(state='releasing', why=f'Part {n} has a film, but its release is not complete: {exc}')
    return now


def running(now):
    return bool(now['job'] and now['job']['state'] == 'running')


def reopen(now):
    """How the owner can take the approval back, or nothing once delivery has begun."""
    return WITHDRAW.format(n=now['episode'], sha=now['approved']) if now['approved'] and not now['delivery'] else ''


def carry_on(now):
    """(command, sentence) for a film whose release has begun, or (None, why it must stop)."""
    n, begun, sha = now['episode'], now['delivery'], now['approved']
    if begun:
        return (f'corner release {n} --sha {begun["sha"]}',
                f'The delivery stopped after "{begun["step"]}". The same command with the same SHA-256 carries on.')
    if not sha:
        return f'corner release {n} --status', 'The release has begun and no movie is approved yet.'
    if sha != now['candidate']:
        there = f'{now["candidate"][:12]} is there now' if now['candidate'] else 'it is gone'
        return None, f'tell the owner that they approved {sha[:12]} and {there}.' + reopen(now)
    return (f'corner release {n} --sha {sha}',
            'The owner approved exactly this file, and the same command carries on where the release stopped. If it refuses '
            'again, stop and tell the owner what it says.')


def sentence(now):
    """The film's state in one line."""
    if now['state'] != 'releasing' and now['state'] != 'production':
        parts = [now['why']]
    else:
        parts = [f'Part {now["episode"]} is in {"release" if now["state"] == "releasing" else "production"}',
                 f'rules {now["contract"] or "unknown"}' + ('' if now['known'] else ', not the ones enforced here'),
                 f'movie {now["candidate"][:12]}' if now['candidate'] else 'no review movie']
        if now['approved']:
            parts.append(f'approved {now["approved"][:12]}')
    if now['job']:
        parts.append(jobs.describe(now['job']))
    return ' • '.join(parts)


def advise(entry, now=None, root='/workspace/archive/python-corner/corner', fixes=None, live=False):
    """(commands, note, stop) for one known failure, in the state this film is in.

    live says the failure was just seen in this film. Then the release command would only refuse again, and
    since nobody may repair an approved film, the owner has to hear about it.
    """
    vals = repairs.values(now and now['episode'], root)
    commands = [repairs.fill(text, vals) for text in (entry.fixes if fixes is None else fixes)]
    note, stop = repairs.fill(entry.note, vals), repairs.fill(entry.stop, vals)
    if now is None:
        return commands, note, stop
    if running(now) and (not entry.anytime or entry.key == 'job-running'):
        return [now['job']['command']], f'{jobs.describe(now["job"])}. This command joins it, let it finish first.', ''
    if now['state'] == 'releasing' and (not entry.anytime or entry.key in RESUMES):
        command, why = carry_on(now)
        if not command:
            return [], '', why
        if entry.key == CARD and not now['delivery']:
            return [command], note + ' An approval does not cover the card, so the same command carries on afterwards.', ''
        if live and not stop and entry.key not in RESUMES:
            stop = f'tell the owner that {repairs.fill(entry.title, vals)}. ' + repairs.UNTOUCHED
        return ([], '', stop + reopen(now)) if stop else ([command], why, '')
    if entry.anytime:
        return commands, note, stop
    if now['state'] == 'released':
        return [now['next']], 'The film is released. Nothing is waiting for a repair.', ''
    if now['state'] != 'production':
        return [now['next']], '', ''
    if not now['known']:
        other = repairs.BY_KEY['contract-unknown']
        return [], repairs.fill(other.cause, vals) + '.', repairs.fill(other.stop, vals)
    return commands, note, stop
