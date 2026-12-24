"""Read candidate evidence. Only an explicit record operation can add a benchmark."""

from .config import Layout
import json
import math

from .errors import RefusedError, UsageError
from .util import sha256_file


FLAGS = ('suspect_exposure', 'unexpected_duplicates', 'near_freeze_ranges', 'large_changes')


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


def candidate_record(layout, n):
    require(layout.number() == n, f'expected Part {n} in next/EPISODE.md')
    checks = read(layout.checks / 'checks.json')
    render = read(layout.checks / 'render.json')
    sha = sha256_file(local(layout.candidate))
    name = str(layout.candidate.relative_to(layout.root))
    require(checks['sha256'] == sha and checks['bytes'] == layout.candidate.stat().st_size > 0,
            'checks do not describe the current candidate')
    require(local(layout.sidecar).read_text().split() == [sha, name] and checks['file'] == name,
            'candidate path or sidecar mismatch')
    return checks, render


def measure(c, r, n):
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


def release_record(layout, n, verified):
    checks, render = candidate_record(layout, n)
    approval = read(layout.release / 'approval.json')
    require(approval['candidate_sidecar_sha256'] == sha256_file(local(layout.sidecar)),
            'approval does not match candidate sidecar')
    summary = {k: render[k] for k in ('movie', 'frames', 'internalWidth', 'mapTaps', 'msaa', 'preset')}
    checks['file'] = str(layout.film(n).relative_to(layout.root))
    record = dict(episode=n, approval=approval, verified=verified, checks=checks, render=summary)
    validate(record, n, layout.candidate, checks['file'])
    return record


def validate(record, n, path, name):
    if 'schema' in record or 'contract' in record:
        from .contracts import identity
        import re
        require(record.get('schema')==2 and record.get('contract')==identity(n)
                and re.fullmatch(r'[0-9a-f]{64}',record.get('manifest_sha256','')),
                'unsupported release evidence, use source checkout')
    sha = sha256_file(local(path))
    checks, approval, verified = record['checks'], record['approval'], record['verified']
    require(record['episode'] == approval['episode'] == n and verified['status'] == 'ok'
            and checks['bytes'] == path.stat().st_size > 0 and checks['file'] == name
            and sha == checks['sha256'] == verified['master_sha256']
            == approval['approved_sha256'] == approval['candidate_sha256'],
            f'Part {n} approval, film and checks disagree')
    current, failures = measure(checks, record['render'], n)
    require(not failures, f'Part {n} failed checks: {", ".join(failures)}')
    return current


def baseline(root, n):
    layout = Layout(root)
    film = layout.film(n)
    pin = layout.benchmark(n)
    if n == 15 and not layout.record(n).exists():
        record = read(pin)
        require(record['episode'] == n and record['sha256'] == sha256_file(local(film)),
                'Part 15 differs from its recorded benchmark')
        return record
    current = validate(read(layout.record(n)), n, film, str(film.relative_to(layout.root)))
    if pin.exists() or pin.is_symlink():
        require(read(pin) == current, f'Part {n} evidence differs from its recorded benchmark')
    return current


def difference(current, base):
    """Signed changes in the measurements two films share."""
    return {k: round(current[k] - base[k], 8) for k in (
        'LUFS', 'dBTP', 'max_lag_samples', 'min_correlation',
        'zero_motion_noncut_frames', 'internal_width', 'map_taps')}


def save(root, n, record, dry_run):
    dest = Layout(root).benchmark(n)
    require(dest.resolve() == dest.absolute() and not dest.is_symlink() and not dest.exists(),
            f'preserving existing benchmark or linked path at {dest}')
    if not dry_run:
        require(dest.parent.is_dir(), 'create the benchmarks directory first')
        with dest.open('x') as stream:
            stream.write(json.dumps(record, indent=2, sort_keys=True) + '\n')
    return str(dest.relative_to(root))
