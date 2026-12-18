"""Compare the next episode with the last delivered benchmark."""

import csv

from .. import ratchet as evidence
from ..contract import Result
from ..errors import RefusedError, UsageError


NAME = 'ratchet'
HELP = 'check the baseline or compare a candidate'
EXAMPLES = [
    ('corner ratchet', 'compare the active cut or show the next step'),
    ('corner ratchet 16', 'compare a checked candidate to Part 15'),
    ('corner ratchet 15 --before chandelier --frame 158', 'replay a lighting fix'),
    ('corner ratchet 16 --record --dry-run', 'preview a new benchmark after delivery'),
]


def add_arguments(parser):
    parser.add_argument('episode', type=int, nargs='?', help='episode to inspect')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--before', metavar='LABEL', help='earlier iteration in this episode')
    modes.add_argument('--record', action='store_true', help='add a new delivered benchmark')
    parser.add_argument('--frame', type=int, help='compare motion at this zero-based frame')
    parser.add_argument('--dry-run', action='store_true', help='preview --record without writing')
    return parser


def _summary(m):
    return [
        f"Part {m['episode']}  {m['sha256']}",
        f"{m['frames']} frames / {m['seconds']:g}s / {m['shots']} shots / {m['lines']} lines",
        f"{m['LUFS']:g} LUFS / {m['dBTP']:g} dBTP / max lag {m['max_lag_samples']} samples "
        f"/ min correlation {m['min_correlation']:.6f}",
        f"{sum(m['flags'].values())} picture flags / {m['zero_motion_noncut_frames']} still non-cut frames "
        f"/ {m['internal_width']} px internal / {m['msaa']}x MSAA / {m['map_taps']} taps / {m['preset']}",
    ]


def _run(args, root, ctx_json):
    if (args.record and args.episode is None) or (args.dry_run and not args.record):
        raise UsageError('use corner ratchet N --record [--dry-run]')
    if args.frame is not None and args.before is None:
        raise UsageError('--frame requires --before LABEL')
    latest = evidence.latest_release(root)
    n = args.episode
    if n is None:
        active = root / f'out/part{latest + 1}/candidate.mp4'
        n = latest + 1 if active.exists() or active.is_symlink() else latest
    if latest < 15 and not args.record:
        raise RefusedError('need a completed Part 15 release or recorded benchmark')
    if not 15 <= n <= latest + 1:
        raise RefusedError(f'next benchmark is Part {latest + 1}')
    pin = root / f'benchmarks/part{n}.json'
    if args.record and (pin.exists() or pin.is_symlink()):
        raise RefusedError(f'preserving the existing Part {n} benchmark')
    directory = root / f'out/part{n}'
    failures, data = [], {}
    delivered = n <= latest and not args.record and (args.episode is None or pin.is_file())
    if delivered:
        current = evidence.baseline(root, n)
        lines = [f'Part {n} delivery verified against candidate and release records']
    else:
        base = evidence.baseline(root, n - 1) if n > 15 else None
        current, failures = evidence.measure(directory, n)
        if n <= latest and not failures and not args.record:
            evidence.released(directory, current)
        lines = [f'Candidate vs Part {n - 1}'] if base else ['First benchmark']
        if base:
            delta = {k: round(current[k] - base[k], 8) for k in (
                'LUFS', 'dBTP', 'max_lag_samples', 'min_correlation',
                'zero_motion_noncut_frames', 'internal_width', 'map_taps')}
            data.update(baseline=base, delta=delta)
            lines.append('Changes to review  ' + (', '.join(
                f'{k} {v:+g}' for k, v in delta.items() if v) or 'none in tracked values'))
    lines.extend(_summary(current))
    data['measurements'] = current
    if args.before is not None:
        pair = evidence.comparison(directory, current, args.before, args.frame)
        data['comparison'] = pair
        lines.append(f"Before {args.before}  {pair['sha256']}")
        lines.append(f"Picture flags {sum(pair['prior_flags'].values())} → {sum(current['flags'].values())}")
        if args.frame is not None:
            lines.append(f"Frame {args.frame} motion {pair['before_motion']:.6f} → {pair['after_motion']:.6f}")
            lines.append('Check that the shot, action and framing match before judging the change.')
    if failures:
        lines.append('Failed  ' + ', '.join(failures))
    elif args.record:
        record = evidence.released(directory, current)
        path = evidence.save(root, n, record, args.dry_run)
        data['record'] = record
        lines.append(('Would create ' if args.dry_run else 'Created ') + path)
    elif delivered and not args.before:
        next_n = latest + 1
        brief = root / f'part{next_n}/PROMPT.md'
        action = 'produce' if brief.is_file() else 'plan'
        hint = f'corner prompt {action} {next_n}'
        data.update(next_step=hint, review_notes=f'out/part{n}/verification/review-notes.txt')
        if args.episode is None and not ctx_json:
            lines = [f'Part {n} verified  ·  {current["seconds"]:g}s  ·  '
                     f'{current["shots"]} shots  ·  {current["LUFS"]:g} LUFS']
        lines.append(f'Next  {hint}')
    if not delivered or args.before:
        lines.append('Evidence only. Review motion and sound. Release requires separate approval.')
    return Result(NAME, n, summary=lines, code=int(bool(failures)), data=data, errors=failures)


def run(args, ctx):
    try:
        return _run(args, ctx.project_root, ctx.json_mode)
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError, OSError, csv.Error) as exc:
        raise RefusedError(f'incomplete or invalid ratchet evidence ({exc})') from exc
