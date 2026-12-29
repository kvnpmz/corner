"""Have somebody who didn't make a film look for broken bodies and clothes before its owner sees it.

A chat that makes a film knows what its pictures should show, and it mostly looks at them small. Part 53 reached its
owner four times with a broken arm that way. So a fresh chat gets one picture for every started second of every shot,
the page VIEWER.md and nothing else.

What it says is kept in the film's checks/viewing.jsonl, for one exact movie. Whatever it calls broken has to be repaired
or explained. Whatever it calls rough is only written down. No movie is sent twice, and when nobody could look, that is on
record too.
"""
import argparse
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
from datetime import datetime, timezone
from itertools import groupby
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get('VIEWER_ROOT') or HERE.parents[1])
GUIDE = HERE / 'VIEWER.md'
RECORD = 'checks/viewing.jsonl'
BY = ('claude:claude-opus-5-6', 'codex:gpt-6.3-astra')
"""Who looks. The second is only asked when the first could not answer."""
FPS, WIDTH, HEIGHT = 30, 720, 1280
EVERY, SCALE, STRIP = 30, 0.5, 44
MOST = 95
"""More pictures than this don't fit into one message, so a film with very many shots gets fewer for each."""
CLOSE, AROUND, BLINK = 3, 12, 10
"""A closer look takes every third frame up to 12 frames either side. What shows for fewer than 10 frames passes in a blink."""
MINUTES = 6
FINE, BROKEN, WRONG_CALL, NOBODY = 0, 1, 2, 4
FAULT = {'pictures': {'type': 'array', 'items': {'type': 'integer'}}, 'who': {'type': 'string'}, 'part': {'type': 'string'},
         'wrong': {'type': 'string'}, 'should': {'type': 'string'}, 'level': {'type': 'string', 'enum': ['broken', 'rough']}}
SEEN = {'picture': {'type': 'integer'}, 'seen': {'type': 'string'}}


def form(fields):
    return {'type': 'object', 'additionalProperties': False, 'required': list(fields), 'properties': fields}


ANSWER = form({'pictures': {'type': 'array', 'items': form(SEEN)}, 'faults': {'type': 'array', 'items': form(FAULT)}})
CLOSER = form({'pictures': {'type': 'array', 'items': form({**SEEN, 'fault': {'type': 'boolean'}})}})
AGAIN = """These pictures come from an animated film and are a tenth of a second apart. Somebody who saw only one of them reported this:

{}

Go through every picture. Write down what is at that place, and whether the same fault can be seen there."""


class Problem(Exception):
    """Something the person at the keyboard can put right."""


class NoAnswer(Exception):
    """One of the viewers could not look."""


def sha256(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def give_back(path):
    """Chats often run as root. A new file belongs to whoever owns the folder it is in."""
    if os.geteuid() == 0:
        owner = path.parent.stat()
        os.chown(path, owner.st_uid, owner.st_gid)


class Film:
    """One film in production, or a released one."""

    def __init__(self, n):
        self.n = n
        self.folder = ROOT / f'corner/episodes/part{n}'
        self.movie = ROOT / f'corner/films/part{n}.mp4'
        self.released = self.movie.is_file()
        if self.released:
            self.folder = ROOT / f'archive/corner/part{n}'
        else:
            self.movie = self.folder / 'candidate.mp4'
        if not self.movie.is_file():
            raise Problem(f'Part {n} has no review movie yet.')
        self.closed = self.released or (self.folder / 'checks/release/state.json').exists()
        self.sha = sha256(self.movie)

    def rows(self):
        path = self.folder / RECORD
        return [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.is_file() else []

    def note(self, **row):
        """Add a line to the film's record. Once a release has begun, the film stays as it was approved."""
        if self.closed:
            raise Problem(f'Part {self.n} is approved or released, so its record stays as it is.')
        path = self.folder / RECORD
        path.parent.mkdir(exist_ok=True)
        with path.open('a') as out:
            out.write(json.dumps(dict(at=f'{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}', sha256=self.sha, **row), ensure_ascii=False) + '\n')
        give_back(path)

    def standing(self):
        """The last look at exactly this movie and the reasons given for what stays. A failed look never hides one that worked."""
        look, kept = None, {}
        for row in self.rows():
            if row['sha256'] != self.sha:
                continue
            if 'fine' in row:
                kept[row['fine']] = row['why']
            elif row['by'] or look is None or not look['by']:
                look, kept = row, {}
        return look, kept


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
    pick = '+'.join(rf'eq(n\,{f})' for f in frames)
    done = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(movie), '-vf', f"select='{pick}'", '-fps_mode', 'passthrough',
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    size = WIDTH * HEIGHT * 3
    if done.returncode or len(done.stdout) != size * len(frames):
        raise Problem(f'{movie} gave {len(done.stdout) / size:.1f} of {len(frames)} pictures. {done.stderr.decode(errors="replace").strip()[-300:]}')
    return [Image.frombytes('RGB', (WIDTH, HEIGHT), done.stdout[i * size:(i + 1) * size]) for i in range(len(frames))]


def labelled(images, chosen):
    """The pictures as the viewer gets them, small like on a phone, each under a strip with its number, time and shot."""
    font = ImageFont.truetype(str(sorted((ROOT / 'corner/engine/fonts').rglob('*.ttf'))[0]), 26)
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


def ask(who, text, images, wanted=ANSWER):
    """Put a question and pictures to a fresh chat without tools. Returns its answer and how much it read and wrote."""
    service, _, model = who.partition(':')
    program = shutil.which(service)
    if not program:
        raise NoAnswer(f'the program {service} is missing')
    env = {k: os.environ[k] for k in ('PATH', 'HOME', 'LANG') if k in os.environ}
    env.update(CLAUDE_CODE_DISABLE_AUTO_MEMORY='1', CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1')
    with tempfile.TemporaryDirectory(prefix='viewer-') as empty:
        try:
            answer, tokens = VIEWERS[service][1](program, model, text, images, wanted, Path(empty), env)
            count, seen = len(images), {row['picture'] for row in answer['pictures']}
            if len(seen & set(range(1, count + 1))) < 0.9 * count:
                raise NoAnswer(f'it only looked at {len(seen)} of {count} pictures')
            return answer, tokens
        except subprocess.TimeoutExpired:
            raise NoAnswer(f'no answer within {MINUTES} minutes') from None
        except (ValueError, KeyError, TypeError) as exc:
            raise NoAnswer(f'an answer nobody can read, {exc}') from None


def events(text):
    return [json.loads(line) for line in text.splitlines() if line.startswith('{')]


def claude(program, model, text, images, wanted, empty, env):
    blocks = [{'type': 'text', 'text': text}]
    blocks += [{'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': base64.b64encode(b).decode()}} for b in images]
    done = subprocess.run(
        [program, '-p', '--model', model, '--input-format', 'stream-json', '--output-format', 'stream-json', '--verbose', '--tools', '',
         '--safe-mode', '--strict-mcp-config', '--no-session-persistence', '--json-schema', json.dumps(wanted),
         '--system-prompt', 'You check pictures from an animated film for mistakes.'],
        input=json.dumps({'type': 'user', 'message': {'role': 'user', 'content': blocks}}) + '\n',
        capture_output=True, text=True, cwd=empty, timeout=MINUTES * 60, env=env)
    last = next((e for e in reversed(events(done.stdout)) if e.get('type') == 'result'), {})
    if last.get('is_error') or not last.get('structured_output'):
        raise NoAnswer(str(last.get('result') or done.stderr or f'it ended with code {done.returncode}').strip()[-200:])
    used = last.get('usage') or {}
    return last['structured_output'], dict(read=sum(used.get(k) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens')),
                                           wrote=used.get('output_tokens'))


def codex(program, model, text, images, wanted, empty, env):
    names = []
    for i, data in enumerate(images, 1):
        names += ['-i', str(empty / f'{i:03d}.jpg')]
        Path(names[-1]).write_bytes(data)
    (empty / 'schema.json').write_text(json.dumps(wanted))
    done = subprocess.run(
        [program, 'exec', '-m', model, '--json', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--ignore-rules', '-s', 'read-only',
         '-C', str(empty), '--output-schema', str(empty / 'schema.json'), '-o', str(empty / 'answer.json'), *names, '-'],
        input=text, capture_output=True, text=True, cwd=empty, timeout=MINUTES * 60, env=env)
    answer = empty / 'answer.json'
    if done.returncode or not answer.exists() or not answer.read_text().strip():
        failed = [e.get('message') or (e.get('error') or {}).get('message') for e in events(done.stdout) if e.get('type') in ('error', 'turn.failed')]
        raise NoAnswer(str(next(filter(None, failed), done.stderr or f'it ended with code {done.returncode}')).strip()[-200:])
    used = next((e['usage'] for e in reversed(events(done.stdout)) if e.get('usage')), {})
    return json.loads(answer.read_text()), dict(read=used.get('input_tokens'), wrote=used.get('output_tokens'))


VIEWERS = {'claude': ('Claude', claude), 'codex': ('GPT', codex)}
"""Every service that can look, with its name for people and the function that asks it. Each function takes the same page and
pictures and returns the same kind of answer, so another service is one more function and one more entry here."""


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


def time_them(who, movie, shots, faults):
    """Have the same viewer look at the frames around each fault, and note for how many of them it shows."""
    spans, chosen, asked = {s['id']: range(s['start'], s['end']) for s in shots}, [], []
    for fault in faults:
        for place in fault['places']:
            frame, = place['frames']
            near = [(place['shot'], f) for f in range(frame - AROUND, frame + AROUND + 1, CLOSE) if f in spans[place['shot']]]
            asked.append((fault, range(len(chosen) + 1, len(chosen) + len(near) + 1)))
            chosen += near
    frames = sorted({frame for _, frame in chosen})
    image = dict(zip(frames, stills(movie, frames)))
    lines = [f'Pictures {k[0]} to {k[-1]}: {fault["who"]}, {fault["part"]}. {fault["wrong"]}' for fault, k in asked]
    answer, tokens = ask(who, AGAIN.format('\n'.join(lines)), labelled([image[frame] for _, frame in chosen], chosen), CLOSER)
    shows = {row['picture'] for row in answer['pictures'] if row['fault']}
    for fault, numbers in asked:
        fault['lasts'] = max(fault.get('lasts', 0), CLOSE * longest(k in shows for k in numbers))
    return tokens


def study(movie, shots, by=BY):
    """Show a movie to the first viewer who can look. Returns what goes on record and the pictures at full size.

    A fault that shows in two pictures of a shot is there to be seen. One that shows in a single picture may be gone in a blink,
    and nobody sends a film back for that, so it gets a closer look."""
    chosen = picks(shots)
    images = stills(movie, [frame for _, frame in chosen])
    small, text, missed = labelled(images, chosen), GUIDE.read_text(), []
    row = dict(by=None, shown=len(chosen), guide=hashlib.sha256(text.encode()).hexdigest()[:12])
    for who in by:
        began = time.time()
        try:
            answer, tokens = ask(who, text, small)
            faults = placed(answer['faults'], chosen)
        except NoAnswer as exc:
            missed.append(f'{VIEWERS[who.partition(":")[0]][0]}: {exc}')
            continue
        once = [f for f in faults if f['level'] == 'broken' and all(len(place['frames']) == 1 for place in f['places'])]
        try:
            more = time_them(who, movie, shots, once) if once else {}
        except NoAnswer:
            more = {}
        for fault in once:
            fault['level'] = 'broken' if fault.get('lasts', BLINK) >= BLINK else 'rough'
        row.update(by=who, seconds=round(time.time() - began), tokens={k: (v or 0) + (more.get(k) or 0) for k, v in tokens.items()}, faults=faults)
        break
    return dict(row, missed=missed), dict(zip([frame for _, frame in chosen], images))


def broken(look):
    """What the viewer called broken, by number."""
    return dict(enumerate((f for f in (look or {}).get('faults', []) if f['level'] == 'broken'), 1))


def look(film):
    """Show the review movie to a viewer unless somebody has looked at exactly this one already."""
    found, _ = film.standing()
    if film.closed or found and found['by']:
        return
    shots = json.loads((film.folder / 'shots.json').read_text())['shots']
    row, images = study(film.movie, shots)
    if sha256(film.movie) != film.sha:
        raise Problem('The movie was replaced while the viewer looked at it. Run this again when the build is done.')
    home = film.folder / 'work/viewer'
    for folder in (home.parent, home):
        if not folder.is_dir():
            folder.mkdir()
            give_back(folder)
    for k, fault in broken(row).items():
        for place in fault['places']:
            path = home / f'{film.sha[:12]}_{k}_{place["shot"]}.png'
            images[place['frames'][len(place['frames']) // 2]].save(path)
            give_back(path)
            place['picture'] = path.relative_to(film.folder).as_posix()
    film.note(**row)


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


def described(film, k, fault):
    """One finding for the chat that has to repair it."""
    lines = [f'{k}. {fault["who"]}, {fault["part"]}.', f'   Wrong: {fault["wrong"]}', f'   Should be: {fault["should"]}']
    return lines + [f'   {stretch(place["frames"])}, shot {place["shot"]}, frame{"s" if len(place["frames"]) > 1 else ""} {listed(place["frames"])}, at full size: '
                    f'{film.folder / place["picture"]}' for place in fault['places']]


def explain(film, numbers):
    return [f'{HERE / "look"} {film.n} --fine {k} "WHAT THE FULL-SIZE PICTURE SHOWS INSTEAD"' for k in numbers]


def report(film):
    """What the filmmaking chat reads, and the exit code that goes with it."""
    found, kept = film.standing()
    if film.closed:
        return [f'Part {film.n} is approved or released, so nobody looks at it any more.'], FINE
    if not found['by']:
        return [f'Nobody could look at Part {film.n}. {". ".join(found["missed"])}.',
                'Go on with the film, and tell the owner that nobody has checked it for broken bodies and clothes.'], NOBODY
    faults = broken(found)
    left = {k: f for k, f in faults.items() if k not in kept}
    rough = len(found['faults']) - len(faults)
    aside = [f'It also saw {rough} rough {"place" if rough == 1 else "places"}, too small or too brief to be worth a repair.'] if rough else []
    if not left:
        word = 'Nothing is broken' if not faults else 'Nothing is left to repair'
        return [f'{word} in Part {film.n}. A fresh viewer looked at {found["shown"]} pictures of the movie {film.sha[:12]}.', *aside], FINE
    lines = [f'A fresh viewer calls {len(left)} {"thing" if len(left) == 1 else "things"} in Part {film.n} broken, in the movie {film.sha[:12]}.']
    for k, fault in left.items():
        lines += described(film, k, fault)
    return [*lines, 'Look at the whole shot at full size, because small pictures have hidden faults like this before. Then repair it, make the review '
            'movie again and run this command again.', 'If nothing is wrong there, say so instead. The owner will be told:',
            *explain(film, left), *aside], BROKEN


def notes(film):
    """The message for a fresh filmmaking chat that repairs what is still broken, or nothing."""
    found, kept = film.standing()
    left = {k: f for k, f in broken(found).items() if k not in kept}
    if not left:
        return []
    lines = [f'A fresh viewer looked at the review movie {film.sha[:12]}, one picture a second, and calls something in it broken. These notes come from that '
             'viewer. The owner has not seen this movie yet and is not in this chat, so ask nothing and wait for nobody.', '']
    for k, fault in left.items():
        lines += [*described(film, k, fault), '']
    return [*lines, 'Look at each of these shots at full size and in motion first, because small pictures have hidden faults like this before. Repair what is broken '
            'so that it looks right in every frame of its shot, and check the repair at full size before you make the new review movie. Everything else in the '
            'film stays as it is.', '', 'If nothing is wrong there, leave it alone and say what the full-size picture shows. The owner will be told. If that goes '
            'for everything above, no new movie is needed.', '', *explain(film, left), '', 'This is not an approval. Do not release.']


def tell(film):
    """What the owner should know about this movie, one line for each thing."""
    found, kept = film.standing()
    if not found:
        return ['Nobody has checked this version for broken bodies and clothes.']
    if not found['by']:
        return [f'Nobody could check this version for broken bodies and clothes. {". ".join(found["missed"])}.']
    lines = []
    for k, fault in broken(found).items():
        what = f'{fault["who"]}, {fault["part"]}'
        lines.append(f'Look at {when(fault)} yourself. A fresh viewer calls this broken: {what}. The filmmaking chat says it is fine: {kept[k]}' if k in kept
                     else f'Still broken at {when(fault)}: {what}. {fault["wrong"]}')
    return lines or ['A fresh viewer looked for broken bodies and clothes and found none.']


def elsewhere(args):
    """Look at any movie, for example to try out a change. Nothing is kept."""
    if not args.shots:
        raise Problem('Name the shots.json of that movie with --shots.')
    row, _ = study(Path(args.movie), json.loads(Path(args.shots).read_text())['shots'], (args.by,) if args.by else BY)
    if args.json:
        print(json.dumps(row, indent=1, ensure_ascii=False))
    else:
        for fault in row.get('faults', []):
            print(f'{fault["level"]:6} {when(fault)} in {listed(place["shot"] for place in fault["places"])}: {fault["who"]}, {fault["part"]}: {fault["wrong"]}')
        print(f'{row["shown"]} pictures, {row.get("seconds")} s, by {row["by"] or "nobody"}', *row['missed'], sep=' • ')
    return FINE if row['by'] else NOBODY


def main(argv=None):
    p = argparse.ArgumentParser(prog='look', description='Have a fresh viewer look for broken bodies and clothes in a review movie. '
                                'It ends with 0 when nothing is left to do, 1 when something is broken and 4 when nobody could look.')
    p.add_argument('part', type=int, nargs='?', help='the number of the film')
    ways = p.add_mutually_exclusive_group()
    ways.add_argument('--fine', nargs=2, metavar=('NUMBER', 'REASON'), help='say why a finding needs no repair')
    ways.add_argument('--notes', action='store_true', help='print the message for a chat that repairs what is broken')
    ways.add_argument('--tell', action='store_true', help='print what the owner should know, without looking')
    ways.add_argument('--movie', help='look at any movie and keep nothing')
    p.add_argument('--shots', help='the shots.json that belongs to --movie')
    p.add_argument('--by', help='who looks at --movie, for example codex:gpt-6.3-astra')
    p.add_argument('--json', action='store_true', help='with --movie, print everything the viewer said')
    args = p.parse_args(argv)
    try:
        if args.movie:
            return elsewhere(args)
        if args.part is None:
            p.error('name the number of the film')
        film = Film(args.part)
        if args.fine:
            number, reason = args.fine
            left = broken(film.standing()[0])
            if not number.isdigit() or int(number) not in left:
                raise Problem(f'There is no finding {number} for this movie.')
            if len(reason.split()) < 4:
                raise Problem('Say in a sentence what the full-size picture shows.')
            film.note(fine=int(number), why=' '.join(reason.split()))
        if args.tell or args.notes:
            print(*(tell if args.tell else notes)(film), sep='\n')
            return FINE
        look(film)
        lines, code = report(film)
        print(*lines, sep='\n')
        return code
    except (Problem, OSError, ValueError, KeyError) as exc:
        print(f'{exc}' if isinstance(exc, Problem) else f'{type(exc).__name__}: {exc}', file=sys.stderr)
        return WRONG_CALL


if __name__ == '__main__':
    sys.exit(main())
