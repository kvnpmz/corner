"""Report hash-matched measurements and preserve review inputs without changing a candidate."""

import json
import math
import re
import shutil
import tempfile
from pathlib import Path

from .. import movie
from ..contract import Result
from ..errors import FailError, RefusedError, UsageError
from ..util import SHA_RE, sha256_file

NAME = 'evidence'
HELP = 'movie evidence, shot comparisons and snapshots'
EXAMPLES = [
    ('corner evidence 15 --report', 'compact report from the current engine checks'),
    ('corner evidence 15 --check-audio', 'evaluate recorded loudness, peak and sync'),
    ('corner evidence 15 --snapshot first', 'save report, checks and board once'),
    ('corner evidence 15 --archive-iteration cut1', 'also keep candidate bytes for comparison'),
    ('corner evidence 15 --compare previous', 'compare to latest distinct archived candidate'),
    ('corner evidence 15 --check-delivery', 'verify approved master and delivery sums'),
    ('corner evidence 15 --movie out/part15/workprint.mp4 --checks out/part15/checks.json',
     'report on another measured edit'),
]


def add_arguments(parser):
    movie.arguments(parser)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--report', action='store_true', help='print a report (default)')
    modes.add_argument('--snapshot', metavar='LABEL')
    modes.add_argument('--archive-iteration', metavar='LABEL')
    parser.add_argument('--check-audio', action='store_true')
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


def _delivery(clip):
    if clip.path != clip.candidate:
        raise UsageError('--check-delivery requires the candidate')
    state = movie.read(movie.inside(clip.out, clip.out / 'release/state.json'))
    steps = state.get('steps', {})
    approved = steps.get('approve', {})
    master = movie.inside(clip.root / 'out', clip.out.with_suffix('.mp4'))
    if (state.get('episode') != clip.n or approved.get('approved_sha256') != clip.sha
            or approved.get('status') != 'ok' or steps.get('deliver', {}).get('status') != 'ok'
            or sha256_file(master) != clip.sha):
        raise RefusedError('approval, master and completed delivery must match this candidate')
    delivery = clip.out / 'delivery'
    manifest = movie.inside(delivery, delivery / 'SHA256SUMS')
    entries = {}
    for line in manifest.read_text().splitlines():
        sha, _, name = line.partition('  ')
        if (not SHA_RE.fullmatch(sha) or not name or Path(name).is_absolute() or name in entries
                or Path(name).as_posix() != name):
            raise RefusedError('malformed delivery manifest')
        if sha256_file(movie.inside(delivery, delivery / name)) != sha:
            raise FailError('delivery checksum mismatch for ' + name)
        entries[name] = sha
    if entries.get(master.name) != clip.sha:
        raise FailError('manifest must include the approved movie')
    clip.data['delivery_files'] = len(entries)
    clip.files['manifest'] = clip.rel(manifest)
    clip.lines.append(f'Master, approval and {len(entries)} delivery checksums match')


def _save(clip, args):
    archive = args.archive_iteration is not None
    label = args.archive_iteration if archive else args.snapshot
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,62}', label):
        raise UsageError('expected a short filename label')
    if archive and clip.path != clip.candidate:
        raise UsageError('archive the candidate, use --snapshot for another edit')
    dest = clip.destination('iterations' if archive else 'verification/evidence', label)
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
            inputs.append((clip.path, 'candidate.mp4', clip.sha))
            render = clip.out / 'render.json'
            motion = clip.checks.with_name('master.csv')
            if render.is_file() and motion.is_file():
                info = movie.read(movie.inside(clip.out, render))
                if info.get('movie') == clip.sha and info.get('frames') == clip.count:
                    for src, key in ((render, 'render_json_sha256'),
                                     (movie.inside(clip.out, motion), 'motion_csv_sha256')):
                        digest = sha256_file(src)
                        inputs.append((src, src.name, digest))
                        clip.data[key] = digest
            (stage / 'candidate.sha256').write_text(f'{clip.sha}  candidate.mp4\n')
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


def run(args, ctx):
    clip = movie.Movie(args, ctx)
    clip.lines.append('SHA-256 ' + clip.sha)
    _audio(clip, args.check_audio)
    if args.check_delivery:
        _delivery(clip)
    clip.lines.append('Review evidence only • still inspect motion and listen to the encode')
    if args.snapshot is not None or args.archive_iteration is not None:
        _save(clip, args)
    return Result(NAME, args.episode, summary=clip.lines, data=clip.data, artifacts=clip.files)
