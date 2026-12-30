"""Choose the lines worth hearing, and make a local listening page from the exact encode soundstage.listen reviewed.

flagged is the one place that decides which lines need an ear. The page, the packet, status and the
evidence report all use it, so a line with nothing but a long pause is never left out of one of them.
"""
from difflib import SequenceMatcher
import hashlib
from html import escape
import io
import re
import wave

from . import hearing, listening, movie
from .errors import CornerError, RefusedError, UsageError
from .util import sha256_file

RATE = 48000
LINE = 'This is one line from a film: "{}" '
BROKEN = LINE + 'Is a word broken by a dropout, a stutter or a click?'
PAUSED = LINE + 'Is there a pause that breaks a phrase where a speaker would not normally pause?'


def _wav(pcm):
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as out:
        out.setparams((2, 2, RATE, 0, 'NONE', ''))
        out.writeframes(pcm)
    return buf.getvalue()


def because(row):
    """A flagged line with its reasons."""
    return f"{row['id']} ({', '.join(row['reasons'])})"


def understood(row):
    """The transcriber wrote down the words of the script, at once or on its second try with silence around the line."""
    return bool(row.get('wordsMatch') or row.get('paddedMatch'))


def flagged(report, frames, keys=None):
    """The lines a check would question, or exactly the lines named in keys, in the order they are spoken."""
    rows = report.get('lines')
    flags = report.get('inspect')
    if not isinstance(rows, list) or not isinstance(flags, list):
        raise RefusedError('expected an audio review with line IDs')
    selected, ids = [], set()
    for row in rows:
        if not isinstance(row, dict):
            raise RefusedError('invalid speech row')
        name = row.get('id')
        a, b = row.get('startSample'), row.get('endSample')
        if (not isinstance(name, str) or not re.fullmatch('[A-Za-z_][A-Za-z_0-9-]*', name)
                or name in ids or type(a) is not int or type(b) is not int
                or not 0 <= a < b <= frames * 1600 or not isinstance(row.get('text'), str)):
            raise RefusedError('need a current audio review with unique lines and valid sample bounds')
        ids.add(name)
        reasons = []
        if name in flags:
            if not understood(row):
                reasons.append('transcript differs')
            if row.get('correlation', 1) < .90:
                reasons.append('low take correlation')
            if not reasons:
                reasons.append('inspect')
        if row.get('internalQuietMs', 0) >= 350:
            reasons.append(f"{row['internalQuietMs']} ms internal pause")
        if name in keys if keys else reasons:
            selected.append(dict(row, reasons=reasons))
    if any(name not in ids for name in flags):
        raise RefusedError('audio review names a missing line')
    if keys and not set(keys) <= ids:
        raise UsageError('choose a line from ' + ', '.join(sorted(ids))[:160])
    return selected


def differing(caption, heard):
    """The part of a line where the caption and the transcript disagree, or None without two phrases to compare."""
    a, b = (re.findall(r"[\w']+", text.replace('\u2019', "'")) for text in (caption, heard))
    edits = [e for e in SequenceMatcher(None, [w.casefold() for w in a], [w.casefold() for w in b],
                                        autojunk=False).get_opcodes() if e[0] != 'equal']
    if not edits:
        return None
    i, j, k, m = edits[0][1], edits[-1][2], edits[0][3], edits[-1][4]
    if i == j or k == m:
        before, after = int(min(i, k) > 0), int(min(i, k) == 0)
        i, j, k, m = i - before, j + after, k - before, m + after
    phrases = ' '.join(a[i:j]), ' '.join(b[k:m])
    return phrases if all(phrases) else None


def _locked(clip, row):
    """The voice take behind a line, when the slot still holds the exact edit under review."""
    try:
        event = next(e for e in movie.read(movie.inside(clip.out, clip.out/'performance.json')) if e['id'] == row['id'])
        path = movie.inside(clip.root, clip.root/event['path'])
        if all(event[k] == row[k] for k in ('startSample', 'endSample')) and sha256_file(path) == event['sha256']:
            return listening.Clip(str(path))
    except (CornerError, StopIteration, KeyError, TypeError):
        pass
    return None


def _questions(clip, row, asked_for, ask=None):
    """A lone line hides a damaged sound behind its context, so wording is also compared with the locked take."""
    where = f"{clip.path}@{row['startSample']/RATE:.5f}:{row['endSample']/RATE:.5f}"
    if ask:
        return dict(asked=listening.Enquiry(ask, [listening.Clip(where, room=.25)]))
    out = {}
    differs = 'wordsMatch' in row and not understood(row)
    words = differing(row['text'], row.get('heard', '')) if differs else None
    if words:
        line, take = listening.Clip(where), _locked(clip, row)
        row['words'] = words
        out['wording'] = listening.Enquiry('Which does the speaker say?', [line], list(words))
        if take:
            out['versus'] = listening.Enquiry('Which recording sounds more like it says "{}" than "{}"?'.format(*words),
                                              [line, take])
    for name, ask, wanted in (('glitch', BROKEN, row.get('correlation', 1) < .90 or differs and not words),
                              ('pause', PAUSED, row.get('internalQuietMs', 0) >= 350)):
        if wanted or asked_for:
            out[name] = listening.Enquiry(ask.format(row['text']), [listening.Clip(where, room=.25)], ['yes', 'no'])
    return out


def _findings(row, reports):
    if 'asked' in reports:
        return [hearing.spoken(reports['asked'])]
    found = []
    if 'wording' in reports:
        caption, heard = row['words']
        verdict = reports['wording']['verdict']
        if reports.get('versus', {}).get('verdict') == 'B':
            found.append(f'"{caption}" is clearer in the locked take, check the trim and mix')
        elif verdict in (caption, heard):
            found.append(f'sounds like "{verdict}"')
        else:
            found.append(f'unsure between "{caption}" and "{heard}"')
    for name, clear in (('glitch', 'no glitch heard'), ('pause', 'pauses sound natural')):
        if name in reports:
            report = reports[name]
            found.append(dict(yes=report['answers'][0]['heard'], no=clear).get(report['verdict'], f'unsure about a {name}'))
    return found


def listen(clip, rows, asked_for, ears, ask=None):
    """Attach advice to each row and keep it on record. The page, the flags and the exit code stay the same without it."""
    plans = []
    try:
        plans += [_questions(clip, row, asked_for, ask) for row in rows]
        reports = iter(ears.ask(*[e for plan in plans for e in plan.values()]))
    except (CornerError, OSError) as exc:
        clip.data['listening'] = f'unavailable: {exc}'
        clip.lines.append(' • '.join(filter(None, ['Listening unavailable', str(exc), getattr(exc, 'next_hint', None)])))
        for row, plan in zip(rows, plans):
            for enquiry in list(plan.values())[:1]:
                hearing.note(clip.out, enquiry.clips[:1], line=row['id'], error=exc)
        return
    for row, plan in zip(rows, plans):
        if not plan:
            continue
        answers = {name: next(reports) for name in plan}
        row['findings'] = _findings(row, answers)
        hearing.note(clip.out, next(iter(plan.values())).clips[:1], list(answers.values()), row['findings'], row['id'])
        row['listening'] = [dict(question=r['question'], verdict=r['verdict'], heard=[a['heard'] for a in r['answers']])
                            for r in answers.values()]
    clip.data['listening'] = 'advice'


def inspect(clip, keys, dry_run, ears=None, ask=None):
    if not clip.checks:
        raise RefusedError('speech review needs matching checks for this movie')
    path = movie.inside(clip.out, clip.checks.parent/'audio-review.json')
    digest = sha256_file(path)
    report = movie.read(path)
    if not isinstance(report, dict) or report.get('sha256') != clip.sha:
        raise RefusedError('audio review does not match the movie SHA')
    clip.files['speech_report'] = clip.rel(path)
    clip.data['speech_report_sha256'] = digest
    rows = flagged(report, clip.count, keys)
    clip.data['speech'] = rows
    if not rows:
        clip.lines.append('No flags or long internal pauses, so nothing was heard. Name the lines that matter: --line ID,ID')
        return
    folder = f'work/comparisons/speech-{clip.sha[:12]}-{digest[:12]}'
    name = '-'.join(keys or ())
    if len(name) > 80:
        name = hashlib.sha256(name.encode()).hexdigest()[:12]
    page = clip.destination(folder, f'line-{name}.html' if keys else 'index.html')
    clip.files['listening_page'] = clip.rel(page)
    clip.lines.append(('Planned ' if dry_run else 'Open ') + clip.rel(page))
    clip.lines.append('Compare pronunciation, timing, stress and delivery. ASR cannot judge these'
                      + ('.' if ears else ', --listen adds a second opinion.'))
    html = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Dialogue review</title>',
            '<style>body{font:18px/1.5 system-ui;max-width:48rem;margin:auto;padding:2rem}'
            'audio{display:block;width:100%}section{border-top:1px solid #999}code{overflow-wrap:anywhere}</style>',
            f'<h1>Part {clip.n} · Dialogue</h1><code>{clip.sha}</code>',
            '<p>Listen in context first. Check consonants, stress, pacing and delivery against the direction. '
            'Transcript differences, timing and correlation are advisory.</p>']
    if not dry_run:
        pcm = movie.ffmpeg(clip.path, ['-map', '0:a:0', '-ac', '2', '-ar', str(RATE), '-f', 's16le', '-'])
        if not clip.count*1600 <= len(pcm)//4 <= clip.count*1600 + 1024:
            raise RefusedError('decoded sample count differs from the checked frame clock')
        clip.unchanged()
    labels = []
    for row in rows:
        name = row['id']
        a, b = row['startSample'], row['endSample']
        label = f"{name} {a/RATE:.3f}–{b/RATE:.3f}s · {', '.join(row['reasons']) or 'requested'}"
        html.append(f"<section><h2>{escape(label)}</h2><p>{escape(row['text'])}</p>"
                    f"<p>{escape(row.get('direction', ''))}</p>")
        for tag, pad in (('context', RATE//2), ('line', 0)):
            wav = clip.destination(folder, f'{name}-{tag}.wav')
            row[tag + '_clip'] = clip.rel(wav)
            html.append(f'<a href="{wav.name}">{tag} WAV</a>'
                        f'<audio controls preload="none" aria-label="{name} {tag}" src="{wav.name}"></audio>')
            if not dry_run:
                movie.save_review(wav, _wav(pcm[max(0,a-pad)*4:min(clip.count*1600,b+pad)*4]))
        labels.append(label)
        html.append(f"<details><summary>Transcriber</summary>Isolated · {escape(row.get('heard', ''))}"
                    f"<br>Padded · {escape(row.get('padded', 'no retry'))}</details></section>")
    if not dry_run:
        clip.unchanged()
        movie.save_review(page, ('\n'.join(html) + '</html>').encode())
        if ears:
            listen(clip, rows, bool(keys), ears, ask)
    clip.lines += [f"{label} • {' • '.join(row.get('findings') or [row['text']])} • {row['context_clip']}"
                   for label, row in zip(labels, rows)]
