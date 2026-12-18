"""Read candidate evidence. Only an explicit record operation can add a benchmark."""

import csv
import json
import math
import re

from .errors import RefusedError, UsageError
from .util import sha256_file


FLAGS = ('suspect_exposure', 'unexpected_duplicates', 'near_freeze_ranges', 'large_changes')
STEPS = ('approve', 'promote', 'verify', 'guides', 'pack', 'rebuild', 'deliver')


def require(ok, message):
    if not ok:
        raise RefusedError(message)


def local(path):
    require(path.resolve() == path.absolute() and path.is_file(),
            f'need a regular local evidence file at {path}')
    return path


def read(path):
    value = json.loads(local(path).read_text())
    require(isinstance(value, dict), f'expected an object in {path}')
    return value


def number(value):
    require(type(value) in (float, int) and math.isfinite(value), 'invalid numeric measurement')
    return value


def count(value):
    require(type(value) is int and value >= 0, 'invalid count')
    return value


def candidate(directory, n, archived=False):
    video = local(directory / 'candidate.mp4')
    checks = directory / 'candidate/checks.json'
    if archived and not checks.exists():
        checks = directory / 'checks.json'
    c = read(checks)
    sha = sha256_file(video)
    require(c['sha256'] == sha and c['bytes'] == video.stat().st_size and c['bytes'] > 0,
            f'{checks} does not describe these candidate bytes')
    if not archived:
        name = f'out/part{n}/candidate.mp4'
        line = local(directory / 'candidate.sha256').read_text().split()
        require(line == [sha, name] and c['file'] == name, 'candidate path or sidecar mismatch')
    return c


def measure(directory, n):
    c = candidate(directory, n)
    r = read(directory / 'render.json')
    frames = count(c['frames'])
    require(frames > 0 and r['movie'] == c['sha256'] and r['frames'] == frames,
            'render.json does not match the candidate')
    require(c['video'] == '720x1280 30/1 H.264 High yuv420p BT.709' and
            c['audio'] == 'AAC-LC stereo 48000' and c['faststart'] is True and
            c['full_decode'] == 'pass' and r['msaa'] == 4 and r['preset'] == 'fast',
            'format, decode, sample count or preset differs from the production rules')
    seconds = number(c['duration_seconds'])
    require(c['camera_frames'] == frames and c['mix_samples_per_channel'] == 1600 * frames
            and abs(seconds - frames / 30) < 0.0001, 'picture and sound clocks disagree')
    windows = c['sync_windows']
    require(isinstance(windows, list) and len(windows) == 3 and
            len({count(w['start_sample']) for w in windows}) == 3, 'need three distinct sync windows')
    require(all(type(w['delay_samples']) is int and 0 < count(w['length']) <=
                frames * 1600 - w['start_sample'] and -1 <= number(w['correlation']) <= 1
                for w in windows), 'invalid sync windows')
    lag = max(abs(w['delay_samples']) for w in windows)
    corr = min(w['correlation'] for w in windows)
    lufs, peak = number(c['integrated_LUFS']), number(c['true_peak_dBTP'])
    require(all(isinstance(c[k], list) for k in FLAGS), 'invalid picture flags')
    flags = {k: len(c[k]) for k in FLAGS}
    failures = [k for k in FLAGS if flags[k]]
    if not -16.5 <= lufs <= -13.8 or peak > -1:
        failures.append('loudness or peak')
    if lag > 1 or corr < 0.90:
        failures.append('sync')
    if c['status'] != 'pass' or c['failures'] != []:
        failures.append('engine checks')
    metrics = dict(episode=n, sha256=c['sha256'], frames=frames, seconds=seconds,
                   shots=count(c['shots']), lines=count(c['voices']), LUFS=lufs, dBTP=peak,
                   max_lag_samples=lag, min_correlation=corr, flags=flags,
                   zero_motion_noncut_frames=count(c['zero_motion_noncut_frames']),
                   internal_width=count(r['internalWidth']), map_taps=count(r['mapTaps']),
                   msaa=r['msaa'], preset=r['preset'])
    return metrics, failures


def released(directory, metrics):
    state = read(directory / 'release/state.json')
    approval = read(directory / 'release/approval.json')
    steps = state['steps']
    require(state['episode'] == approval['episode'] == metrics['episode'] and
            all(steps.get(key, {}).get('status') == 'ok' for key in STEPS),
            'a benchmark requires a completed release through delivery')
    sha = metrics['sha256']
    require(approval['candidate_sidecar_sha256'] == sha256_file(directory / 'candidate.sha256')
            and all(record[field] == sha for record, field in (
                (approval, 'approved_sha256'), (approval, 'candidate_sha256'),
                (steps['approve'], 'approved_sha256'), (steps['approve'], 'candidate_sha256'),
                (steps['approve'], 'sidecar_sha256'), (steps['promote'], 'master_sha256'),
                (steps['verify'], 'master_sha256'), (steps['rebuild'], 'rebuilt_sha256'))),
            'release, approval and candidate hashes disagree')
    return dict(metrics, rebuild_seconds=number(steps['rebuild']['seconds']),
                delivery_files=count(steps['deliver']['files']))


def latest_release(root):
    """Find consecutive deliveries without requiring a separate snapshot per episode."""
    found = set()
    for folder, pattern, suffix in (('benchmarks', 'part*.json', '.json'),
                                    ('out', 'part*', '')):
        for path in (root / folder).glob(pattern):
            name = path.name.removesuffix(suffix)
            if not re.fullmatch(r'part[1-9][0-9]*', name) or int(name[4:]) < 15:
                continue
            if folder == 'out':
                state = path / 'release/state.json'
                if not state.exists():
                    continue
                if read(state)['steps'].get('deliver', {}).get('status') != 'ok':
                    continue
            found.add(int(name[4:]))
    require(sorted(found) == list(range(15, 15 + len(found))),
            'need consecutive deliveries starting at Part 15')
    return max(found, default=14)


def baseline(root, n):
    directory = root / f'out/part{n}'
    if n == 15 and not directory.exists() and (root / 'films/part15.mp4').is_file():
        directory = root.parents[2] / 'archive/corner/part15/out/part15'
    current, failures = measure(directory, n)
    require(not failures, f'Part {n} failed checks: {", ".join(failures)}')
    record = released(directory, current)
    pin = root / f'benchmarks/part{n}.json'
    if pin.exists() or pin.is_symlink():
        require(read(pin) == record, f'Part {n} evidence differs from its recorded benchmark')
    return record


def save(root, n, record, dry_run):
    dest = root / f'benchmarks/part{n}.json'
    require(dest.resolve() == dest.absolute() and not dest.is_symlink() and not dest.exists(),
            f'preserving existing benchmark or linked path at {dest}')
    if not dry_run:
        require(dest.parent.is_dir(), 'create the benchmarks directory first')
        with dest.open('x') as stream:
            stream.write(json.dumps(record, indent=2, sort_keys=True) + '\n')
    return str(dest.relative_to(root))


def motion(directory, frame, total, sha):
    path = directory / 'candidate/master.csv'
    if not path.exists() and directory.parent.name == 'iterations':
        path = directory / 'master.csv'
        report = read(directory / 'report.json')
        require(report['motion_csv_sha256'] == sha256_file(local(path)) and
                report['render_json_sha256'] == sha256_file(local(directory / 'render.json')) and
                report['sha256'] == sha,
                'iteration measurements differ from the archived report')
    path = local(path)
    with path.open(newline='') as stream:
        rows = csv.DictReader(stream)
        found = None
        index = -1
        for index, row in enumerate(rows):
            require(int(row['# frame']) == index < total, f'frame order mismatch in {path}')
            if index == frame:
                found = number(float(row['motion']))
                require(found >= 0, f'invalid motion in {path}')
        require(found is not None and index + 1 == total, f'incomplete series in {path}')
        return found


def comparison(directory, current, label, frame):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,62}', label):
        raise UsageError('use an iteration name under iterations/')
    before = directory / 'iterations' / label
    old = candidate(before, current['episode'], archived=True)
    require(old['sha256'] != current['sha256'], 'comparison needs distinct candidates')
    result = dict(sha256=old['sha256'], label=label, failures=old['failures'],
                  prior_flags={k: len(old[k]) for k in FLAGS})
    if frame is not None:
        render = read(before / 'render.json')
        require(0 <= frame < current['frames'] == old['frames'] == render['frames']
                and render['movie'] == old['sha256'] and render['preset'] == current['preset']
                and render['msaa'] == current['msaa'] and render['internalWidth'] == current['internal_width']
                and render['mapTaps'] == current['map_taps'] and
                old['video'] == '720x1280 30/1 H.264 High yuv420p BT.709',
                'need the same frame range, format and render settings')
        result.update(frame=frame, before_motion=motion(before, frame, old['frames'], old['sha256']),
                      after_motion=motion(directory, frame, current['frames'], current['sha256']))
    return result
