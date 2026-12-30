"""Let a separate AI chat watch a finished film and fill in what code cannot measure."""
import os
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

import films
import learn
import records
from store import HERE, Problem, folder, lock, read_json, write

GUIDE = HERE / 'DESCRIBE.md'
OPENING = (0.03, 0.5, 1, 1.5, 2, 2.5, 3, 4)
STORY = 16
RECURRING = ('pink coupe', 'gun', 'gunshot', 'phone', 'clock', 'lotion', 'Linda')
WRITTEN = {
    'premise': 'The whole idea in one sentence. Say what is going on and why it is funny, not what happens first.',
    'caption': 'What a stranger would call the video. One plain line without names, such as "Man guards the wrong bank".',
    'opening_picture': 'What the very first picture shows.',
    'at_stake': 'What could be lost.',
    'conflict': 'What each of the two wants.',
    'setting': 'Where it plays, in a few words.',
    'escalation': 'The steps of the story in order, a few words each, separated by commas.'}


def stills(movie, target, times, columns):
    """One contact sheet with the frames at these times, left to right and top to bottom."""
    frames = sorted({round(t * films.FPS) for t in times})
    pick = '+'.join(rf'eq(n\,{f})' for f in frames)
    rows = -(-len(frames) // columns)
    done = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(movie), '-vf', f"select='{pick}',scale=320:-2,tile={columns}x{rows}",
                           '-frames:v', '1', '-q:v', '4', str(target)], capture_output=True, text=True)
    if done.returncode or not target.exists():
        raise Problem(f'Could not take pictures from {movie}: {done.stderr.strip()[-300:]}')
    return [round(f / films.FPS, 1) for f in frames]


def form():
    """What to fill in, written from the word lists so that they have one home."""
    _, words = records.vocabulary()
    out = ['## What to fill in', '', 'Save one JSON object as `description.json` in this folder. It has these fields and no others.', '',
           'Pick exactly one of the values, spelled as it is here:', '']
    for field, about in words.items():
        out.append(f'- `{field}`: {about["ask"]}')
        out += [f'  - `{v}`: {text}' for v, text in about['values'].items()]
    out += ['', 'Write these in plain words, under 250 characters each:', '', *[f'- `{f}`: {text}' for f, text in WRITTEN.items()], '',
            'Give these in seconds:', '',
            '- `premise_clear_at`: when a stranger who has never seen the series could say what the story is about.',
            '- `turns`: a list of the moments when something new comes in, such as a fact, a problem, a person or a visual joke.',
            '- `twists`: a list of the moments that change the meaning of what came before, each as `{"at": 34.7, "what": "The woman from the dream exists."}`. '
            'Most films have none, one or two. A new problem is a turn, not a twist.', '',
            'And these:', '',
            f'- `recurring`: a list of what turns up of {", ".join(f"`{r}`" for r in RECURRING)}. `gun` means it is seen, `gunshot` means it is fired.',
            '- `rhyme`: Marv\'s closing rhyme word for word. Leave the field out if there is none.',
            '- `changed_in_production`: one sentence on how the finished film departs from the draft. Leave it out if there is no draft or nothing that matters changed.',
            '- `notes`: leave it out unless something does not fit the form.', '']
    return out


def evidence(place, part):
    """Put everything one film has to say about itself into a folder: its words, its shots, its pictures and the form."""
    src = films.sources(place, part)
    if src['movie'] is None:
        raise Problem(f'Part {part} has no finished movie to look at.')
    home = place.learning / 'describe' / f'part{part}'
    folder(place, home)
    length = films.seconds(src) or 55
    first = stills(src['movie'], home / 'opening.jpg', [t for t in OPENING if t < length], 4)
    rest = stills(src['movie'], home / 'story.jpg', [5 + (length - 5.3) * i / (STORY - 1) for i in range(STORY)], 4)
    said, cuts = films.lines(src), films.shots(src)
    out = [f'# Part {part} • {films.title(src) or "untitled"}', '', f'{length:.1f} seconds. The movie is `{src["movie"]}`.', '', '## What is said', '']
    out += [f"- {r['at']:.1f} s {r['speaker']}: {r['text']}" for r in said] or ['- No timed lines were kept for this film. Go by the pictures and set `confidence` to `partial`.']
    if cuts:
        out += ['', '## The shots', '']
        out += [f"- {s['at']:.1f} to {s['until']:.1f} s" + (f", {s['place']}" if s['place'] else '') + (f": {s['what']}" if s['what'] else '') for s in cuts]
    songs = films.songs(src)
    if songs:
        out += ['', f"The film uses the owner's song {' and '.join(songs)}."]
    if src['mix'] and films.SHOT in src['mix'].read_text(encoding='utf-8'):
        out += ['', 'A gunshot is heard in the film.']
    out += ['', '## The pictures', '', 'Both sheets read from left to right and from top to bottom.', '',
            '- `opening.jpg`, at ' + ', '.join(f'{t:g}' for t in first) + ' s', '- `story.jpg`, at ' + ', '.join(f'{t:g}' for t in rest) + ' s', '']
    if src['draft']:
        out += ['## The draft it was made from', '', src['draft'].read_text(encoding='utf-8').strip().replace('\n#', '\n####').lstrip('# '), '']
    write(place, home / 'film.md', '\n'.join(out + form()))
    return home


def kickoff(place, part, wrong=None):
    text = (f'Describe The Corner Part {part}, following {GUIDE}. '
            f"Everything about the film is in {place.learning / 'describe' / f'part{part}' / 'film.md'}.")
    if wrong:
        text += ' Your first description.json could not be used. Correct it:\n- ' + '\n- '.join(wrong)
    return text


def read(home, seconds):
    """The description a chat left behind, and what is wrong with it."""
    path = home / 'description.json'
    if not path.exists():
        return None, ['There is no description.json in the folder yet.']
    try:
        data = read_json(path)
    except Problem as exc:
        return None, [str(exc)]
    if not isinstance(data, dict):
        return None, ['description.json has to hold one JSON object.']
    return data, records.problems(data, seconds)


def run(place, part):
    """Describe one film. A chat gets one chance to correct its form."""
    chosen = learn.settings()['describe']
    if not shutil.which('goose'):
        raise Problem('goose is not installed on this computer, so no chat can describe the film.')
    with lock(place, f'describe{part}'):
        records.refresh(place, [part])
        record = records.load(place, part)
        if record is None:
            raise Problem(f'Part {part} has no finished movie to look at.')
        if records.state(record) == 'current':
            return record
        home, wrong = evidence(place, part), None
        (home / 'description.json').unlink(missing_ok=True)
        for attempt in (1, 2):
            with (home / f'chat{attempt}.txt').open('w') as out:
                try:
                    subprocess.run(['goose', 'run', '--provider', chosen['provider'], '--model', chosen['model'],
                                    '--name', f'Describe The Corner Part {part}', '-q', '-t', kickoff(place, part, wrong)],
                                   cwd=place.root, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT,
                                   timeout=chosen['minutes'] * 60, env=dict(os.environ, CLAUDE_CODE_DISABLE_AUTO_MEMORY='1'))
                except subprocess.TimeoutExpired:
                    pass
            data, wrong = read(home, record['measured'].get('seconds'))
            if not wrong:
                break
        if wrong:
            raise Problem(f'The chat that described Part {part} left nothing usable. Its words are in {home}:\n- ' + '\n- '.join(wrong))
        saved = records.describe(place, part, data, by=f"{chosen['model']}, reading the finished film")
        shutil.rmtree(home)
        return saved


def several(place, parts):
    """Describe films side by side. Returns the ones that worked and the reasons for the others."""
    def one(part):
        try:
            run(place, part)
            return part, None
        except Problem as exc:
            return part, str(exc)
    with ThreadPoolExecutor(max_workers=max(1, learn.settings()['describe']['at_once'])) as pool:
        done = list(pool.map(one, parts))
    return [n for n, why in done if why is None], {n: why for n, why in done if why}
