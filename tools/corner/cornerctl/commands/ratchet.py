"""Measure a cut beside a released film. Names the film it used and why."""

from ..config import Layout


from .. import ratchet as evidence, series
from ..contract import Result
from ..errors import RefusedError, UsageError


NAME = 'ratchet'
HELP = 'measure a cut beside a released film'
EXAMPLES = [
    ('corner ratchet 26', 'compare the Part 26 candidate with the nearest released film'),
    ('corner ratchet 26 --against 23', 'choose the released film yourself'),
    ('corner ratchet 16', 'verify a released film, its checks and its benchmark'),
    ('corner ratchet 16 --record --dry-run', 'preview a new benchmark after delivery'),
]


def add_arguments(parser):
    parser.add_argument('episode', type=int, nargs='?', help='episode to inspect')
    parser.add_argument('--against', type=int, metavar='M',
                        help='released film to compare with (default: the nearest one that verifies)')
    parser.add_argument('--record', action='store_true', help='add a new delivered benchmark')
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


def _beside(current, base, facts, data):
    """Lines comparing two sets of measurements, naming the film and the reason."""
    if base is None:
        return [f'Nothing to compare with, {facts["why"]}']
    delta = {k: round(current[k] - base[k], 8) for k in (
        'LUFS', 'dBTP', 'max_lag_samples', 'min_correlation',
        'zero_motion_noncut_frames', 'internal_width', 'map_taps')}
    data.update(baseline=base, delta=delta)
    return [f'Compared with Part {facts["part"]}, {facts["why"]}',
            'Differences to look at  ' + (', '.join(f'{k} {v:+g}' for k, v in delta.items() if v)
                                          or 'none in the tracked values')]


def _run(args, root, ctx_json):
    if (args.record and args.episode is None) or (args.dry_run and not args.record):
        raise UsageError('use corner ratchet N --record [--dry-run]')
    layout = Layout(root)
    n = args.episode
    if n is None:
        from ..contracts import select
        candidates = list((root/'episodes').glob('part*/candidate.mp4'))
        if len(candidates)>1:
            raise RefusedError('several candidates, use corner ratchet N')
        n = int(candidates[0].parent.name[4:]) if candidates else layout.latest()
        select(root,n)
        layout=Layout(root)
    if n < series.FIRST_COMPARABLE:
        raise RefusedError('Parts 1 to 14 have no comparable measurements')
    pin = layout.benchmark(n)
    if args.record and (pin.exists() or pin.is_symlink()):
        raise RefusedError(f'preserving the existing Part {n} benchmark')
    failures, data = [], {}
    delivered = layout.film(n).is_file()
    if delivered:
        current = evidence.baseline(root, n)
        lines = [f'Part {n} verified against release evidence']
    else:
        if args.record:
            raise RefusedError('a benchmark requires a released film')
        from ..production import proof
        proof(root)
        current, failures = evidence.measure(*evidence.candidate_record(layout, n), n)
        lines = [f'Part {n} candidate']
    if not delivered or args.against is not None:
        base, facts = series.comparison(root, n, args.against)
        data['comparison'] = facts
        lines += _beside(current, base, facts, data)
        lines += [f'Passed over Part {row["part"]}, {row["why"]}'[:200] for row in facts['passed_over']]
    lines.extend(_summary(current))
    data['measurements'] = current
    if failures:
        lines.append('Failed  ' + ', '.join(failures))
    elif args.record:
        record = current
        path = evidence.save(root, n, record, args.dry_run)
        data['record'] = record
        lines.append(('Would create ' if args.dry_run else 'Created ') + path)
    elif delivered and args.episode is None and not ctx_json:
        lines = [f'Part {n} verified  ·  {current["seconds"]:g}s  ·  '
                 f'{current["shots"]} shots  ·  {current["LUFS"]:g} LUFS']
    if not delivered:
        lines.append('Evidence only. Review motion and sound. Release requires separate approval.')
    return Result(NAME, n, summary=lines, code=int(bool(failures)), data=data, errors=failures)


def run(args, ctx):
    try:
        return _run(args, ctx.project_root, ctx.json_mode)
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError, OSError) as exc:
        raise RefusedError(f'incomplete or invalid ratchet evidence ({exc})') from exc
