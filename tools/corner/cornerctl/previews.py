"""Pictures of the live scene: the sheet beside a preview, and rehearsals of chosen frames without a mix or a movie."""
import argparse
from functools import partial
import hashlib
import json
import sys

from . import looks, movie, motion
from .errors import CornerError, UsageError
from .util import sha256_file


def sidecars(path, first, end, shots):
    """Produce adjacent files in the staged movie's directory, labelled in edit frames."""
    frames = sorted({first + round((end-first-1)*i/11) for i in range(12)})
    shape = movie.dimensions(path)
    sheet, _ = looks.sheet(partial(movie.pictures, path, offset=first), frames, map(str, frames), shape)
    rows = motion.scan(path, shots, first, end)
    report = dict(sha256=sha256_file(path), first=first, end=end, selected=frames, motion=rows)
    return sheet, json.dumps(report, indent=2).encode() + b'\n'


def scene():
    """(player, subtitles, whether the saved compile is current) for the film as its files stand now.

    What changed since the last compile is worked out in memory, so an edit can be looked at before it is prepared.
    """
    import directed
    import play
    import subtitles

    try:
        play.data()
        return play, subtitles.load(directed.HERE), True
    except ValueError as exc:
        if 'run corner build N prep' not in str(exc):
            raise
    bundle, _, beats = directed.compile_scene()
    parts = {name.removesuffix('.json'): json.loads(raw) for name, raw in bundle.items() if name.endswith('.json')}
    # In this preview process only, both playback and the paint cache must see
    # the in-memory edit. The saved receipt may be absent or name an older cast.
    import castmaps
    castmaps.build = partial(castmaps.build, inputs=parts['direction']['inputs'])
    directed.load = lambda: dict(parts, beats=beats)
    play.data()
    return play, subtitles.Track(subtitles.read(bundle['candidate.srt'].decode()), play.shots), False


def names(play):
    """The shots and actions of a film by ID, as frame ranges."""
    shots = {s['id']: (s['start'], s['end']) for s in play.shots}
    return shots | {k: (b['start'], b['end']) for k, b in play.beats.items() if k not in shots}


def answer(work):
    """Print what work() found as one line of JSON, or say in one line why it could not."""
    try:
        print(json.dumps(work()))
    except CornerError as exc:
        print(exc, file=sys.stderr)
        sys.exit(exc.code)
    except (ValueError, KeyError, OSError, ImportError, AssertionError) as exc:
        import directed
        print(directed.explain(exc), file=sys.stderr)
        sys.exit(1)


def caption_frames(play, track, spec):
    """Every caption over the named shots, including continuations and both sides of each cut."""
    shots = {s['id']: s for s in play.shots}
    frames = set()
    for key in spec.split(','):
        if key not in shots:
            raise UsageError(f'{key}: --captions needs shot IDs')
        start, end = shots[key]['start'], shots[key]['end']
        frames.update((max(0, start-1), start, end-1, min(play.N-1, end)))
        for cue in track.cues:
            a, b = max(cue['start'], start), min(cue['end'], end)
            if a < b:
                frames.update((a, (a+b)//2, b-1))
    return sorted(frames)


def variant(source, setting):
    """Patch one existing cue or prop without modifying the source or the other alternatives."""
    from directions import action_rows, index
    key, _, value = setting.partition('=')
    try:
        changes = json.loads(value)
    except ValueError:
        raise UsageError('use --try ID= followed by a JSON object of settings') from None
    if not isinstance(changes, dict) or not changes or 'id' in changes:
        raise UsageError('try settings as a nonempty object without changing the ID')
    if key.startswith('props.'):
        props, name = source.get('props', {}), key[6:]
        if name not in props:
            raise UsageError(f'{key}: choose a prop from cues.json')
        original = {'at': 'python'} if props[name] == 'python' else props[name]
        return dict(source, props={**props, name: original | changes})
    cues = index(action_rows(source.get('actions', [])), 'cue')
    if key not in cues:
        raise UsageError(f'{key}: choose a cue ID or props.NAME')
    cues[key] = cues[key] | changes
    return dict(source, actions=list(cues.values()))


def audition():
    """Use the takes --timing clock, retaining measured words and marking every assumed pick."""
    import directed
    import voicebank
    if not voicebank.OPTIONS.is_file() and voicebank.script_lines():
        raise UsageError('finish the audition first with corner build N voices')
    bank = voicebank.read(voicebank.OPTIONS) if voicebank.OPTIONS.is_file() else {}
    events, assumed = [], []
    for key, _, event, guessed in voicebank.projected(bank, draft=True):
        if directed.sound.digest(directed.local(event['path'])) != event['sha256']:
            raise ValueError(f'{key}: recording changed since the audition')
        events.append(event)
        if guessed:
            assumed.append(key)
    return events, assumed


def perform(source, events):
    """Use the real player on a temporary edit. Never issue a receipt or write a take lock."""
    import directed
    import directions
    import play
    import subtitles
    parts, text = directed.performance(source, events, directions.resolve_scene)
    # Same process-local binding as scene(). Each alternative replaces the board
    # so timing and grip caches attached to the previous edit cannot be reused.
    directed.load = lambda: parts
    play.data()
    return play, subtitles.Track(subtitles.read(text), play.shots)


def contacts(play, f):
    """Raw mesh overlaps in mm, including steady holds. A clear pair might still be too far apart."""
    import business
    import craft
    import mesh_checks
    people = {k: play.person(k, f) for k in play.cut[f]['visible']}
    pairs = []
    if business.used(play):
        pairs.extend(business.crossings(f, people, raw=True))
    if hasattr(craft, 'crossings'):
        pairs.extend(craft.crossings(f, people))
    rows = []
    for a, left, b, right, *allow in pairs:
        hit = mesh_checks.penetration(left, right)
        rows.append(dict(pair=f'{a} / {b}', mm=round(1000 * hit['depth'], 2) if hit else 0,
                         at=hit['at'] if hit else None, give=round(1000 * allow[0], 2) if allow else 0))
    return rows


def motion_frames(images, track, cuts):
    """Adjacent live pictures, excluding cuts and text in either frame. Report the later frame."""
    import stillness
    previous = None
    for f, image in images:
        y = stillness.luma(image)
        hidden = track.hidden(f, *y.shape)
        delta = None
        if previous == f - 1 and f not in cuts:
            delta = float(stillness.motion(last, y, hidden | covered))
        yield f, image, delta
        previous, last, covered = f, y, hidden


def motion_sample(play, track, spec):
    """Scan adjacent pictures in one shot. Keep only a strip and the pair with greatest change."""
    import stillness
    shots = {s['id']: (s['start'], s['end']) for s in play.shots}
    if spec in shots:
        start, end = shots[spec]
    elif spec.count(':') == 1 and all(p.isdigit() for p in spec.split(':')):
        start, end = map(int, spec.split(':'))
    else:
        raise UsageError('--motion takes one shot ID or START:END')
    if not (0 <= start < end <= play.N and 2 <= end-start <= 240 and play.cut[start] == play.cut[end-1]):
        raise UsageError('choose 2 to 240 consecutive pictures within one shot')
    keep = {start + round((end-start-1)*i/5) for i in range(6)}
    play.stage(360, 0)
    selected, pair, peak = {}, {}, -1.
    images = ((f, play.render(f)) for f in range(start, end))
    for f, image, delta in motion_frames(images, track, ()):
        if delta is not None and delta > peak:
            peak, pair = delta, {f-1: previous, f: image}
        if f in keep:
            selected[f] = image
        previous = image
    return selected | pair, dict(first=start, end=end, pair=list(pair), change=peak,
                                 limit=stillness.JUMP, inspect=peak > stillness.JUMP)


def rehearse(spec, crop=None, wide=False, lenses=(), captions=False, tries=(), draft=False, contact=False, motion=False):
    """Draw the current scene and independent alternatives on one bounded sheet."""
    import directed
    import numpy as np

    if motion and (crop or lenses or captions or tries or contact):
        raise UsageError('--motion works alone or with --draft and --wide')
    extra = {}
    if draft or tries:
        source = directed.read(directed.HERE/'cues.json')
        alternatives = [variant(source, setting) for setting in tries]
    if draft:
        events, extra['assumed'] = audition()
        play, track = perform(source, events)
        current = False
    else:
        play, track, current = scene()
        events = play.events
    if motion:
        play.make_cast(reuse_maps=not draft)
        strip, extra['motion'] = motion_sample(play, track, spec)
        frames = sorted(strip)
    else:
        frames = caption_frames(play, track, spec) if captions else looks.choose(spec, play.N, names(play))
    count = len(frames) * max(1, len(lenses)) * (1 + len(tries))
    if count > looks.MOST:
        raise UsageError(f'that is {count} pictures, choose at most {looks.MOST}')
    shape = 720, 1280
    region = looks.region(crop, *shape) if crop else None
    versions = range(1 + len(tries))
    cells = [(v, f, lens) for lens in lenses or [None] for f in frames for v in versions]
    group = len(versions) if len(versions) <= 4 else 1
    shape = region[2:] if region else shape
    size = looks.layout(count, *shape, wide, group=group)[1]
    if not motion:
        full = region or size[0] > 360
        play.make_cast(reuse_maps=not draft)
        play.stage(720 if full else 360, 4 if full else 0)
    if tries:
        extra['alternatives'] = tries
    if contact:
        import business
        extra['contacts'] = []
        extra['unchecked'] = business.unchecked(play)
    shots = list(dict.fromkeys(play.cut[f]['id'] for f in frames))

    def pictures(cells, size):
        active, captions = 0, track
        for v, f, lens in cells:
            if active != v:
                _, captions = perform(alternatives[v-1], events)
                active = v
                if frames[-1] >= play.N:
                    raise UsageError(f'try {v} ends before the last chosen picture')
            if lens:
                x, y, z, a, b, c, fov = map(float, lens.split(','))
                play.lenses[f] = np.array([x, y, z]), np.array([a, b, c]), fov
            if contact and (not lenses or lens == lenses[0]):
                extra['contacts'].append(dict(frame=f, version=v, pairs=contacts(play, f)))
            image = captions.burn(strip[f] if motion else play.render(f), f)
            if region:
                x, y, w, h = region
                image = image.crop((x, y, x + w, y + h))
            yield image if image.size == size else image.resize(size, 1)

    def draw(cells, size):
        if not tries:
            yield from pictures(cells, size)
            return
        # Play each version once, then interleave its thumbnails with the others at each frame.
        order = sorted(cells, key=lambda cell: cell[0])
        tiles = dict(zip(order, pictures(order, size), strict=True))
        yield from (tiles[cell] for cell in cells)

    labels = [(f'v{v} ' if tries else '') + str(f) + ('' if tries else f" {play.cut[f]['id']}")
              + (f' lens {lenses.index(lens) + 1}' if lens else '') for v, f, lens in cells]
    sheet, measures = looks.sheet(draw, cells, labels, shape, wide, group=group)
    folder = directed.local(directed.HERE/'work/detail')
    folder.mkdir(parents=True, exist_ok=True)
    name = f'rehearse-{hashlib.sha256(sheet).hexdigest()[:12]}.png'
    known = (folder/name).is_file()
    directed.publish(folder, {name: sheet})
    return dict(sheet=str(folder/name), size=measures, frames=frames, current=current, known=known, shots=shots, **extra)


def eyes(spec):
    """Recheck selected shots with the current blocking, camera and subtitles, without a build."""
    import craft
    import screening

    play, track, current = scene()
    shots = {s['id']: s for s in play.shots}
    owner = {}
    for key in dict.fromkeys(spec.split(',')):
        if key not in shots or key in getattr(craft, 'HIDDEN', {}):
            raise UsageError(f'{key}: choose a visible shot ID')
        who, frames = screening.opened(play, craft, shots[key])
        if not who:
            raise UsageError(f'{key}: name the principal actor in craft.PRINCIPAL')
        owner.update({f: (key, who) for f in frames})

    def draw(frames):
        with screening.films.studio(play, frames, 720, 4) as (scope, images, _):
            yield from images
            if scope.ctx.error != 'GL_NO_ERROR':
                raise ValueError('graphics error while drawing the sample')

    return dict(current=current, rows=screening.eye_samples(play, craft, track, owner, draw))


def main(argv=None):
    parser = argparse.ArgumentParser(prog='previews')
    parser.add_argument('spec')
    parser.add_argument('--eyes', action='store_true')
    parser.add_argument('--captions', action='store_true')
    parser.add_argument('--crop')
    parser.add_argument('--wide', action='store_true')
    parser.add_argument('--lens', action='append', default=[])
    parser.add_argument('--try', dest='tries', action='append', default=[])
    for flag in ('draft', 'contacts', 'motion'):
        parser.add_argument('--' + flag, action='store_true')
    args = parser.parse_args(argv)
    answer(partial(eyes, args.spec) if args.eyes else
           partial(rehearse, args.spec, args.crop, args.wide, args.lens, args.captions,
                   args.tries, args.draft, args.contacts, args.motion))


if __name__ == '__main__':
    main()
