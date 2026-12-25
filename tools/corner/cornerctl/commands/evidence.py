"""Report hash-matched measurements and preserve review inputs without changing a candidate."""

from ..config import Layout

import json
import math
import os
import re
import shutil
import tempfile
from pathlib import Path

from .. import attempts, movie, packet
from ..contract import Result
from ..dialogue import because, flagged
from ..errors import FailError, RefusedError, UsageError
from ..production import next_step, proof
from ..util import SHA_RE, records, sha256_file

NAME = 'evidence'
HELP = 'movie evidence, shot comparisons and snapshots'
EXAMPLES = [
    ('corner evidence 18 --report', 'compact report from the current engine checks'),
    ('corner evidence 18 --packet', 'write the review packet for the current candidate'),
    ('corner evidence 18 --history', 'what each round of checks found, newest last'),
    ('corner evidence 18 --check-audio', 'evaluate recorded loudness, peak and sync'),
    ('corner evidence 18 --snapshot first', 'save report, checks and board once'),
    ('corner evidence 18 --archive-iteration cut1', 'also keep candidate bytes for comparison'),
    ('corner evidence 18 --compare previous', 'compare to latest distinct archived candidate'),
    ('corner evidence 17 --check-delivery', 'verify the approved master against its release record'),
    ('corner evidence 18 --movie episodes/part18/work/early/night/workprint.mp4 '
     '--checks episodes/part18/work/early/night/checks/checks.json', 'report on the workprint'),
]


def add_arguments(parser):
    movie.arguments(parser)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--report', action='store_true', help='print a report (default)')
    modes.add_argument('--packet', action='store_true', help='write checks/review-packet.md and .json')
    modes.add_argument('--history', action='store_true', help='what each round of checks found')
    modes.add_argument('--snapshot', metavar='LABEL')
    modes.add_argument('--archive-iteration', metavar='LABEL')
    parser.add_argument('--check-audio', action='store_true')
    parser.add_argument('--check-archive',action='store_true')
    parser.add_argument('--check-delivery', action='store_true')
    return parser


def _audio(clip, required):
    item = clip.metrics
    windows = item.get('sync_windows')
    lufs, peak = item.get('integrated_LUFS'), item.get('true_peak_dBTP')

    def number(x):
        return type(x) in (float, int) and math.isfinite(x)

    if not (number(lufs) and number(peak) and isinstance(windows, list) and len(windows) == 3
            and all(isinstance(w, dict) and type(w.get('delay_samples')) is int
                    and number(w.get('correlation')) for w in windows)):
        if required:
            raise FailError('missing or invalid engine audio measurements')
        clip.lines.append('Audio measurements incomplete')
        return
    delays = [w['delay_samples'] for w in windows]
    minimum = min(w['correlation'] for w in windows)
    passed = (-16.5 <= lufs <= -13.8 and peak <= -1 and max(map(abs, delays)) <= 1
              and minimum >= .90)
    clip.data['audio'] = dict(integrated_LUFS=lufs, true_peak_dBTP=peak, sync_windows=windows,
                              within_limits=passed)
    line = f'{lufs:g} LUFS  {peak:g} dBTP  lag {delays} samples  min correlation {minimum:.5f}'
    if required and not passed:
        raise FailError('recorded audio outside limits • ' + line)
    clip.lines.append(('Recorded audio • ' if passed else 'Outside audio limits • ') + line)


def _delivery(layout, n):
    from ..ratchet import baseline

    record = baseline(layout.root, n)
    return Result(NAME, n, summary=[f"Part {n} verified {record['sha256']}"],
                  data=record, artifacts={'movie': str(layout.film(n))})


def _save(clip, args):
    archive = args.archive_iteration is not None
    label = args.archive_iteration if archive else args.snapshot
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,62}', label):
        raise UsageError('expected a short filename label')
    if archive and clip.path != clip.candidate:
        raise UsageError('archive the candidate, use --snapshot for another edit')
    dest = (clip.destination('versions', label + '.mp4') if archive else
            clip.destination('checks/evidence', label))
    if dest.exists():
        raise RefusedError('preserving existing iteration, use a new label')
    clip.files['archive' if archive else 'snapshot'] = clip.rel(dest)
    if args.dry_run:
        clip.lines.append('Planned output ' + clip.rel(dest))
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp)
        inputs = [(clip.board, 'shots.json', clip.data['board_sha256']),
                  (clip.checks, 'checks.json', clip.data['checks_sha256'])]
        if archive:
            version = stage / dest.name
            shutil.copyfile(clip.path, version)
            clip.unchanged()
            if sha256_file(version) != clip.sha:
                raise FailError('version differs from candidate')
            try:
                os.link(version, dest)
            except FileExistsError as exc:
                raise RefusedError('version already exists') from exc
            clip.lines.append('Saved ' + clip.rel(dest))
            return
        for src, name, sha in inputs:
            shutil.copyfile(src, stage / name)
            if sha256_file(stage / name) != sha:
                raise FailError('input changed while preserving ' + name)
        clip.unchanged()
        report = dict(episode=clip.n, artifacts=clip.files, **clip.data)
        (stage / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
        (stage / 'report.txt').write_text('\n'.join(clip.lines) + '\n')
        stage.rename(dest)
    clip.lines.append('Saved ' + clip.rel(dest))


def _packet(args, ctx):
    """Generate the packet again, for example after a listening pass. It changes no evidence."""
    root, n = ctx.project_root, args.episode
    layout = Layout(root)
    if (layout.release/'state.json').exists():
        raise RefusedError('the release has started, the packet stays as it was approved',
                           next_hint=f'corner release {n} --status')
    if args.dry_run or args.movie or args.checks or args.board or args.compare or args.check_audio:
        raise UsageError('--packet describes the current candidate and takes no other option')
    index = proof(root)
    data = packet.write(root, n, ctx.cfg, index)
    hint = next_step(root, n)
    return Result(NAME, n, summary=[*packet.brief(layout, data), 'NEXT ' + hint], next=[hint], data=dict(packet=data),
                  artifacts=dict(packet=str(layout.checks/packet.PAGE), notes=str(layout.checks/packet.NOTES)))


def _history(args, ctx):
    """The rounds on record, for a slot in production and for a released film alike."""
    n, layout = args.episode, Layout(ctx.project_root)
    folder = layout.checks if layout.next.is_dir() else layout.archived(n)/'checks'
    path = folder/attempts.NAME
    rows = records(path)
    if not rows:
        raise RefusedError(f'no rounds of checks are on record for Part {n}', next_hint=f'corner status {n}')
    room = ctx.cfg['limits']['output_lines'] - 4
    lines = [f'Part {n} • {attempts.count(len(rows))}']
    if len(rows) > room:
        lines.append(f'The first {len(rows) - room} are in the file')
    return Result(NAME, n, summary=lines + [attempts.describe(row)[:200] for row in rows[-room:]],
                  data=dict(rounds=rows), artifacts=dict(history=str(path)))


def run(args, ctx):
    if args.packet:
        return _packet(args, ctx)
    if args.history:
        return _history(args, ctx)
    if args.check_archive:
        from ..durable import verify
        from ..ratchet import read
        layout=Layout(ctx.project_root)
        result=_delivery(layout,args.episode)
        archive=verify(layout,args.episode,read(layout.record(args.episode)))
        result.summary.append(f"Local archive verified, {len(archive['files'])} durable entries, sources at commit {archive['source'][:12]}")
        result.data.update(archive_verified=True,source=archive['source'])
        return result
    if args.check_delivery:
        return _delivery(Layout(ctx.project_root), args.episode)
    clip = movie.Movie(args, ctx)
    clip.lines.append('SHA-256 ' + clip.sha)
    _audio(clip, args.check_audio)
    if clip.path == clip.candidate and args.archive_iteration is None:
        index = proof(ctx.project_root)
        folder = clip.layout.checks
        audio = movie.read(folder/'audio-review.json')
        shots = movie.read(folder/'matched.json')
        poses = movie.read(folder/'poses/validation.json')
        rows = flagged(audio, clip.count)
        clip.files['index'] = clip.layout.relative+'/checks/evidence-index.json'
        clip.data['production'] = dict(passed=index['passed'], inspect=[row['id'] for row in rows],
                                       poses=poses['poses'], matched=len(shots['frames']))
        clip.lines.extend([f"{len(index['passed'])} checks, {poses['poses']} posed imports, "
                           f"{len(shots['frames'])} matched frames • {clip.files['index']}",
                           'Lines to hear • ' + (', '.join(map(because, rows))[:170] or 'none flagged'),
                           f'corner review {args.episode} --speech --listen for clips, transcripts and advice'])
    clip.lines.append('Review evidence only • still inspect motion and listen to the encode')
    if args.snapshot is not None or args.archive_iteration is not None:
        _save(clip, args)
    return Result(NAME, args.episode, summary=clip.lines, data=clip.data, artifacts=clip.files)
