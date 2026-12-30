"""The review packet: what Corner measured on one exact movie, kept apart from anybody's opinion of it.

checks/review-packet.json and .md are generated from the checked candidate and its evidence.
checks/review-notes.txt belongs to the filmmaker, under a heading that names the movie it
describes. Neither one is an approval.
"""
import json
from pathlib import Path
import re

from . import attempts, card, contracts, hearing, movie, ratchet, series, verifyplan
from .config import Layout
from .dialogue import flagged
from .errors import CornerError, RefusedError
from .util import owned, place, sha256_file

NOTES = 'review-notes.txt'
DATA = 'review-packet.json'
PAGE = 'review-packet.md'
HEADING = '## Candidate '
MEASURES = dict(LUFS='loudness', dBTP='peak', max_lag_samples='sync lag', min_correlation='sync match',
                zero_motion_noncut_frames='still frames', internal_width='render width', map_taps='map samples')
SETTLED = 12
LIMITS = ('Performance, humour, pacing, music and story are judgments. No check makes them.',
          'Automatic gaze and reach checks sample visible frames. A wrist on target cannot prove fingertip contact.',
          'A sweep can check different pairs on different frames. A steady grip is sampled every 15 frames. '
          'Check critical handoffs and landings on the exact frame.')


def sections(text):
    """(SHA-256, words) for every heading of a notes file, in order. Words above the first heading name no movie."""
    rows = [('', [])]
    for line in text.splitlines():
        if line.startswith(HEADING):
            rows.append((line.removeprefix(HEADING).strip(), []))
        else:
            rows[-1][1].append(line)
    return [(sha, '\n'.join(words).strip()) for sha, words in rows]


def notes(layout, sha):
    """The filmmaker's words about this movie, without notes on any other one."""
    path = contracts.local(layout.checks, NOTES)
    text = path.read_text(errors='replace') if path.is_file() else ''
    return '\n'.join(words for name, words in sections(text) if name == sha and words)


def open_notes(layout, sha):
    """Add this movie's heading once. Notes about earlier movies stay as they are."""
    path = contracts.local(layout.checks, NOTES)
    text = path.read_text(errors='replace') if path.is_file() else ''
    if HEADING + sha in text.splitlines():
        return
    with path.open('a') as out:
        out.write(('' if not text else '\n' if text.endswith('\n') else '\n\n') + HEADING + sha + '\n')
        owned(path, layout.checks)


def _evidence(layout):
    path = layout.checks/'evidence-index.json'
    return dict(path=path.relative_to(layout.root).as_posix(), sha256=sha256_file(path))


def saved(layout, sha):
    """The packet on disk when it still describes this movie and its evidence, or None."""
    try:
        data = json.loads(contracts.read(contracts.local(layout.checks, DATA)))
        page = contracts.read(contracts.local(layout.checks, PAGE)).decode()
        same = _evidence(layout)
        if (data['candidate']['sha256'] == sha and page == render(data)
                and all(data['evidence'][key] == value for key, value in same.items())):
            return data
    except (CornerError, OSError, ValueError, KeyError, TypeError):
        pass
    return None


def problems(layout, n, sha):
    """(key, message) for everything still missing before the owner is asked about this movie."""
    found = []
    wrong = card.problems(layout, n)
    if wrong:
        found.append(('card-unfinished', f'{layout.relative}/EPISODE.md needs its story facts: ' + '. '.join(wrong)))
    if not notes(layout, sha):
        found.append(('notes-missing', f'{layout.relative}/checks/{NOTES} has nothing under "{HEADING}{sha}"'))
    if saved(layout, sha) is None:
        found.append(('packet-stale', f'{layout.relative}/checks/{PAGE} does not describe this movie and its evidence'))
    return found


def insist(layout, n, sha):
    """Refuse unless the card, the notes and the packet all belong to this movie."""
    found = problems(layout, n, sha)
    if found:
        raise RefusedError('not ready for the owner: ' + '. '.join(message for _, message in found),
                           next_hint=f'corner evidence {n} --packet')


def _plan(root, n, cfg):
    cfg = {**cfg, 'verify': {**cfg['verify'], 'script_command': ['sh', Layout(root).relative + '/run', '{script}']}}
    return verifyplan.build(cfg, root, n, list(verifyplan.GROUPS))['steps']


def _comparison(root, n, current):
    try:
        base, facts = series.comparison(root, n)
    except (CornerError, OSError, ValueError, KeyError, TypeError) as exc:
        return dict(part=None, why=f'the comparison failed, {exc}', passed_over=[])
    return dict(facts, difference=ratchet.difference(current, base)) if base else facts


def _previous(layout, sha, cfg):
    """What changed since the cut this one replaced, or why that is unknown."""
    try:
        old = movie.earlier(layout.next, sha, layout.candidate)
        if old is None:
            return None
        board = movie.read(layout.next/'shots.json')
        found = movie.changes(layout.candidate, sha, old, sha256_file(old), movie.shots(board), board['frames'],
                              Path(cfg['limits']['cache_dir'])/'review')
        found.pop('hash_lists_reused')
        return dict(path=old.relative_to(layout.root).as_posix(), sha256=sha256_file(old), **found)
    except (CornerError, OSError, ValueError, KeyError, TypeError) as exc:
        return dict(unknown=str(exc)[:200])


def _sights(samples):
    """Declared looks by who and at what, each with its frames and widest miss."""
    rows = {}
    for sample in samples or []:
        row = rows.setdefault((sample['actor'], sample['at']), dict(
            actor=sample['actor'], at=sample['at'], frames=[], worst=0, limit=sample['limit']))
        row['frames'].append(sample['frame'])
        row['worst'] = round(max(row['worst'], sample['angle']), 1)
        row['limit'] = max(row['limit'], sample['limit'])
    return list(rows.values())


def _coverage(layout):
    """Frames, shots, people, pairs and lines the automatic reviews actually looked at."""
    def report(name):
        return json.loads(contracts.read(contracts.local(layout.checks, name)))

    checks, matched, eyes, acting, texts = (
        report(name + '.json') for name in ('checks', 'matched', 'eyes', 'performance', 'subtitles'))
    clearance = report('clearance.json')
    lips = acting['lines'] if isinstance(acting['lines'], dict) else {}
    seen, left_out = clearance.get('visible') or {}, clearance.get('skipped') or {}
    watched = eyes.get('watched') or {}
    behind = acting.get('covered') or []
    return dict(
        matched=sorted(map(int, matched['frames'])),
        held=checks.get('intentional_holds') or [], still=matched.get('still') or [],
        poses=report('poses/validation.json')['poses'],
        eyes=[dict(shot=shot, who=watched.get(shot), frames=len(rows))
              for shot, rows in (eyes.get('measurements') or {}).items()], unwatched_eyes=eyes.get('unwatched') or {},
        lips={line: row['samples'] for line, row in lips.items()},
        unseen_faces=acting.get('hidden') or {}, covered_lips=behind, covered_eyes=eyes.get('covered') or [],
        offscreen_lines=[line for line in checks.get('offscreen_lines') or [] if line not in (*lips, *behind)],
        subtitles=len(texts['cues']),
        sights=_sights(report('sightlines.json').get('samples')),
        clearance=dict(frames=clearance.get('frames', 0), floor=clearance.get('floor'),
                       figures={who: row['on'] for who, row in (clearance.get('figures') or {}).items()},
                       pairs=clearance.get('declared') or [],
                       not_measured={who: why for who, why in left_out.items() if who in seen}))


def _listening(layout, sha):
    """Every question asked about this exact movie, and the lines nobody asked about."""
    lines = json.loads(contracts.read(layout.checks/'audio-review.json'))['lines']
    found = hearing.about(layout.next, sha, [row['id'] for row in lines], hearing.sound(layout.candidate))
    return dict(never=found['never'], answers=[hearing.describe(row, sha) for row in found['rows']])


def _history(layout, index):
    """How many rounds of checks came before this, and what they found that is settled now."""
    rows, now = attempts.rounds(layout), attempts.sweep(layout)
    return dict(rounds=len(rows), settled=attempts.settled(rows, index, now) if rows and now else [])


def collect(root, n, cfg, index):
    """Every fact in the packet, read from reports that the current evidence covers."""
    layout = Layout(root)
    checks, render_report = ratchet.candidate_record(layout, n)
    measured, _ = ratchet.measure(checks, render_report, n)
    sha = measured['sha256']
    contracts.insist(index['sha256'] == sha, 'the evidence belongs to another movie')
    plan = _plan(root, n, cfg)
    speech = json.loads(contracts.read(layout.checks/'audio-review.json'))
    return dict(
        packet=1, episode=n, title=card.read(contracts.read(layout.card).decode(), n)[0],
        candidate=dict(path=layout.candidate.relative_to(layout.root).as_posix(), sha256=sha,
                       bytes=layout.candidate.stat().st_size, frames=measured['frames'],
                       seconds=round(measured['seconds'], 3), shots=measured['shots'], lines=measured['lines']),
        evidence=dict(_evidence(layout), verified=index['verified'], passed=index['passed'],
                      skipped={step['name']: step['skip'] for step in plan if step['skip']},
                      own=verifyplan.own(layout.next)),
        measurements={key: measured[key] for key in ('LUFS', 'dBTP', 'max_lag_samples', 'min_correlation')},
        warnings=index.get('warnings', []),
        speech=[{key: row.get(key) for key in ('id', 'text', 'heard', 'reasons')}
                for row in flagged(speech, measured["frames"])],
        comparison=_comparison(root, n, measured), previous=_previous(layout, sha, cfg), coverage=_coverage(layout),
        listening=_listening(layout, sha), history=_history(layout, index))


def _numbers(values, width=12):
    shown = ', '.join(map(str, values[:width]))
    return shown + (f' and {len(values)-width} more' if len(values) > width else '')


def _stretches(on):
    return _numbers([f'{a} to {b}' if a != b else str(a) for a, b in on], 4)


def _pair(row):
    allowed = f', up to {1000 * row["allow"][1]:g} mm allowed' if row['allow'][1] else ''
    return f'{row["first"]} and {row["second"]} (frames {_stretches(row["on"])}{allowed})'


def _beside(facts):
    if facts['part'] is None:
        return f'No released film to compare with, {facts["why"]}.'
    moved = ', '.join(f'{MEASURES[key]} {value:+g}' for key, value in facts['difference'].items() if abs(value) >= .001)
    return f'Beside Part {facts["part"]}, {facts["why"]}: ' + (moved or 'the same measurements') + '.'


def _since(old, total):
    if old is None:
        return 'No earlier candidate was kept for this film.'
    if 'unknown' in old:
        return f'The change since the last cut could not be measured, {old["unknown"]}.'
    ids = old['changed_shots']
    shots = f'{len(ids)} of {total} shots' if len(ids) > 8 else 'shots ' + ', '.join(ids) if ids else 'no shot'
    return (f'Since the last cut, {old["sha256"][:12]}: {old["changed_frames"]} frames differ in {shots}, '
            f'{"the sound changed" if old["audio_changed"] else "the sound is the same"}.')


def _covered(facts):
    clear = facts['clearance']
    ground = 'from craft.floor' if clear['floor'] == 'function' else f'at {clear["floor"] or 0:g} m'
    lines = [f'{len(facts["matched"])} frames of the movie matched a fresh render: {_numbers(facts["matched"])}.',
             *(f'{row["shot"]} holds still on purpose from frame {row["start"]} to {row["end"]}: '
               f'{str(row["why"]).rstrip(".")}.' for row in facts['held']),
             *([f'Still stretches compared with fresh renders, which are just as still: '
                + ', '.join(f'{row["shot"]} {row["start"]} to {row["end"]}' for row in facts['still']) + '.']
               if facts['still'] else []),
             *([f'All {facts["subtitles"]} subtitles were read back from the movie on every one of their frames.']
               if facts['subtitles'] else []),
             f'{facts["poses"]} poses were opened in Blender.',
             'Eyes were measured in ' + (', '.join(
                 f'{row["shot"]} ({row["who"] or "one person"}, {row["frames"]} frames)' for row in facts['eyes'])
                 or 'no shot') + '.',
             *(f'{row["actor"]} looks at {row["at"]}, at most {row["worst"]:g} degrees off with {row["limit"]:g} '
               f'allowed, on frames {_numbers(row["frames"])}.' for row in facts['sights']),
             'Lips were compared with the sound for ' + (', '.join(facts['lips']) or 'no line') + '.']
    if clear['figures']:
        lines.append(f'Feet, seams and mesh faults were measured with the ground {ground}: ' + ', '.join(
            f'{who} (frames {_stretches(on)})' for who, on in clear['figures'].items()) + '.')
    if clear['pairs']:
        lines.append('Pairs checked for passing through each other: ' + _numbers(list(map(_pair, clear['pairs']))) + '.')
    return lines


def _substitute(why, passed):
    """Whether the tests named as a stand-in really ran."""
    names = re.findall(r'\btest_\w+', str(why))
    return ''.join(f'. {name} {"passed on this movie" if name in passed else "did not run"}' for name in names)


def _uncovered(facts, passed):
    lines = [f'No face to check in {shot}: {str(why).rstrip(".")}.' for shot, why in facts['unseen_faces'].items()]
    for key, rest in (('covered_lips', 'Lips behind a subtitle, so not compared'),
                      ('covered_eyes', 'Eyes behind a subtitle, so not measured')):
        if facts[key]:
            lines.append(f'{rest}: ' + ', '.join(facts[key]) + '.')
    if facts['offscreen_lines']:
        lines.append('Spoken off screen, so no lips to compare: ' + ', '.join(facts['offscreen_lines']) + '.')
    lines += [f'Nobody\'s eyes were measured in {shot}, which shows {" and ".join(cast)}. PRINCIPAL in craft.py '
              'names whose to check.' for shot, cast in facts['unwatched_eyes'].items()]
    if not facts['sights']:
        lines.append('No gaze samples were recorded against a target.')
    lines += [f'{who} was left out of the check of feet and seams: {str(why).rstrip(".")}{_substitute(why, passed)}.'
              for who, why in facts['clearance']['not_measured'].items()]
    if not facts['clearance']['pairs']:
        lines.append('No pairs were checked for crossings.')
    return lines + list(LIMITS)


def _earlier(facts):
    """Findings of earlier rounds, the latest at the end, with the cut they belong to."""
    rows = []
    for row in facts['settled'][-SETTLED:]:
        when = f'Round {row["last"]}' if row['first'] == row['last'] else f'Rounds {row["first"]} to {row["last"]}'
        which = f', movie {row["movie"][:12]}' if row['movie'] else f', commit {row["commit"][:7]}' if row['commit'] else ''
        rows.append(f'{when}{which}: {row["what"].rstrip(".")}. {row["how"]}')
    left = len(facts['settled']) - len(rows)
    return ([f'{left} older ones are in checks/{attempts.NAME}.'] if left else []) + rows


def _own(checks):
    parts = [f'{label} {", ".join(names)}' for label, names in (
        ('tests', checks['tests']), ('rule files', checks['rules']), ('hooks in craft.py', checks['hooks'])) if names]
    return 'This film adds its own ' + ', '.join(parts) + '.' if parts else 'This film adds no checks of its own.'


def _speech(rows):
    return [f'{row["id"]}: "{row["text"]}"' + (f', heard as "{row["heard"]}"' if row['heard'] else '')
            + f' ({", ".join(row["reasons"])})' for row in rows]


def render(data):
    """The readable page. It holds nothing that is not in the data."""
    film, proof = data['candidate'], data['evidence']
    sound = data['measurements']

    def bullets(rows, empty):
        return [f'- {row}' for row in rows] or [empty]

    lines = [f'# Part {data["episode"]} • {data["title"] or "no title yet"} • review packet', '',
             'Corner wrote this page from the checked movie. Do not edit it.',
             f'The filmmaker\'s own view is in {NOTES}, under the same SHA-256.', '',
             '## The movie', f'`{film["path"]}`', f'SHA-256 `{film["sha256"]}`',
             f'{film["frames"]} frames, {film["seconds"]:.3f} seconds, {film["shots"]} shots, '
             f'{film["lines"]} spoken lines, {film["bytes"]} bytes', '',
             '## Checks', f'{len(proof["passed"])} passed on this exact movie, {proof["verified"]}: '
             + ', '.join(proof['passed']) + '.', _own(proof['own'])]
    if proof['skipped']:
        lines.append('Not run: ' + ', '.join(f'{name} ({why})' for name, why in proof['skipped'].items()) + '.')
    lines += [f'Sound {sound["LUFS"]:g} LUFS, peak {sound["dBTP"]:g} dBTP, picture and sound apart by at most '
              f'{sound["max_lag_samples"]} samples.', '',
              '## Beside other cuts', _beside(data['comparison']), _since(data['previous'], film['shots']), '',
              '## Still open', *bullets([f'{row["check"]}: {row["message"]}' for row in data['warnings']],
                                        'The checks left no warnings.'), '',
              '## Lines to listen to', *bullets(_speech(data['speech']), 'The transcription found nothing to question.'),
              '', '## What the listener said', hearing.LIMITS,
              *bullets(data['listening']['answers'], 'Nobody asked it about this movie.')]
    if data['listening']['never']:
        lines.append('Never asked about by name: ' + ', '.join(data['listening']['never']) + '.')
    lines += ['', '## What the checks looked at', *bullets(_covered(data['coverage']), ''), '',
              '## What they did not', *bullets(_uncovered(data['coverage'], proof['passed']), ''), '',
              '## Found earlier and settled since', f'On record: {attempts.count(data["history"]["rounds"])}.',
              *bullets(_earlier(data['history']), 'None of them found anything that is gone now.')]
    return '\n'.join(lines) + '\n'


def _store(layout, data):
    for name, text in ((PAGE, render(data)), (DATA, json.dumps(data, indent=1) + '\n')):
        contracts.local(layout.checks, name)
        place(layout.checks, name, text.encode(), replace=True)


def write(root, n, cfg, index):
    """Generate the packet for the current candidate and open its notes."""
    layout = Layout(root)
    data = json.loads(json.dumps(collect(root, n, cfg, index)))
    _store(layout, data)
    open_notes(layout, data['candidate']['sha256'])
    return data


def refresh(layout):
    """Bring the listener's part of a finished packet up to date. A release that has started keeps what was approved."""
    if not layout.candidate.is_file() or (layout.release/'state.json').exists():
        return
    data = saved(layout, sha256_file(layout.candidate))
    if data:
        _store(layout, dict(data, listening=_listening(layout, data['candidate']['sha256'])))


def brief(layout, data):
    """The packet in a few lines for a terminal, with what is still missing."""
    film, n = data['candidate'], data['episode']
    sound = data['measurements']
    lines = [f'Part {n} • {film["path"]}', f'SHA-256 {film["sha256"]}',
             f'{film["frames"]} frames, {film["seconds"]:.3f} s, {film["shots"]} shots, {film["lines"]} lines • '
             f'{len(data["evidence"]["passed"])} checks passed {data["evidence"]["verified"]}',
             f'{sound["LUFS"]:g} LUFS, {sound["dBTP"]:g} dBTP • ' + _beside(data['comparison']),
             _since(data['previous'], film['shots'])]
    lines += [f'Still open • {row["check"]}: {row["message"]}'[:200] for row in data['warnings'][:3]]
    if data['speech']:
        lines.append(f'corner review {n} --speech to hear ' + ', '.join(row['id'] for row in data['speech'])[:160])
    lines += ['Missing • ' + message for _, message in problems(layout, n, film['sha256'])]
    lines.append(f'Packet {layout.relative}/checks/{PAGE}')
    return lines
