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


def rehearse(spec, crop=None, wide=False, lenses=(), captions=False):
    """Draw chosen frames with the compiled player and stage. A lens replaces the camera, one sheet cell for each."""
    import directed
    import numpy as np

    play, track, current = scene()
    frames = caption_frames(play, track, spec) if captions else looks.choose(spec, play.N, names(play))
    if len(frames) * max(1, len(lenses)) > looks.MOST:
        raise UsageError(f'that is {len(frames) * max(1, len(lenses))} pictures, choose at most {looks.MOST}')
    shape = 720, 1280
    region = looks.region(crop, *shape) if crop else None
    cells = [(f, lens) for lens in lenses or [None] for f in frames]
    size = looks.layout(len(cells), *(region[2:] if region else shape), wide)[1]
    full = region or size[0] > 360
    play.make_cast(reuse_maps=True)
    play.stage(720 if full else 360, 4 if full else 0)

    def draw(cells, size):
        for f, lens in cells:
            if lens:
                x, y, z, a, b, c, fov = map(float, lens.split(','))
                play.lenses[f] = np.array([x, y, z]), np.array([a, b, c]), fov
            image = track.burn(play.render(f), f)
            if region:
                x, y, w, h = region
                image = image.crop((x, y, x + w, y + h))
            yield image if image.size == size else image.resize(size, 1)

    labels = [f"{f} {play.cut[f]['id']}" + (f' lens {lenses.index(lens) + 1}' if lens else '') for f, lens in cells]
    sheet, measures = looks.sheet(draw, cells, labels, region[2:] if region else shape, wide)
    folder = directed.local(directed.HERE/'work/detail')
    folder.mkdir(parents=True, exist_ok=True)
    name = f'rehearse-{hashlib.sha256(sheet).hexdigest()[:12]}.png'
    known = (folder/name).is_file()
    directed.publish(folder, {name: sheet})
    return dict(sheet=str(folder/name), size=measures, frames=frames, current=current, known=known,
                shots=list(dict.fromkeys(play.cut[f]['id'] for f in frames)))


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
    args = parser.parse_args(argv)
    answer(partial(eyes, args.spec) if args.eyes else
           partial(rehearse, args.spec, args.crop, args.wide, args.lens, args.captions))


if __name__ == '__main__':
    main()
