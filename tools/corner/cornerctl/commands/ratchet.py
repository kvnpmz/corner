"""Compare the next episode with the last delivered benchmark."""

from ..config import Layout


from .. import ratchet as evidence
from ..contract import Result
from ..errors import RefusedError, UsageError


NAME = 'ratchet'
HELP = 'check the baseline or compare a candidate'
EXAMPLES = [
    ('corner ratchet', 'compare the active cut or show the next step'),
    ('corner ratchet 16', 'verify the Part 16 film, checks and benchmark'),
    ('corner ratchet 16 --record --dry-run', 'preview a new benchmark after delivery'),
]


def add_arguments(parser):
    parser.add_argument('episode', type=int, nargs='?', help='episode to inspect')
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


def _run(args, root, ctx_json):
    if (args.record and args.episode is None) or (args.dry_run and not args.record):
        raise UsageError('use corner ratchet N --record [--dry-run]')
    layout = Layout(root)
    latest = layout.latest()
    n = args.episode
    if n is None:
        from ..contracts import select
        candidates = list((root/'episodes').glob('part*/candidate.mp4'))
        if len(candidates)>1:
            raise RefusedError('several candidates, use corner ratchet N')
        n = int(candidates[0].parent.name[4:]) if candidates else latest
        select(root,n)
        layout=Layout(root)
    if n < 15:
        raise RefusedError('comparable baseline unavailable for Parts 1–14')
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
        base = evidence.baseline(root, n - 1) if n > 15 else None
        from ..production import proof
        proof(root)
        current, failures = evidence.measure(*evidence.candidate_record(layout, n), n)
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
    if failures:
        lines.append('Failed  ' + ', '.join(failures))
    elif args.record:
        record = current
        path = evidence.save(root, n, record, args.dry_run)
        data['record'] = record
        lines.append(('Would create ' if args.dry_run else 'Created ') + path)
    elif delivered:
        next_n = latest + 1
        brief = root / f'episodes/part{next_n}/PROMPT.md'
        action = 'produce' if brief.is_file() else 'plan'
        hint = f'corner prompt {action} {next_n}'
        data.update(next_step=hint, review_notes=f'episodes/part{next_n}/checks/review-notes.txt')
        if args.episode is None and not ctx_json:
            lines = [f'Part {n} verified  ·  {current["seconds"]:g}s  ·  '
                     f'{current["shots"]} shots  ·  {current["LUFS"]:g} LUFS']
        lines.append(f'Next  {hint}')
    if not delivered:
        lines.append('Evidence only. Review motion and sound. Release requires separate approval.')
    return Result(NAME, n, summary=lines, code=int(bool(failures)), data=data, errors=failures)


def run(args, ctx):
    try:
        return _run(args, ctx.project_root, ctx.json_mode)
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError, OSError) as exc:
        raise RefusedError(f'incomplete or invalid ratchet evidence ({exc})') from exc
