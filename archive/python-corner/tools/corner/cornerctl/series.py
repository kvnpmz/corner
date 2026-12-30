"""What each part number means right now, and which film is a fair comparison.

The owner names every episode. Nothing here picks a number, and no film has to exist
before another can be planned, made or released.
"""
import os
import re

from . import contracts
from .config import Layout
from .errors import CornerError, RefusedError

FIRST_COMPARABLE = 15
PART = re.compile(r'part([1-9][0-9]*)')
OPEN = ('free', 'planned', 'interrupted')


def delivered(root):
    """Released part numbers, lowest first."""
    names = (PART.fullmatch(p.stem) for p in Layout(root).films.glob('part*.mp4'))
    return sorted(int(m[1]) for m in names if m)


def live(root):
    """Part numbers with a slot under episodes/, lowest first."""
    folder = Layout(root).root/'episodes'
    names = (PART.fullmatch(p.name) for p in folder.glob('part*') if p.is_dir())
    return sorted(int(m[1]) for m in names if m)


def state(root, n):
    """(word, sentence, next command) for a part number.

    free, planned and interrupted can still be claimed. production, releasing, released
    and taken cannot.
    """
    root = Layout(root).root
    slot = root/f'episodes/part{n}'
    names = sorted(p.name for p in slot.iterdir()) if slot.is_dir() and not slot.is_symlink() else []
    look = f'corner status {n}'
    if os.path.lexists(root/f'films/part{n}.mp4'):
        if 'EPISODE.md' in names:
            return 'releasing', f'Part {n} has a film and an unfinished release', f'corner release {n} --status'
        return 'released', f'Part {n} is already released', look
    for path in (root/f'films/part{n}.md', root/f'films/part{n}.checks.json',
                 contracts.workspace(root)/f'archive/corner/part{n}'):
        if os.path.lexists(path):
            return 'taken', f'Part {n} is already taken by {path}', look
    old = contracts.local(root, 'next/EPISODE.md')
    if old.exists() and contracts.heading(old) == n:
        return 'taken', f'Part {n} is already taken by next/EPISODE.md, the retired layout', look
    if slot.is_symlink() or slot.exists() and not slot.is_dir():
        return 'taken', f'Part {n} is a linked destination, inspect {slot}', look
    if not names:
        return 'free', f'Part {n} is free', f'corner prompt plan {n}'
    ours = ('EPISODE.md' in names or 'contract.toml' in names) and '.fork.json' not in names
    if not ours and any(p.is_symlink() for p in slot.iterdir()):
        return 'taken', f'Part {n} holds a linked destination, inspect {slot}', look
    if '.fork.json' in names:
        return ('interrupted', f'Part {n} has an interrupted installation, the same command finishes it',
                f'corner fork {n}')
    if names == ['PROMPT.md']:
        return 'planned', f'Part {n} has a saved brief and no production', f'corner prompt produce {n}'
    if ours:
        return 'production', f'Part {n} is already in production', f'corner status {n} --resume'
    return ('taken', f'Part {n} is already taken, corner did not create {", ".join(names[:4])} in {slot}', look)


def insist_unapproved(layout, n):
    """An approved film is never rebuilt, so refuse and name the command that shows where its release stands."""
    if any(os.path.lexists(p) for p in (layout.release/'state.json', layout.release/'approval.json',
                                        layout.next/'release/approval.json')):
        raise RefusedError(f'release already started for Part {n}, so its movie and sources stay as they are',
                           next_hint=f'corner release {n} --status')


def comparison(root, n, chosen=None):
    """(measurements or None, facts) for the released film Part n is measured against.

    A film whose evidence cannot be verified is passed over and named. Nothing waits for a
    film that does not exist yet.
    """
    from .ratchet import baseline
    ready = [k for k in delivered(root) if k >= FIRST_COMPARABLE and k != n]
    if chosen is not None:
        if chosen not in ready:
            raise RefusedError(f'Part {chosen} is not a released film with comparable measurements, choose from '
                               + (', '.join(map(str, ready)) or 'none yet'))
        return baseline(root, chosen), dict(part=chosen, why='chosen with --against', passed_over=[])
    earlier = sorted((k for k in ready if k < n), reverse=True)
    passed_over = []
    for k in earlier + [k for k in ready if k > n]:
        try:
            record = baseline(root, k)
        except (CornerError, OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            passed_over.append(dict(part=k, why=str(exc)[:200]))
            continue
        why = 'the nearest earlier release' if k < n else 'the nearest later release, nothing earlier is comparable'
        if passed_over:
            why += ' with evidence that verifies'
        return record, dict(part=k, why=why, passed_over=passed_over)
    return None, dict(part=None, why='no released film has comparable measurements', passed_over=passed_over)
