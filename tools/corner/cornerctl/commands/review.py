"""Index existing review pages and optionally extract a small numbered frame sheet."""

import hashlib
import json
import subprocess

from .. import movie, packet
from ..contract import Result
from ..errors import RefusedError, UsageError

NAME = 'review'
HELP = 'shot sheets, motion, changed frames and crops'
EXAMPLES = [
    ('corner review 18 --overview', 'shot samples and existing pages'),
    ('corner review 18 --changes --compare previous', 'changed ranges and shots against an archive'),
    ('corner review 18 --shot table --sheet', 'start, middle and last frame'),
    ('corner review 18 --frames 2,10,20 --crop 60,120,240,240', 'numbered crop sheet'),
    ('corner review 18 --frame 42', 'one native-size PNG, no overlay'),
    ('corner review 18 --frames 30:55:2 --sheet', 'every other frame, exclusive end'),
    ('corner review 18 --jitter --sheet', 'inspect rapid reversals across the edit'),
    ('corner review 18 --motion --sheet', 'motion extrema with adjacent frames'),
    ('corner review 18 --speech --listen', 'flags and long pauses as WAV clips, with advice on each'),
    ('corner review 18 --line hook,song --ask "Which word is unclear?"', 'any lines, flagged or not'),
    ('corner review 18 --contacts --events episodes/part18/contacts.json', 'episode-defined events'),
    ('corner review 18 --movie episodes/part18/work/early/night/workprint.mp4 --page 2', 'next 12 samples'),
]


def add_arguments(parser):
    movie.arguments(parser)
    modes = parser.add_mutually_exclusive_group()
    for flag in ('overview', 'motion', 'changes', 'contacts'):
        modes.add_argument('--' + flag, action='store_true')
    modes.add_argument('--shot', metavar='ID')
    modes.add_argument('--frames', metavar='F,...', help='frame numbers or START:END[:STEP]')
    modes.add_argument('--frame', type=int, help='one native-size PNG')
    modes.add_argument('--jitter', action='store_true', help='advisory screen motion by shot')
    modes.add_argument('--speech', action='store_true', help='extract flagged dialogue and long pauses')
    modes.add_argument('--line', metavar='ID,...', help='extract the lines you name, even unflagged ones')
    parser.add_argument('--listen', action='store_true', help='send the speech clips to corner listen for advice')
    parser.add_argument('--ask', metavar='QUESTION', help='with --line, ask this about each line instead')
    parser.add_argument('--events', help='contact/event JSON with frame numbers')
    parser.add_argument('--sheet', action='store_true', help='write numbered PNG under comparisons/')
    parser.add_argument('--crop', metavar='X,Y,W,H', help='pixel region, implies --sheet')
    parser.add_argument('--page', type=int, default=1)
    return parser


def _numbers(value):
    try:
        return [int(s) for s in value.split(',')]
    except ValueError:
        raise UsageError('expected comma-separated integers') from None


def _samples(args, clip):
    if args.events and not args.contacts:
        raise UsageError('--events requires --contacts')
    if args.frame is not None:
        return [args.frame]
    if args.frames is not None:
        if ':' not in args.frames:
            return _numbers(args.frames)
        parts = _numbers(args.frames.replace(':', ','))
        if (len(parts) not in (2, 3) or not 0 <= parts[0] < parts[1] <= clip.count
                or (len(parts) == 3 and parts[2] <= 0)):
            raise UsageError('expected START:END[:STEP] within the movie, positive step')
        return list(range(*parts))
    if args.jitter:
        if args.dry_run:
            clip.lines.append('Planned motion scan • samples require a decode')
            return []
        from .. import motion
        rows = motion.scan(clip.path, clip.shots.values(), 0, clip.count, clip.fps)
        clip.unchanged()
        clip.data['jitter'] = rows
        ranked = sorted(rows, key=lambda row: -row['peak_reversals'])
        clip.lines.append('Screen motion at 720 px width • rapid reversals may be intentional')
        clip.lines.extend(motion.describe(r) for r in ranked[:5])
        return [i for r in ranked if r['inspect']
                for i in range(max(r['start'], r['peak_frame']-5), min(r['end'], r['peak_frame']+2))]
    if args.shot is not None:
        shot = clip.shots.get(args.shot)
        if not shot:
            raise UsageError('unknown shot, choose from ' + ', '.join(clip.shots)[:160])
        a, b = shot['start'], shot['end']
        return [a, (a + b) // 2, b - 1]
    if args.motion:
        extrema = clip.metrics.get('noncut_extrema_frame_value', {}).get('motion')
        if not extrema:
            raise RefusedError('need recorded motion extrema for this movie')
        clip.data['motion'] = extrema
        clip.lines.append(f'Motion min/max (frame, value) {extrema}')
        return [i for frame, _ in extrema for i in range(max(0, frame - 1), min(clip.count, frame + 2))]
    if args.contacts:
        path = clip.root / args.events if args.events else clip.part / 'contacts.json'
        events = movie.read(movie.inside(clip.root, path))
        if isinstance(events, dict):
            events = events.get('events')
        if not isinstance(events, list) or not events or not all(isinstance(e, dict) for e in events):
            raise UsageError('expected an array of events with integer frame fields')
        clip.files['events'] = clip.rel(path)
        return [e.get('frame') for e in events]
    if args.changes:
        ranges = clip.data.get('comparison', {}).get('ranges', [])
        return [i for shot in clip.shots.values() for start, end in ranges
                for a, b in [(max(start, shot['start']), min(end, shot['end']))]
                if a < b for i in (a, (a + b) // 2, b - 1)]
    return [(s['start'] + s['end']) // 2 for s in clip.shots.values()]


def _pages(clip, frames):
    if clip.checks is None:
        return
    index = clip.checks.parent / 'pages.json'
    if not index.is_file():
        return
    pages = movie.read(movie.inside(clip.out, index))
    if not isinstance(pages, dict):
        return
    found = {}
    for name, numbers in pages.items():
        path = index.parent / name
        if (path.parent == index.parent and path.is_file() and not path.is_symlink()
                and isinstance(numbers, list) and any(f in numbers for f in frames)):
            found[name] = [f for f in frames if f in numbers]
    if found:
        clip.files['index'] = clip.rel(index)
        clip.data['pages_for_frames'] = found
        clip.lines.append('Pages beside checks • ' + ', '.join(list(found)[:6])[:180])


def _sheet(clip, frames, region, dry_run, full=False):
    if not frames:
        clip.lines.append('No selected frames to extract')
        return
    crop = None
    if region is not None:
        crop = _numbers(region)
        if len(crop) != 4 or min(crop) < 0 or min(crop[2:]) < 1:
            raise UsageError('expected a positive crop within the video, X,Y,W,H')
        x, y, w, h = crop
        if not dry_run:
            probe = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                                             '-show_entries', 'stream=width,height', '-of', 'json',
                                             str(clip.path)], timeout=15)
            size = json.loads(probe)['streams'][0]
            if x + w > size['width'] or y + h > size['height']:
                raise UsageError('crop falls outside the video')
        clip.data['crop'] = crop
    vf = movie.sheet_filter(frames, crop=crop, full=full)
    key = hashlib.sha256(vf.encode()).hexdigest()[:12]
    dest = clip.destination('work/comparisons', f'review-{clip.sha[:12]}-{key}.png')
    clip.files['frame' if full else 'sheet'] = clip.rel(dest)
    clip.lines.append(('Planned ' if dry_run else '') + ('Frame ' if full else 'Sheet ') + clip.rel(dest))
    if dry_run:
        return
    png = movie.extract_png(clip.path, vf)
    clip.unchanged()
    movie.save_review(dest, png)


def run(args, ctx):
    if args.changes and not args.compare:
        args.compare = 'previous'
    clip = movie.Movie(args, ctx)
    if args.speech or args.line is not None:
        if args.sheet or args.crop is not None or args.page != 1:
            raise UsageError('speech clips do not use --sheet, --crop or --page')
        from ..dialogue import inspect
        from ..listening import Listener
        keys = [name.strip() for name in args.line.split(',') if name.strip()] if args.line is not None else None
        if keys == [] or args.ask is not None and not (keys and args.ask.strip()):
            raise UsageError('--ask needs a question and --line with the IDs of the lines it is about')
        ears = Listener(ctx.cfg) if (args.listen or args.ask) and not args.dry_run else None
        inspect(clip, keys, args.dry_run, ears, args.ask)
        if ears:
            packet.refresh(clip.layout)
        return Result(NAME, args.episode, summary=clip.lines, data=clip.data, artifacts=clip.files,
                      extra_fields=ears.fields() if ears else [])
    if args.listen or args.ask is not None:
        raise UsageError('--listen goes with --speech or --line ID, and --ask with --line ID')
    selected = _samples(args, clip)
    if any(type(f) is not int or not 0 <= f < clip.count for f in selected):
        raise UsageError(f'frame outside 0..{clip.count - 1}')
    selected = sorted(set(selected))
    pages = max(1, (len(selected) + 11) // 12)
    if not 1 <= args.page <= pages:
        raise UsageError(f'expected --page 1..{pages}')
    frames = selected[(args.page - 1) * 12:args.page * 12]
    ids = {f: name for name, s in clip.shots.items() for f in frames if s['start'] <= f < s['end']}
    clip.data.update(selected=frames, shot_ids=ids, page=args.page, pages=pages)
    if frames:
        clip.lines.append(f'Samples {args.page}/{pages} • ' + ', '.join(f'{f} {ids[f]}' for f in frames)[:240])
        _pages(clip, frames)
    if args.sheet or args.crop is not None or args.frame is not None:
        _sheet(clip, frames, args.crop, args.dry_run, full=args.frame is not None)
    return Result(NAME, args.episode, summary=clip.lines, data=clip.data, artifacts=clip.files)
