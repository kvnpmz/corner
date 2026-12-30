"""Have somebody who didn't make a film look for broken bodies and clothes before its owner sees it.

A chat that makes a film knows what its pictures should show, and it mostly looks at them small. Part 53 reached
its owner four times with a broken arm that way. So a fresh chat gets one picture for every started second of every
shot, the page templates/viewer.md and nothing else.

What it says is kept in the film's checks/viewing.jsonl, for one exact movie. Whatever it calls broken has to be
repaired or explained. Whatever it calls rough is only written down. When nobody could look, that is on record too.

Asking sends pictures to another service, so only movies Corner made may go, each sending says so first, no movie
goes twice, and nothing but corner look asks.
"""
import base64
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from itertools import groupby
from pathlib import Path

from . import contracts
from .config import TOOL_ROOT, Layout
from .errors import EnvError, RefusedError, UsageError
from .listening import interruptible, origin
from .util import append, end_all, iso_utc, owned, records, sha256_file

NAME = 'viewing.jsonl'
GUIDE = TOOL_ROOT/'templates/viewer.md'
BY = ('claude:claude-opus-5-6', 'codex:gpt-6.3-astra')
"""Who looks. The second is only asked when the first could not answer."""
FPS, WIDTH, HEIGHT = 30, 720, 1280
EVERY, SCALE, STRIP = 30, 0.5, 44
MOST = 95
"""More pictures than this don't fit into one message, so a film with very many shots gets fewer for each."""
CLOSE, AROUND, BLINK = 3, 12, 10
"""A closer look takes every third frame up to 12 frames either side. What shows for fewer than 10 passes in a blink."""
SHARE = 110
"""Seconds one viewer may take with its closer look, so that both together stay inside the four minutes agents allow."""
FAULT = {'pictures': {'type': 'array', 'items': {'type': 'integer'}}, 'who': {'type': 'string'},
         'part': {'type': 'string'}, 'wrong': {'type': 'string'}, 'should': {'type': 'string'},
         'level': {'type': 'string', 'enum': ['broken', 'rough']}}
SEEN = {'picture': {'type': 'integer'}, 'seen': {'type': 'string'}}


def form(fields):
    return {'type': 'object', 'additionalProperties': False, 'required': list(fields), 'properties': fields}


ANSWER = form({'pictures': {'type': 'array', 'items': form(SEEN)}, 'faults': {'type': 'array', 'items': form(FAULT)}})
CLOSER = form({'pictures': {'type': 'array', 'items': form({**SEEN, 'fault': {'type': 'boolean'}})}})
AGAIN = ('These pictures come from an animated film and are a tenth of a second apart. Somebody who saw only one of them '
         'reported this:\n\n{}\n\nGo through every picture. Write down what is at that place, and whether the same fault '
         'can be seen there.')


class NoAnswer(Exception):
    """One of the viewers could not look."""


class Film:
    """The movie of one part, in production or released, with everything viewers said about it."""

    def __init__(self, root, n):
        layout = Layout(root)
        self.n, self.root, self.movie = n, layout.root, layout.film(n)
        self.folder = contracts.slot(layout.root, n)
        released = self.movie.is_file()
        if released and layout.archived(n).is_dir():
            self.folder = layout.archived(n)
        if not released:
            self.movie = self.folder/'candidate.mp4'
        if not self.movie.is_file():
            raise RefusedError(f'Part {n} has no review movie yet')
        self.closed = released or (self.folder/'checks/release/state.json').exists()
        self.sha = sha256_file(self.movie)

    def shots(self):
        return json.loads((self.folder/'shots.json').read_text())['shots']

    def note(self, **row):
        """Add a line to the film's record. Once a release has begun, the film stays as it was approved."""
        if self.closed:
            raise RefusedError(f'Part {self.n} is approved or released, so its record stays as it is')
        append(self.folder/'checks'/NAME, dict(at=iso_utc(), sha256=self.sha, **row))

    def standing(self):
        """The last look at exactly this movie and the reasons given for what stays.

        A failed look never hides one that worked."""
        look, kept = None, {}
        for row in records(self.folder/'checks'/NAME):
            if row['sha256'] != self.sha:
                continue
            if 'fine' in row:
                kept[row['fine']] = row['why']
            elif row['by'] or look is None or not look['by']:
                look, kept = row, {}
        return look, kept

    def left(self):
        """What is called broken and neither repaired nor explained, by number."""
        look, kept = self.standing()
        return {k: fault for k, fault in broken(look).items() if k not in kept}

    def settle(self, number, reason):
        """Say why a finding needs no repair."""
        if not number.isdigit() or int(number) not in broken(self.standing()[0]):
            raise UsageError(f'there is no finding {number} for this movie')
        if len(reason.split()) < 4:
            raise UsageError('say in a sentence what the full-size picture shows')
        self.note(fine=int(number), why=' '.join(reason.split()))


def picks(shots):
    """Frames spread evenly over each shot, one for every started second."""
    every = EVERY
    while True:
        out = []
        for shot in shots:
            length = shot['end'] - shot['start']
            count = max(1, -(-length // every))
            out += [(shot['id'], shot['start'] + int(length * (i + 0.5) / count)) for i in range(count)]
        if len(out) <= max(MOST, len(shots)):
            return out
        every += 5


def stills(movie, frames):
    """These frames of a movie at full size."""
    from PIL import Image

    pick = '+'.join(rf'eq(n\,{f})' for f in frames)
    done = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(movie), '-vf', f"select='{pick}'",
                           '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    size, raw = WIDTH * HEIGHT * 3, done.stdout
    if done.returncode or len(raw) != size * len(frames):
        why = done.stderr.decode(errors='replace').strip()[-300:]
        raise UsageError(f'{movie} did not give {len(frames)} pictures of {WIDTH}x{HEIGHT}. {why}'.rstrip())
    return [Image.frombytes('RGB', (WIDTH, HEIGHT), raw[i * size:(i + 1) * size]) for i in range(len(frames))]


def labelled(root, images, chosen):
    """The pictures as the viewer gets them, small like on a phone, each under its number, time and shot."""
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.truetype(str(sorted((root/'engine/fonts').rglob('*.ttf'))[0]), 26)
    out = []
    for i, (image, (shot, frame)) in enumerate(zip(images, chosen, strict=True), 1):
        small = image.resize((round(WIDTH * SCALE), round(HEIGHT * SCALE)), Image.LANCZOS)
        page = Image.new('RGB', (small.width, small.height + STRIP), 'white')
        page.paste(small, (0, STRIP))
        ImageDraw.Draw(page).text((10, 6), f'Picture {i}   {frame / FPS:.1f} s   {shot}', fill='black', font=font)
        held = io.BytesIO()
        page.save(held, 'JPEG', quality=90)
        out.append(held.getvalue())
    return out


def ask(who, text, images, until, wanted=ANSWER):
    """Put a question and pictures to a fresh chat without tools. Returns its answer and how much it read and wrote."""
    service, _, model = who.partition(':')
    name, viewer = VIEWERS[service]
    program = shutil.which(service)
    if not program:
        raise NoAnswer(f'the program {service} is missing')
    env = {k: os.environ[k] for k in ('PATH', 'HOME', 'LANG') if k in os.environ}
    env.update(CLAUDE_CODE_DISABLE_AUTO_MEMORY='1', CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1')
    print(f'Sending {len(images)} small pictures to {name} ({model})', file=sys.stderr, flush=True)
    with tempfile.TemporaryDirectory(prefix='viewer-') as empty:
        def run(command, sent):
            """The finished chat program. When its time is up, it ends with everything it started."""
            with subprocess.Popen(command, cwd=empty, env=env, text=True, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
                try:
                    out, err = proc.communicate(sent, timeout=max(1, until - time.monotonic()))
                except BaseException:
                    end_all(proc.pid)
                    raise
            return subprocess.CompletedProcess(command, proc.returncode, out, err)

        try:
            answer, tokens = viewer(run, program, model, text, images, wanted, Path(empty))
            count, seen = len(images), {row['picture'] for row in answer['pictures']}
            if len(seen & set(range(1, count + 1))) < 0.9 * count:
                raise NoAnswer(f'it only looked at {len(seen)} of {count} pictures')
            return answer, tokens
        except subprocess.TimeoutExpired:
            raise NoAnswer(f'no answer within {SHARE} seconds') from None
        except (ValueError, KeyError, TypeError) as exc:
            raise NoAnswer(f'an answer nobody can read, {exc}') from None


def events(text):
    return [json.loads(line) for line in text.splitlines() if line.startswith('{')]


def claude(run, program, model, text, images, wanted, empty):
    blocks = [{'type': 'text', 'text': text}]
    blocks += [{'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg',
                                            'data': base64.b64encode(data).decode()}} for data in images]
    done = run([program, '-p', '--model', model, '--input-format', 'stream-json', '--output-format', 'stream-json',
                '--verbose', '--tools', '', '--safe-mode', '--strict-mcp-config', '--no-session-persistence',
                '--json-schema', json.dumps(wanted),
                '--system-prompt', 'You check pictures from an animated film for mistakes.'],
               json.dumps({'type': 'user', 'message': {'role': 'user', 'content': blocks}}) + '\n')
    last = next((e for e in reversed(events(done.stdout)) if e.get('type') == 'result'), {})
    if last.get('is_error') or not last.get('structured_output'):
        raise NoAnswer(str(last.get('result') or done.stderr or f'it ended with code {done.returncode}').strip()[-200:])
    used = last.get('usage') or {}
    read = sum(used.get(k) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
    return last['structured_output'], dict(read=read, wrote=used.get('output_tokens'))


def codex(run, program, model, text, images, wanted, empty):
    names = []
    for i, data in enumerate(images, 1):
        names += ['-i', str(empty/f'{i:03d}.jpg')]
        Path(names[-1]).write_bytes(data)
    (empty/'schema.json').write_text(json.dumps(wanted))
    done = run([program, 'exec', '-m', model, '--json', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config',
                '--ignore-rules', '-s', 'read-only', '-C', str(empty), '--output-schema', str(empty/'schema.json'),
                '-o', str(empty/'answer.json'), *names, '-'], text)
    answer = empty/'answer.json'
    if done.returncode or not answer.exists() or not answer.read_text().strip():
        failed = [e.get('message') or (e.get('error') or {}).get('message') for e in events(done.stdout)
                  if e.get('type') in ('error', 'turn.failed')]
        why = next(filter(None, failed), done.stderr or f'it ended with code {done.returncode}')
        raise NoAnswer(str(why).strip()[-200:])
    used = next((e['usage'] for e in reversed(events(done.stdout)) if e.get('usage')), {})
    return json.loads(answer.read_text()), dict(read=used.get('input_tokens'), wrote=used.get('output_tokens'))


VIEWERS = {'claude': ('Claude', claude), 'codex': ('GPT', codex)}
"""Every service that can look, with its name for people and the function that asks it. Each function takes the same page
and pictures and returns the same kind of answer, so another service is one more function and one more entry here."""


def placed(faults, chosen):
    """The faults with shots and frames in place of picture numbers, in the order of the film."""
    for fault in faults:
        if not fault['pictures'] or not set(fault['pictures']) <= set(range(1, len(chosen) + 1)):
            raise NoAnswer('it named pictures that were never sent')
        places = {}
        for shot, frame in [chosen[k - 1] for k in sorted(set(fault.pop('pictures')))]:
            places.setdefault(shot, []).append(frame)
        fault['places'] = [dict(shot=shot, frames=frames) for shot, frames in places.items()]
    return sorted(faults, key=lambda f: f['places'][0]['frames'][0])


def longest(flags):
    """The most that are true in a row."""
    return max((len(list(run)) for flag, run in groupby(flags) if flag), default=0)


def time_them(root, who, movie, shots, faults, until):
    """Have the same viewer look at the frames around each fault, and note for how many of them it shows."""
    spans, chosen, asked = {s['id']: range(s['start'], s['end']) for s in shots}, [], []
    for fault in faults:
        for place in fault['places']:
            frame, = place['frames']
            near = [(place['shot'], f) for f in range(frame - AROUND, frame + AROUND + 1, CLOSE)
                    if f in spans[place['shot']]]
            asked.append((fault, range(len(chosen) + 1, len(chosen) + len(near) + 1)))
            chosen += near
    frames = sorted({frame for _, frame in chosen})
    image = dict(zip(frames, stills(movie, frames)))
    lines = [f'Pictures {k[0]} to {k[-1]}: {fault["who"]}, {fault["part"]}. {fault["wrong"]}' for fault, k in asked]
    small = labelled(root, [image[frame] for _, frame in chosen], chosen)
    answer, tokens = ask(who, AGAIN.format('\n'.join(lines)), small, until, CLOSER)
    shows = {row['picture'] for row in answer['pictures'] if row['fault']}
    for fault, numbers in asked:
        fault['lasts'] = max(fault.get('lasts', 0), CLOSE * longest(k in shows for k in numbers))
    return tokens


def study(root, movie, shots, by=BY):
    """Show a movie to the first viewer who can look. Returns what goes on record and the pictures at full size.

    A fault that shows in two pictures of a shot is there to be seen. One that shows in a single picture may be gone in
    a blink, and nobody sends a film back for that, so it gets a closer look."""
    if origin(movie, root) != 'corner':
        raise RefusedError(f'nothing shows that Corner made {movie}, and looking sends its pictures to another service')
    chosen = picks(shots)
    images = stills(movie, [frame for _, frame in chosen])
    small, text, missed = labelled(root, images, chosen), GUIDE.read_text(), []
    row = dict(by=None, shown=len(chosen), guide=hashlib.sha256(text.encode()).hexdigest()[:12])
    with interruptible():
        for who in by:
            began = time.monotonic()
            until = began + SHARE
            try:
                answer, tokens = ask(who, text, small, until)
                faults = placed(answer['faults'], chosen)
            except NoAnswer as exc:
                missed.append(f'{VIEWERS[who.partition(":")[0]][0]}: {exc}')
                continue
            once = [f for f in faults if f['level'] == 'broken' and all(len(p['frames']) == 1 for p in f['places'])]
            try:
                more = time_them(root, who, movie, shots, once, until) if once else {}
            except NoAnswer:
                more = {}
            for fault in once:
                fault['level'] = 'broken' if fault.get('lasts', BLINK) >= BLINK else 'rough'
            row.update(by=who, seconds=round(time.monotonic() - began), faults=faults,
                       tokens={k: (v or 0) + (more.get(k) or 0) for k, v in tokens.items()})
            break
    return dict(row, missed=missed), dict(zip([frame for _, frame in chosen], images))


def broken(look):
    """What the viewer called broken, by number."""
    return dict(enumerate((f for f in (look or {}).get('faults', []) if f['level'] == 'broken'), 1))


def look(film):
    """Show the review movie to a viewer, and return the new row. None when somebody has looked at exactly this one."""
    found, _ = film.standing()
    if film.closed or found and found['by']:
        return None
    row, images = study(film.root, film.movie, film.shots())
    if sha256_file(film.movie) != film.sha:
        raise EnvError('the movie was replaced while the viewer looked at it, so run this again when the build is done')
    home = film.folder/'work/viewer'
    for folder in (home.parent, home):
        if not folder.is_dir():
            folder.mkdir()
            owned(folder, folder.parent)
    for k, fault in broken(row).items():
        for place in fault['places']:
            path = home/f'{film.sha[:12]}_{k}_{place["shot"]}.png'
            images[place['frames'][len(place['frames']) // 2]].save(path)
            owned(path, home)
            place['picture'] = path.relative_to(film.folder).as_posix()
    film.note(**row)
    return row


def elsewhere(film, name, by=None):
    """Show another cut of this film to a viewer, for example to try out a change. Nothing is kept."""
    if by and by.partition(':')[0] not in VIEWERS:
        raise UsageError(f'expected --by {" or ".join(BY)}')
    movie = next((p.resolve() for p in (Path.cwd()/name, film.root/name) if p.is_file()), None)
    if not movie:
        raise UsageError(f'no movie {name}')
    return study(film.root, movie, film.shots(), (by,) if by else BY)[0]


def clock(frame):
    return f'{frame // FPS // 60}:{frame // FPS % 60:02d}'


def stretch(frames):
    first, last = clock(frames[0]), clock(frames[-1])
    return first if first == last else f'{first} to {last}'


def listed(words):
    words = list(map(str, words))
    return ' and '.join(filter(None, (', '.join(words[:-1]), words[-1])))


def when(fault):
    return listed(dict.fromkeys(stretch(place['frames']) for place in fault['places']))


def what(fault):
    return f'{fault["who"]}, {fault["part"]}'


def described(film, k, fault):
    """One finding for the chat that has to repair it."""
    lines = [f'{k}. {what(fault)}.', f'   Wrong: {fault["wrong"]}', f'   Should be: {fault["should"]}']
    for place in fault['places']:
        frames = f'frame{"s" if len(place["frames"]) > 1 else ""} {listed(place["frames"])}'
        lines.append(f'   {stretch(place["frames"])}, shot {place["shot"]}, {frames}, at full size: '
                     f'{film.folder/place["picture"]}')
    return lines


def explain(n, numbers):
    return [f'corner look {n} --fine {k} "WHAT THE FULL-SIZE PICTURE SHOWS INSTEAD"' for k in numbers]


def report(film):
    """What the filmmaking chat reads about this movie."""
    found, _ = film.standing()
    if film.closed:
        return [f'Part {film.n} is approved or released, so nobody looks at it any more.']
    if not found['by']:
        return [f'Nobody could look at Part {film.n}. {". ".join(found["missed"])}.',
                'Go on with the film, and tell the owner that nobody has checked it for broken bodies and clothes.']
    faults, left = broken(found), film.left()
    rough = len(found['faults']) - len(faults)
    aside = [f'It also saw {rough} rough {"place" if rough == 1 else "places"}, too small or too brief to be worth a '
             'repair.'] if rough else []
    if not left:
        word = 'Nothing is broken' if not faults else 'Nothing is left to repair'
        return [f'{word} in Part {film.n}. A fresh viewer looked at {found["shown"]} pictures of the movie '
                f'{film.sha[:12]}.', *aside]
    lines = [f'A fresh viewer calls {len(left)} {"thing" if len(left) == 1 else "things"} in Part {film.n} broken, in the '
             f'movie {film.sha[:12]}.']
    for k, fault in left.items():
        lines += described(film, k, fault)
    return [*lines, 'Look at the whole shot at full size, because small pictures have hidden faults like this before. '
            'Then repair it, make the review movie again and run this command again.',
            'If nothing is wrong there, say so instead. The owner will be told:', *explain(film.n, left), *aside]


def notes(film):
    """The message for a fresh filmmaking chat that repairs what is still broken, or nothing."""
    left = film.left()
    if not left:
        return []
    lines = [f'A fresh viewer looked at the review movie {film.sha[:12]}, one picture a second, and calls something in it '
             'broken. These notes come from that viewer. The owner has not seen this movie yet and is not in this chat, so '
             'ask nothing and wait for nobody.', '']
    for k, fault in left.items():
        lines += [*described(film, k, fault), '']
    return [*lines, 'Look at each of these shots at full size and in motion first, because small pictures have hidden '
            'faults like this before. Repair what is broken so that it looks right in every frame of its shot, and check '
            'the repair at full size before you make the new review movie. Everything else in the film stays as it is.', '',
            'If nothing is wrong there, leave it alone and say what the full-size picture shows. The owner will be told. If '
            'that goes for everything above, no new movie is needed.', '', *explain(film.n, left), '',
            'This is not an approval. Do not release.']


def tell(film):
    """What the owner should know about this movie, one line for each thing."""
    found, kept = film.standing()
    if not found:
        return [f'Nobody has checked this version for broken bodies and clothes. corner look {film.n} does it in a minute.']
    if not found['by']:
        return [f'Nobody could check this version for broken bodies and clothes. {". ".join(found["missed"])}.']
    lines = []
    for k, fault in broken(found).items():
        lines.append(f'Look at {when(fault)} yourself. A fresh viewer calls this broken: {what(fault)}. The filmmaking chat '
                     f'says it is fine: {kept[k]}' if k in kept else
                     f'Still broken at {when(fault)}: {what(fault)}. {fault["wrong"]}')
    return lines or ['A fresh viewer looked for broken bodies and clothes and found none.']
