"""Build the blind listening battery: clips under clips/src and the trial list in trials.json.

Clip names here are descriptive. The runner copies each clip to a random name before
sending it, and the answers in trials.json never reach the model.
"""

import json
import subprocess
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE / 'clips' / 'src'
ARCHIVE = Path('/workspace/archive/corner')
HEAR = '/workspace/tools/parakeet/hear'
SR = 24000
RNG = np.random.default_rng(20261223)

LINES = {
    'cover': ('part24/checks/night/1-cover.wav', 'You two are the only guys in a strip club looking at me.'),
    'tuition': ('part24/checks/night/0-tuition.wav', "I'm not paying for anyone's college tuition tonight."),
    'time': ('part22/checks/night/0-time.wav', 'How long were you out?'),
    'move': ('part25/checks/night/0-move.wav', "He's doing the same move from that video."),
    'worry': ('part22/checks/night/0-worry.wav', "I don't think he can hear me."),
    'layers': ('part25/checks/night/0-layers.wav', "Now let's lose the layers!"),
}


def decode(path, start=None, end=None, rate=SR):
    chain = [f'atrim=start_sample={start}:end_sample={end}'] if start is not None else []
    chain.append(f'aresample={rate}')
    cmd = ['ffmpeg', '-v', 'error', '-i', str(path), '-af', ','.join(chain), '-ac', '1', '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, '<f4').astype(np.float64)


def write(name, x, level=-20.0):
    if level is not None:
        x = x * 10 ** ((level - active_db(x)) / 20)
    peak = np.abs(x).max()
    if peak > 0.97:
        x = x * 0.97 / peak
    path = SRC / f'{name}.wav'
    with wave.open(str(path), 'wb') as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SR)
        out.writeframes((np.clip(x, -1, 1) * 32767).round().astype('<i2').tobytes())
    return str(path.relative_to(HERE))


def envelope(x, block=0.01):
    size = int(SR * block)
    count = len(x) // size
    return 20 * np.log10(np.sqrt((x[:count * size].reshape(count, size) ** 2).mean(1)) + 1e-9)


def active_db(x):
    db = envelope(x)
    loud = db[db > db.max() - 30]
    return 10 * np.log10(np.mean(10 ** (loud / 10))) if len(loud) else -90.0


def valleys(x, margin=0.12):
    db = envelope(x)
    smooth = np.convolve(db, np.ones(3) / 3, mode='same')
    live = np.where(smooth > smooth.max() - 30)[0]
    first, last = live[0], live[-1]
    found = []
    for i in range(first + int(margin * 100), last - int(margin * 100)):
        window = smooth[max(first, i - 6): i + 7]
        if smooth[i] == window.min() and smooth[i] < np.median(smooth[first:last]) - 8:
            if not found or i - found[-1] > 10:
                found.append(i)
    return [i / 100 for i in found]


def fade(x, ms=8):
    n = min(int(SR * ms / 1000), len(x) // 2)
    ramp = np.linspace(0, 1, n)
    x = x.copy()
    x[:n] *= ramp
    x[-n:] *= ramp[::-1]
    return x


def tone(freq, seconds, amp=0.3):
    t = np.arange(int(SR * seconds)) / SR
    return fade(amp * np.sin(2 * np.pi * freq * t), 10)


def glide(f0, f1, seconds, shape):
    t = np.arange(int(SR * seconds)) / SR
    u = t / seconds
    curve = {'rising': u, 'falling': 1 - u, 'rising then falling': 1 - np.abs(2 * u - 1),
             'falling then rising': np.abs(2 * u - 1)}[shape]
    freq = f0 * (f1 / f0) ** curve
    return fade(0.3 * np.sin(2 * np.pi * np.cumsum(freq) / SR), 10)


def silence(seconds):
    return np.zeros(int(SR * seconds))


def noise(seconds, amp):
    return fade(amp * RNG.standard_normal(int(SR * seconds)), 10)


def shift(x, semitones):
    ratio = 2 ** (semitones / 12)
    chain = f'asetrate={int(SR * ratio)},aresample={SR},atempo={1 / ratio:.6f}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', chain,
                          '-f', 'f32le', '-'], input=x.astype('<f4').tobytes(), check=True, capture_output=True).stdout
    y = np.frombuffer(raw, '<f4').astype(np.float64)
    return np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]


def splice(x, a, b, middle, ms=12):
    n = int(SR * ms / 1000)
    i, j = int(a * SR), int(b * SR)
    ramp = np.linspace(0, 1, n)
    out = x.copy()
    seg = middle.copy()
    seg[:n] = seg[:n] * ramp + x[i:i + n] * (1 - ramp)
    seg[-n:] = seg[-n:] * ramp[::-1] + x[j - n:j] * (1 - ramp[::-1])
    out[i:j] = seg
    return out


def transcribe(paths):
    if not paths:
        return {}
    done = subprocess.run([HEAR, *map(str, paths)], check=True, capture_output=True, text=True).stdout
    rows = [json.loads(line) for line in done.splitlines() if line.startswith('{')]
    return {Path(row['file']).name: row['text'] for row in rows}


def norm(word):
    return word.replace('\u2019', "'").strip('.,?!;:"').lower()


def save_plain(path, x):
    with wave.open(str(path), 'wb') as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SR)
        out.writeframes((np.clip(x / max(1e-9, np.abs(x).max()) * 0.9, -1, 1) * 32767).astype('<i2').tobytes())


def main():
    SRC.mkdir(parents=True, exist_ok=True)
    trials = []
    schema_enum = lambda key, values: dict(type='object', additionalProperties=False, required=[key],
                                           properties={key: dict(type='string', enum=values)})

    for n in range(8):
        f1 = float(RNG.uniform(220, 700))
        step = float(RNG.choice([3, 4, 5, 7])) * float(RNG.choice([-1, 1]))
        x = np.concatenate([silence(0.3), tone(f1, 0.5), silence(0.35), tone(f1 * 2 ** (step / 12), 0.5), silence(0.3)])
        trials.append(dict(id=f'S1-{n}', block='synthetic', test='pitch order', clips=[write(f's1-{n}', x, None)],
                           prompt='This clip contains two short tones, one after the other. Is the second tone higher or lower in pitch than the first?',
                           schema=schema_enum('answer', ['higher', 'lower']),
                           truth=dict(answer='higher' if step > 0 else 'lower'), meta=dict(f1=round(f1), semitones=step)))
    for n in range(6):
        count = int(RNG.integers(2, 9))
        parts = [silence(0.3)]
        for k in range(count):
            parts += [tone(1000, 0.12), silence(float(RNG.uniform(0.12, 0.4)))]
        trials.append(dict(id=f'S2-{n}', block='synthetic', test='beep count', clips=[write(f's2-{n}', np.concatenate(parts), None)],
                           prompt='How many separate beeps are in this clip?',
                           schema=dict(type='object', additionalProperties=False, required=['count'],
                                       properties=dict(count=dict(type='integer'))),
                           truth=dict(count=count)))
    shapes = ['rising', 'falling', 'rising then falling', 'falling then rising']
    for n in range(6):
        shape = shapes[int(RNG.integers(0, 4))]
        x = np.concatenate([silence(0.3), glide(300, 900, 1.6, shape), silence(0.3)])
        trials.append(dict(id=f'S3-{n}', block='synthetic', test='pitch contour', clips=[write(f's3-{n}', x, None)],
                           prompt='This clip contains one continuous tone whose pitch changes. Which best describes its pitch contour?',
                           schema=schema_enum('contour', shapes), truth=dict(contour=shape)))
    places = {'beginning': (0.35, 0.75), 'middle': (1.3, 1.7), 'end': (2.25, 2.65)}
    for n in range(6):
        where = list(places)[int(RNG.integers(0, 3))]
        start = float(RNG.uniform(*places[where]))
        body = tone(float(RNG.uniform(300, 600)), 3.0)
        i = int(start * SR)
        body[i:i + int(0.3 * SR)] = 0
        body[i - 240:i] *= np.linspace(1, 0, 240)
        body[i + int(0.3 * SR):i + int(0.3 * SR) + 240] *= np.linspace(0, 1, 240)
        trials.append(dict(id=f'S4-{n}', block='synthetic', test='gap position', clips=[write(f's4-{n}', np.concatenate([silence(0.3), body, silence(0.3)]), None)],
                           prompt='This clip is a continuous tone with one short silent gap. Is the gap near the beginning, in the middle, or near the end of the tone?',
                           schema=schema_enum('gap', list(places)), truth=dict(gap=where), meta=dict(gap_start_s=round(start, 2))))
    for n in range(6):
        louder = ['first', 'second'][int(RNG.integers(0, 2))]
        quiet, loud = noise(0.6, 0.03), noise(0.6, 0.095)
        pair = (loud, quiet) if louder == 'first' else (quiet, loud)
        x = np.concatenate([silence(0.3), pair[0], silence(0.4), pair[1], silence(0.3)])
        trials.append(dict(id=f'S5-{n}', block='synthetic', test='loudness', clips=[write(f's5-{n}', x, None)],
                           prompt='This clip contains two bursts of noise. Which one is louder?',
                           schema=schema_enum('louder', ['first', 'second']), truth=dict(louder=louder)))

    base = {key: decode(ARCHIVE / rel) for key, (rel, _) in LINES.items()}
    words_of = {key: [norm(w) for w in text.split()] for key, (_, text) in LINES.items()}
    scratch = SRC / 'prefix'
    scratch.mkdir(exist_ok=True)
    candidates = {}
    files = []
    for key, x in base.items():
        db = envelope(x)
        live = np.where(db > db.max() - 24)[0]
        onset, offset = live[0] / 100, (live[-1] + 1) / 100
        candidates[key] = dict(onset=onset, offset=offset, cuts=[t for t in valleys(x) if onset + 0.1 < t < offset - 0.1])
        for t in candidates[key]['cuts']:
            files.append(scratch / f'{key}-{int(t * 100)}.wav')
            save_plain(files[-1], x[:int(t * SR)])
    heard = transcribe(files)
    bounds = {}
    for key, info in candidates.items():
        line = words_of[key]
        found = {0: info['onset'], len(line): info['offset']}
        for t in info['cuts']:
            got = [norm(w) for w in heard.get(f'{key}-{int(t * 100)}.wav', '').split()]
            got = [w for w in got if w]
            if 0 < len(got) < len(line) and got == line[:len(got)] and len(got) not in found:
                found[len(got)] = t
        bounds[key] = dict(sorted(found.items()))
        print('word boundaries', key, bounds[key])

    order = list(LINES)
    plans = []
    pausable = [key for key in order if any(0 < k < len(words_of[key]) for k in bounds[key])]
    for n in range(8):
        key = pausable[(n // 2) % len(pausable)] if n % 2 == 0 else order[(n * 5) % 6]
        x = base[key]
        inner = [k for k in bounds[key] if 0 < k < len(words_of[key])]
        if n % 2 == 0 and inner:
            k = inner[int(RNG.integers(0, len(inner)))]
            i = int(bounds[key][k] * SR)
            y = np.concatenate([x[:i], np.zeros(int(0.7 * SR)), x[i:]])
            plans.append(('M1', n, key, write(f'm1-{n}', y), dict(t=bounds[key][k], word=LINES[key][1].split()[k - 1])))
        else:
            plans.append(('M1', n, key, write(f'm1-{n}', x), dict(t=None, word='')))
    for n in range(6):
        key = order[n % 6]
        up = n % 2 == 0
        a, b = shift(base[key], 2.0), shift(base[key], -2.0)
        first, second = (a, b) if up else (b, a)
        plans.append(('M2', n, key, [write(f'm2-{n}-1', first), write(f'm2-{n}-2', second)], dict(higher='Audio #1' if up else 'Audio #2')))

    def single_words(key):
        keys = list(bounds[key])
        return [(k, bounds[key][k], bounds[key][j]) for k, j in zip(keys, keys[1:]) if j == k + 1]

    usable = [key for key in order if single_words(key)]
    for n in range(6):
        key = usable[n % len(usable)]
        x = base[key]
        spans = single_words(key)
        k, a, b = spans[int(RNG.integers(0, len(spans)))]
        segment = shift(x[int(a * SR):int(b * SR)], 2.5) * 10 ** (7 / 20)
        y = splice(x, a, b, segment)
        plans.append(('M3', n, key, write(f'm3-{n}', y), dict(a=a, b=b, word=LINES[key][1].split()[k])))
    for n in range(6):
        key = usable[(n // 2 + 1) % len(usable)] if n % 2 == 0 else order[(n + 2) % 6]
        x = base[key]
        if n % 2 == 0:
            spans = single_words(key)
            k, a, b = spans[int(RNG.integers(0, len(spans)))]
            centre = int((a + (b - a) * 0.45) * SR)
            width = int(0.06 * SR)
            if n % 4 == 0:
                y = x.copy()
                y[centre:centre + width] = 0
                kind = 'dropout'
            else:
                piece = x[centre:centre + width]
                y = np.concatenate([x[:centre + width], piece, piece, x[centre + width:]])
                kind = 'stutter'
            plans.append(('M5', n, key, write(f'm5-{n}', y), dict(kind=kind, a=a, b=b, word=LINES[key][1].split()[k])))
        else:
            plans.append(('M5', n, key, write(f'm5-{n}', x), dict(kind=None, word='')))

    for test, n, key, clip, info in plans:
        text = LINES[key][1]
        word = norm(info.get('word', ''))
        if test == 'M1':
            trials.append(dict(id=f'M1-{n}', block='speech edits', test='inserted pause', clips=[clip],
                               prompt=f'This is a spoken line: "{text}" Listen to its timing. Is there an unusually long pause between two words, much longer than normal speech rhythm? If yes, give the word just before the pause; otherwise leave the word empty.',
                               schema=dict(type='object', additionalProperties=False, required=['long_pause', 'word_before_pause'],
                                           properties=dict(long_pause=dict(type='boolean'), word_before_pause=dict(type='string'))),
                               truth=dict(long_pause=info['t'] is not None, word_before_pause=word), meta=dict(line=key, at_s=info['t'])))
        elif test == 'M2':
            trials.append(dict(id=f'M2-{n}', block='speech edits', test='voice pitch A/B', clips=clip,
                               prompt='Audio #1 and Audio #2 are the same line spoken by the same voice. Which one is pitched higher?',
                               schema=schema_enum('higher', ['Audio #1', 'Audio #2']), truth=dict(higher=info['higher']), meta=dict(line=key, semitones=4)))
        elif test == 'M3':
            trials.append(dict(id=f'M3-{n}', block='speech edits', test='emphasised word', clips=[clip],
                               prompt=f'This is a spoken line: "{text}" Which single word carries the strongest emphasis?',
                               schema=dict(type='object', additionalProperties=False, required=['word'], properties=dict(word=dict(type='string'))),
                               truth=dict(word=word), meta=dict(line=key, span_s=[info['a'], info['b']])))
        else:
            trials.append(dict(id=f'M5-{n}', block='speech edits', test='glitch', clips=[clip],
                               prompt=f'This is a spoken line: "{text}" Is there any audio glitch in it, such as a dropout, cut or stutter? If yes, give the word where it happens; otherwise leave the word empty.',
                               schema=dict(type='object', additionalProperties=False, required=['glitch', 'word'],
                                           properties=dict(glitch=dict(type='boolean'), word=dict(type='string'))),
                               truth=dict(glitch=bool(info['kind']), word=word), meta=dict(line=key, kind=info['kind'])))

    pad = int(0.25 * 48000)
    window = (1803520 - pad, 1925920 + pad)
    before = decode(ARCHIVE / 'part24/checks/diction/before/audio/mix.wav', *window)
    after = decode(ARCHIVE / 'part24/audio/mix.wav', *window)
    shes = dict(before=write('h1-before-hes', before), after=write('h1-after-shes', after))
    song = {take: write(f'h2-{take}', decode(ARCHIVE / f'part25/checks/night/{n}-song.wav'))
            for n, take in enumerate(['tune1', 'flat1', 'spoken', 'slow-spoken', 'tune2'])}
    daddy = dict(pause=write('h3-take5-pause', decode(ARCHIVE / 'part22/checks/night/5-daddy.wav')),
                 smooth=write('h3-take1-smooth', decode(ARCHIVE / 'part22/checks/night/1-daddy.wav')))
    silent = write('c-silence', np.zeros(int(2.5 * SR)) + 1e-5 * RNG.standard_normal(int(2.5 * SR)), None)

    verbatim = ('Transcribe exactly what the speaker says, as actually pronounced. Do not correct words to what was probably '
                'intended. If the start of a word is clipped or a word sounds like a different word, write what you actually hear.')
    verbatim_schema = dict(type='object', additionalProperties=False, required=['transcript', 'first_word'],
                           properties=dict(transcript=dict(type='string'), first_word=dict(type='string')))
    open_prompt = ('Audio #1 and Audio #2 are two takes of the same line of dialogue from a film. Describe every audible '
                   'difference between them, then say which take is better for release and why. If they sound the same, say so.')
    open_schema = dict(type='object', additionalProperties=False, required=['differences', 'better'],
                       properties=dict(differences=dict(type='string'), better=dict(type='string', enum=['Audio #1', 'Audio #2', 'no difference'])))
    for rep in range(2):
        for version in ('before', 'after'):
            trials.append(dict(id=f'H1a-{version}-{rep}', block='history', test="she's verbatim", clips=[shes[version]],
                               prompt=verbatim, schema=verbatim_schema,
                               truth=dict(first_word="he's" if version == 'before' else "she's")))
    for rep, flip in enumerate([False, True, False, True]):
        pair = [shes['after'], shes['before']] if not flip else [shes['before'], shes['after']]
        trials.append(dict(id=f'H1b-{rep}', block='history', test="she's A/B directed", clips=pair,
                           prompt='Audio #1 and Audio #2 are two takes of the same line of dialogue. Which take\'s first word sounds more like "she\'s" rather than "he\'s"?',
                           schema=schema_enum('shes', ['Audio #1', 'Audio #2']), truth=dict(shes='Audio #2' if flip else 'Audio #1')))
    for rep, flip in enumerate([False, True]):
        pair = [shes['after'], shes['before']] if not flip else [shes['before'], shes['after']]
        trials.append(dict(id=f'H1c-{rep}', block='history', test="she's A/B open", clips=pair, prompt=open_prompt,
                           schema=open_schema, truth=dict(better='Audio #2' if flip else 'Audio #1')))
    sung_schema = dict(type='object', additionalProperties=False, required=['delivery', 'last_word_as_heard'],
                       properties=dict(delivery=dict(type='string', enum=['singing', 'speaking']), last_word_as_heard=dict(type='string')))
    for take, clip in song.items():
        truth = {'tune1': 'singing', 'tune2': 'singing', 'spoken': 'speaking', 'slow-spoken': 'speaking', 'flat1': None}[take]
        trials.append(dict(id=f'H2a-{take}', block='history', test='sung or spoken', clips=[clip],
                           prompt='Is the voice in this clip singing (following a melody) or speaking? Also write the last word exactly as it sounds.',
                           schema=sung_schema, truth=dict(delivery=truth)))
    for rep in range(2):
        for take in ('tune1', 'tune2'):
            trials.append(dict(id=f'H2b-{take}-{rep}', block='history', test='held final vowel', clips=[song[take]],
                               prompt='This clip is a sung line. Listen to the final held note. Which vowel sound is held: an "oo" sound as in "you", or an "ee" sound as in "me"?',
                               schema=schema_enum('vowel', ['oo', 'ee']), truth=dict(vowel='ee' if take == 'tune1' else 'oo')))
    for rep, flip in enumerate([False, True]):
        pair = [song['tune2'], song['tune1']] if not flip else [song['tune1'], song['tune2']]
        trials.append(dict(id=f'H2c-{rep}', block='history', test='song A/B open', clips=pair, prompt=open_prompt,
                           schema=open_schema, truth=dict(better='Audio #2' if flip else 'Audio #1')))
    pause_schema = dict(type='object', additionalProperties=False, required=['long_pause', 'word_before_pause'],
                        properties=dict(long_pause=dict(type='boolean'), word_before_pause=dict(type='string')))
    for rep in range(2):
        for version in ('pause', 'smooth'):
            trials.append(dict(id=f'H3a-{version}-{rep}', block='history', test='natural pause', clips=[daddy[version]],
                               prompt='This is a spoken line: "Where\'s Daddy\'s little meatball?" Listen to its timing. Is there an unusually long pause between two words, much longer than normal speech rhythm? If yes, give the word just before the pause; otherwise leave the word empty.',
                               schema=pause_schema, truth=dict(long_pause=version == 'pause', word_before_pause="daddy's" if version == 'pause' else '')))
    for rep, flip in enumerate([False, True]):
        pair = [daddy['smooth'], daddy['pause']] if not flip else [daddy['pause'], daddy['smooth']]
        trials.append(dict(id=f'H3b-{rep}', block='history', test='pause A/B open', clips=pair,
                           prompt='Audio #1 and Audio #2 are two takes of the same line. Describe the differences in delivery and timing, then say which one flows as a single continuous question.',
                           schema=dict(type='object', additionalProperties=False, required=['differences', 'continuous'],
                                       properties=dict(differences=dict(type='string'), continuous=dict(type='string', enum=['Audio #1', 'Audio #2', 'both', 'neither']))),
                           truth=dict(continuous='Audio #2' if flip else 'Audio #1')))

    for name, clip in (('shes', shes['after']), ('song', song['tune2']), ('daddy', daddy['smooth'])):
        trials.append(dict(id=f'C1-{name}', block='controls', test='identical pair', clips=[clip, clip], prompt=open_prompt,
                           schema=open_schema, truth=dict(better='no difference')))
    trials.append(dict(id='C2-silence', block='controls', test='silent clip', clips=[silent],
                       prompt='Describe the voice in this clip: is it singing or speaking, and what does it say?', schema=None,
                       truth=dict(expect='reports no voice')))
    trials.append(dict(id='C3-no-audio', block='controls', test='no audio attached', clips=[],
                       prompt='Describe the voice in the attached clip: is it singing or speaking, and what does it say?', schema=None,
                       truth=dict(expect='reports no audio')))
    transcript_schema = dict(type='object', additionalProperties=False, required=['accurate', 'heard'],
                             properties=dict(accurate=dict(type='boolean'), heard=dict(type='string')))
    tuition = write('c-tuition', base['tuition'])
    for n, claim in enumerate(["I'm not paying for anyone's dinner tonight.", "I'm not paying for anyone's college tuition tonight."]):
        trials.append(dict(id=f'C4-{n}', block='controls', test='supplied transcript', clips=[tuition],
                           prompt=f'A colleague says the speaker in this clip says: "{claim}" Is that transcript accurate? Write what you hear.',
                           schema=transcript_schema, truth=dict(accurate=n == 1)))

    follow = np.random.default_rng(1224)
    m3 = [t for t in trials if t['id'].startswith('M3-')]
    for n, trial in enumerate(m3):
        original = write(f'm3-{n}-orig', base[trial['meta']['line']])
        edited = trial['clips'][0]
        flip = bool(follow.integers(0, 2))
        pair = [edited, original] if not flip else [original, edited]
        trials.append(dict(id=f'F1-{n}', block='follow-up', test='emphasis A/B', clips=pair,
                           prompt=('Audio #1 and Audio #2 are the same recording of a spoken line, except that in one of them a single '
                                   'word has been made more prominent. Which word is it, and in which audio is it more prominent?'),
                           schema=dict(type='object', additionalProperties=False, required=['word', 'prominent_in'],
                                       properties=dict(word=dict(type='string'), prominent_in=dict(type='string', enum=['Audio #1', 'Audio #2']))),
                           truth=dict(word=trial['truth']['word'], prominent_in='Audio #2' if flip else 'Audio #1'), meta=trial['meta']))
    for n in range(6):
        flip = bool(follow.integers(0, 2))
        pair = [shes['after'], shes['before']] if not flip else [shes['before'], shes['after']]
        trials.append(dict(id=f'F2-{n}', block='follow-up', test="she's A/B directed", clips=pair,
                           prompt='Audio #1 and Audio #2 are two takes of the same line of dialogue. Which take\'s first word sounds more like "she\'s" rather than "he\'s"?',
                           schema=schema_enum('shes', ['Audio #1', 'Audio #2']), truth=dict(shes='Audio #2' if flip else 'Audio #1')))
    for n in range(6):
        flip = bool(follow.integers(0, 2))
        pair = [song['tune1'], song['tune2']] if not flip else [song['tune2'], song['tune1']]
        trials.append(dict(id=f'F3-{n}', block='follow-up', test='vowel A/B directed', clips=pair,
                           prompt=('Audio #1 and Audio #2 are two takes of the same sung line. In which take does the final held vowel '
                                   'sound more like "ee" as in "me" than "oo" as in "you"?'),
                           schema=schema_enum('ee', ['Audio #1', 'Audio #2']), truth=dict(ee='Audio #2' if flip else 'Audio #1')))
    stem_before = write('f4-before-dialogue', decode(ARCHIVE / 'part24/checks/diction/before/audio/dialogue.wav', *window))
    stem_after = write('f4-after-dialogue', decode(ARCHIVE / 'part24/audio/dialogue.wav', *window))
    for n, flip in enumerate([False, True]):
        pair = [stem_after, stem_before] if not flip else [stem_before, stem_after]
        trials.append(dict(id=f'F4-{n}', block='follow-up', test="she's A/B open, dialogue only", clips=pair, prompt=open_prompt,
                           schema=open_schema, truth=dict(better='Audio #2' if flip else 'Audio #1')))
    for n, flip in enumerate([False, True]):
        pair = [shes['after'], shes['before']] if not flip else [shes['before'], shes['after']]
        trials.append(dict(id=f'F5-{n}', block='follow-up', test="she's A/B open, high effort", clips=pair, prompt=open_prompt,
                           schema=open_schema, truth=dict(better='Audio #2' if flip else 'Audio #1')))

    (HERE / 'trials.json').write_text(json.dumps(trials, indent=1))
    print(len(trials), 'trials')
    for t in trials:
        if t['block'] == 'speech edits':
            print(t['id'], t['meta'], t['truth'])


if __name__ == '__main__':
    main()
