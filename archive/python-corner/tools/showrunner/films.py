"""Measure what is really in a finished film, from its timed lines, shots and movie file."""
import json
import re
import shutil
import subprocess
from datetime import datetime
from statistics import median

from store import TZ, read_json, sha256, when

VERSION = 3
FPS = 30
NAMES = {'M': 'Marv', 'G': 'Gus'}
GOON = re.compile(r'\bgoon\w*', re.I)
SHOT = 'marv_pistol.SOUND'
"""The recording every film uses when a gun goes off."""
OWNER_SONGS = {'neon_drive': 'Neon Drive', 'skyline': 'Skyline'}


def parts(place):
    """Every numbered film that is finished, or has a review movie waiting."""
    found = {int(m[1]) for p in (place.corner / 'films').glob('part*.mp4')
             if (m := re.fullmatch(r'part(\d+)', p.stem))}
    found |= {int(m[1]) for p in (place.corner / 'episodes').glob('part*/candidate.mp4')
              if (m := re.fullmatch(r'part(\d+)', p.parent.name))}
    return sorted(found)


def first(*paths):
    return next((p for p in paths if p.exists()), None)


def sources(place, part):
    """The files that say what one film contains. A released film wins over a folder with the same number."""
    name = f'part{part}'
    released = place.corner / 'films' / f'{name}.mp4'
    live = place.corner / 'episodes' / name
    if released.exists():
        homes = [place.archive / name, place.archive / name / name]
        movie, state = released, 'released'
    else:
        homes = [live]
        movie = first(live / 'candidate.mp4')
        state = 'review' if movie else 'in production' if live.exists() else 'none'

    def pick(*names):
        return first(*(h / n for h in homes for n in names))

    return {
        'state': state,
        'movie': movie,
        'lines': pick('performance.json'),
        'shots': pick('shots.json'),
        'script': pick('SCRIPT.md', 'storyboard/STORYBOARD.md'),
        'brief': pick('PROMPT.md'),
        'direction': pick('direction.json'),
        'mix': pick('mix.py'),
        'card': first(place.corner / 'films' / f'{name}.md') if state == 'released' else pick('EPISODE.md'),
        'checks': first(place.corner / 'films' / f'{name}.checks.json'),
        'draft': first(place.corner / 'scripts' / f'{name}.md'),
    }


def movie_sha(src):
    """The fingerprint of the movie, from Corner's own record where there is one."""
    movie = src['movie']
    if movie is None:
        return None
    if src['state'] == 'released' and src['checks']:
        return read_json(src['checks'])['approval']['approved_sha256']
    sidecar = movie.with_suffix('.sha256')
    if src['state'] == 'review' and sidecar.exists():
        return sidecar.read_text().split()[0]
    if src['card']:
        found = re.search(r'\b[0-9a-f]{64}\b', src['card'].read_text(encoding='utf-8'))
        if found:
            return found[0]
    return sha256(movie)


def finished(src):
    """When the film was finished. The earlier of the file's time and Corner's release check."""
    if src['movie'] is None:
        return None
    stamps = [datetime.fromtimestamp(src['movie'].stat().st_mtime, TZ)]
    if src['state'] == 'released' and src['checks']:
        at = read_json(src['checks']).get('verified', {}).get('at')
        if at:
            stamps.append(when(at.replace('Z', '+00:00')).astimezone(TZ))
    return min(stamps).replace(microsecond=0)


def title(src):
    if src['card']:
        head = src['card'].read_text(encoding='utf-8').lstrip().splitlines()[0].lstrip('# ').strip()
        return head.split('•')[-1].strip()
    return ''


def card(src):
    """The facts on a film's card, such as Story, Cast and Ending."""
    if not src['card']:
        return {}
    facts = {}
    for line in src['card'].read_text(encoding='utf-8').splitlines():
        m = re.match(r'^(?:- \*\*)?([A-Z][A-Za-z ]{2,24}?)(?:\*\*| •|:)\s+(.+)$', line.strip())
        if m:
            facts[m[1].strip()] = m[2].strip()
    return facts


def seconds(src):
    """Exact length. Corner's record first, then the shot list, then the file itself."""
    if src['checks']:
        frames = read_json(src['checks']).get('render', {}).get('frames')
        if isinstance(frames, int):
            return frames / FPS
    if src['shots']:
        frames = json.loads(src['shots'].read_text()).get('frames')
        if frames and src['state'] == 'released':
            return frames / FPS
    if src['movie'] and shutil.which('ffprobe'):
        out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                              str(src['movie'])], capture_output=True, text=True)
        if out.returncode == 0 and out.stdout.strip():
            return float(out.stdout)
    return None


def lines(src):
    """Spoken lines with times in seconds."""
    if not src['lines']:
        return []
    result = []
    for row in json.loads(src['lines'].read_text()):
        text = (row.get('text') or row.get('line') or '').strip()
        if text:
            result.append(dict(at=round(row['start'] / FPS, 1), until=round(row['end'] / FPS, 1),
                               speaker=NAMES.get(row['speaker'], row['speaker']), text=text, words=row.get('words')))
    return result


def moment(row, position):
    """When the word at this position in a line is heard. Without saved word times, by its share of the line."""
    before = len(row['text'][:position].split())
    marks = row.get('words')
    if marks and len(marks) == len(row['text'].split()):
        return round(row['at'] + marks[before], 1)
    return round(row['at'] + (row['until'] - row['at']) * position / max(1, len(row['text'])), 1)


def shots(src):
    if not src['shots']:
        return []
    return [dict(at=round(s['start'] / FPS, 1), until=round(s['end'] / FPS, 1),
                 place=s.get('set') or s.get('location') or '', visible=s.get('visible') or [],
                 what=s.get('action') or s.get('id') or '')
            for s in json.loads(src['shots'].read_text())['shots'] if 'start' in s and 'end' in s]


def words(text):
    return re.findall(r"[A-Za-z0-9$%][A-Za-z0-9'’$%,.:]*", text)


def spoken(row):
    return dict(at=row['at'], speaker=row['speaker'], text=row['text'])


def songs(src):
    """The owner's songs a film uses, from its list of inputs and from its sound plan."""
    named = [path for path in read_json(src['direction']).get('inputs', {}) if path.startswith('audio/music/')] if src['direction'] else []
    if src['mix']:
        named.append(src['mix'].read_text(encoding='utf-8'))
    return sorted({name for text in named for key, name in OWNER_SONGS.items() if key in text})


def measure(place, part, src=None):
    """The facts code can settle by itself. Fields that cannot be measured are left out, never guessed."""
    src = src or sources(place, part)
    length = seconds(src)
    facts = {'version': VERSION}
    if length:
        facts['seconds'] = round(length, 3)
    said = lines(src)
    if said:
        count = sum(len(words(r['text'])) for r in said)
        gaps = [(b['at'] - a['until'], a['until']) for a, b in zip(said, said[1:])]
        quiet = max(gaps, default=(0, 0))
        hits = [r for r in said if GOON.search(r['text'])]
        facts.update(
            opening_line=spoken(said[0]),
            closing_line=spoken(said[-1]),
            first_word_at=said[0]['at'],
            lines=len(said),
            words=count,
            voices=len({r['speaker'] for r in said}),
            marv_share=round(sum(len(words(r['text'])) for r in said if r['speaker'] == 'Marv') / count, 2),
            marv_speaks_last=said[-1]['speaker'] == 'Marv',
            longest_pause=round(quiet[0], 1),
            longest_pause_at=quiet[1],
            goon_count=sum(len(GOON.findall(r['text'])) for r in said),
        )
        if hits:
            facts.update(goon_first=moment(hits[0], GOON.search(hits[0]['text']).start()), goon_line=spoken(hits[0]))
        if length:
            facts['quiet_ending'] = round(max(0, length - said[-1]['until']), 1)
    cuts = shots(src)
    if cuts:
        facts.update(shots=len(cuts), shot_seconds=round(median(s['until'] - s['at'] for s in cuts), 1),
                     cuts_first_5s=sum(0 < s['at'] < 5 for s in cuts), places=len({s['place'] for s in cuts if s['place']}))
    if src['direction']:
        facts['owner_songs'] = songs(src)
    if src['mix']:
        facts['gunshot'] = SHOT in src['mix'].read_text(encoding='utf-8')
    return facts


def draft_lines(text):
    """The Marv and Gus lines of a written script, in order."""
    return [(m[1], m[2].strip()) for m in re.finditer(r'^\**(Marv|Gus)\**\s*:\**\s*(.+)$', text, re.M)]


def compare_draft(src):
    """How far the finished dialogue moved away from the script that was written first."""
    if not src['draft'] or not src['lines']:
        return None
    draft = draft_lines(src['draft'].read_text(encoding='utf-8').split('\n## ', 1)[0])
    said = lines(src)
    if not draft or not said:
        return None

    def plain(text):
        return ' '.join(words(text.casefold())).strip('.,')

    final = {plain(r['text']) for r in said}
    joined = ' '.join(plain(r['text']) for r in said)
    kept = sum(plain(t) in final or plain(t) in joined for _, t in draft)
    return dict(
        draft_words=sum(len(words(t)) for _, t in draft),
        kept_lines=kept, draft_lines=len(draft),
        opening_changed=plain(draft[0][1]) not in ' '.join(plain(r['text']) for r in said[:2]),
        ending_changed=plain(draft[-1][1]) not in ' '.join(plain(r['text']) for r in said[-3:]),
        draft_opening=f'{draft[0][0]}: {draft[0][1]}', draft_ending=f'{draft[-1][0]}: {draft[-1][1]}')
