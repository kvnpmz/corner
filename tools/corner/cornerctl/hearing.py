"""What was asked about a film's sound and what came back, on record for the exact file it was about.

checks/listening.jsonl gets a line for every spoken line or moment somebody asked about. An answer is
new, or saved from the same question about the same sound, and it can leave the question open. When
nobody could listen, the line says why. It is advice in every case and never passes or fails a film.
A cut whose sound is stored byte for byte like an earlier cut's keeps the answers about that one.
"""
import hashlib
from pathlib import Path
import re
import subprocess

from .listening import SAME, UNSURE
from .util import append, iso_utc, records, sha256_file

NAME = 'listening.jsonl'
LIMITS = 'The listener hears one mixed-down channel and gives an opinion. It cannot judge stereo, acting or taste.'


def film(root, path):
    """The number of the film in production that holds this file, or None."""
    base = Path(root)/'episodes'
    parts = Path(path).relative_to(base).parts if Path(path).is_relative_to(base) else ()
    found = re.fullmatch(r'part([1-9]\d*)', parts[0]) if len(parts) > 1 else None
    return int(found[1]) if found else None


def sound(path):
    """A digest of a movie's stored sound and its timing, or None when the file is not a movie with sound."""
    if Path(path).suffix != '.mp4':
        return None
    proc = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-map', '0:a:0', '-c', 'copy', '-f', 'framehash',
                           '-hash', 'sha256', '-'], stdin=subprocess.DEVNULL, capture_output=True)
    return hashlib.sha256(proc.stdout).hexdigest() if proc.returncode == 0 else None


def outcome(report):
    """answered, unsure or identical. Hearing no difference, or not being able to tell, settles nothing."""
    if report['verdict'] == 'identical samples':
        return 'identical'
    return 'unsure' if report['tally'] and report['verdict'] in (None, SAME, UNSURE) else 'answered'


def spoken(report):
    """One question's result in a few words."""
    if report['verdict']:
        return report['verdict']
    return ' / '.join(f"{a['order']}: {a['heard']}" if len(a['order']) > 1 else a['heard'] for a in report['answers'])


def note(slot, clips, reports=(), says=(), line=None, error=None):
    """Add one request to the film's record. A release that has started stays exactly as it was approved."""
    checks = Path(slot)/'checks'
    if not checks.is_dir() or (checks/'release/state.json').exists():
        return False
    digests = {path: dict(file=sha256_file(path), sound=sound(path)) for path in {clip.path for clip in clips}}
    states = {outcome(r) for r in reports}
    append(checks/NAME, dict(
        at=iso_utc(), line=line, error=error and str(error)[:300],
        clips=[dict(path=str(c.path), **digests[c.path], start=c.start, end=c.end, samples=c.sha256) for c in clips],
        state='unavailable' if error else next(s for s in ('unsure', 'answered', 'identical') if s in states),
        fresh=any(not a['reused'] for r in reports for a in r['answers']),
        says=list(says) or [spoken(r) for r in reports],
        answers=[dict(question=r['question'], verdict=r['verdict'], heard=[a['heard'] for a in r['answers']],
                      at=max((a['at'] for a in r['answers']), default=None)) for r in reports]))
    return True


def about(slot, sha, lines, heard=None):
    """What is on record for one exact movie, oldest first, and which of these lines nobody ever asked about.

    A repeated question replaces its earlier answer. A failed attempt never hides an answer that came before it.
    Answers about another cut with the same sound, heard, count too and are marked.
    """
    kept = {}
    for row in records(Path(slot)/'checks'/NAME):
        if not any(clip['file'] == sha for clip in row['clips']):
            if row['error'] or not heard or not any(clip.get('sound') == heard for clip in row['clips']):
                continue
            row = dict(row, earlier=True, clips=[dict(c, file=sha) if c.get('sound') == heard else c for c in row['clips']])
        asked = tuple(a['question'] for a in row['answers'])
        key = (row['line'], asked) if row['line'] else (str([(c['path'], c['start'], c['end']) for c in row['clips']]), asked)
        if row['error'] and any(known[0] == key[0] and not old['error'] for known, old in kept.items()):
            continue
        for known in [k for k, old in kept.items() if k == key or k[0] == key[0] and old['error']]:
            del kept[known]
        kept[key] = row
    asked = {row['line'] for row in kept.values() if not row['error']}
    return dict(rows=list(kept.values()), never=[name for name in lines if name not in asked])


def where(row, sha):
    """The line, or the moment in the movie, that a request was about."""
    if row['line']:
        return row['line']
    names = []
    for clip in row['clips']:
        name = 'this movie' if clip['file'] == sha else Path(clip['path']).name
        names.append(name if clip['end'] is None else f'{name} {clip["start"]:g} to {clip["end"]:g} s')
    return ' beside '.join(names)


def describe(row, sha):
    """One request in one line, with how much its answer is worth."""
    if row['error']:
        return f'{where(row, sha)}: nobody could listen, {row["error"].rstrip(".")}.'
    kind = dict(answered='', identical='nothing was asked, the samples are identical',
                unsure='it left the question open' if len(row['answers']) == 1 else 'it left part of this open')[row['state']]
    age = '' if row['state'] == 'identical' else 'new answer' if row['fresh'] else 'saved answer to the same question and sound'
    question = '' if row['line'] and len(row['answers']) != 1 else f' "{row["answers"][0]["question"]}"'
    said = ', '.join(str(text).rstrip('.') for text in row['says'])
    cut = 'about an earlier cut with exactly this sound' if row.get('earlier') else ''
    return f'{where(row, sha)}:{question} {said} ({", ".join(filter(None, (age, cut, kind)))}).'
