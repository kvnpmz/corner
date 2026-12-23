"""Make a local listening page from the exact encode reviewed by soundstage.listen."""
from html import escape
import io
import os
import re
import tempfile
import wave

from . import movie
from .errors import RefusedError, UsageError
from .util import sha256_file

RATE = 48000


def _write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent) as tmp:
        tmp.write(data)
        tmp.flush()
        try:
            os.link(tmp.name, path)
        except FileExistsError:
            if path.is_symlink() or path.read_bytes() != data:
                raise RefusedError(f'different file at {path}, preserving it')


def _wav(pcm):
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as out:
        out.setparams((2, 2, RATE, 0, 'NONE', ''))
        out.writeframes(pcm)
    return buf.getvalue()


def _rows(report, frames, key):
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
            if not row.get('wordsMatch'):
                reasons.append('transcript differs')
            if row.get('correlation', 1) < .90:
                reasons.append('low take correlation')
            if not reasons:
                reasons.append('inspect')
        if row.get('internalQuietMs', 0) >= 350:
            reasons.append(f"{row['internalQuietMs']} ms internal pause")
        if (key is None and reasons) or name == key:
            selected.append(dict(row, reasons=reasons))
    if any(name not in ids for name in flags):
        raise RefusedError('audio review names a missing line')
    if key is not None and key not in ids:
        raise UsageError('choose a line from ' + ', '.join(sorted(ids))[:160])
    return selected


def inspect(clip, key, dry_run):
    if not clip.checks:
        raise RefusedError('speech review needs matching checks for this movie')
    path = movie.inside(clip.out, clip.checks.parent/'audio-review.json')
    digest = sha256_file(path)
    report = movie.read(path)
    if not isinstance(report, dict) or report.get('sha256') != clip.sha:
        raise RefusedError('audio review does not match the movie SHA')
    clip.files['speech_report'] = clip.rel(path)
    clip.data['speech_report_sha256'] = digest
    rows = _rows(report, clip.count, key)
    clip.data['speech'] = rows
    if not rows:
        clip.lines.append('No flags or long internal pauses. Use --line ID for delivery checks.')
        return
    folder = f'work/comparisons/speech-{clip.sha[:12]}-{digest[:12]}'
    page = clip.destination(folder, 'index.html' if key is None else f'line-{key}.html')
    clip.files['listening_page'] = clip.rel(page)
    clip.lines.append(('Planned ' if dry_run else 'Open ') + clip.rel(page))
    clip.lines.append('Compare pronunciation, timing, stress and delivery. ASR cannot judge these.')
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
                _write(wav, _wav(pcm[max(0,a-pad)*4:min(clip.count*1600,b+pad)*4]))
        clip.lines.append(f"{label} • {row['text']} • {row['context_clip']}")
        html.append(f"<details><summary>Parakeet</summary>Isolated · {escape(row.get('heard', ''))}"
                    f"<br>Padded · {escape(row.get('padded', 'no retry'))}</details></section>")
    if not dry_run:
        clip.unchanged()
        _write(page, ('\n'.join(html) + '</html>').encode())
