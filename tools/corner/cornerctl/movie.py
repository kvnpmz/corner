"""Read existing movie measurements. Neither inspection nor comparison can approve a cut."""

from .config import Layout

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import jobs
from .errors import FailError, RefusedError, UsageError
from .util import sha256_file, sidecar_parts


def arguments(parser):
    parser.add_argument('episode', type=int)
    parser.add_argument('--movie', type=Path, help='episode output movie (default candidate.mp4)')
    parser.add_argument('--board', type=Path, help='shot manifest (default episodes/partN/shots.json)')
    parser.add_argument('--checks', type=Path, help='engine checks.json matching the movie')
    parser.add_argument('--compare', metavar='MOVIE|previous', help='compare decoded frames and audio')
    parser.add_argument('--dry-run', action='store_true', help='read metadata only, no FFmpeg or writes')


def inside(base, path, *, output=False):
    if not path.is_relative_to(base) or path.resolve() != path or '..' in path.parts:
        raise RefusedError(f'path must stay inside {base} without symlinks')
    if not output and not path.is_file():
        raise RefusedError(f'missing file {path}')
    return path


def read(path):
    try:
        return json.loads(path.read_bytes())
    except (ValueError, OSError) as exc:
        raise RefusedError(f'invalid {path.name}: {exc}') from None


def shots(board):
    end = 0
    table = {}
    if isinstance(board, dict) and isinstance(board.get('shots'), list):
        for shot in board['shots']:
            if (not isinstance(shot, dict) or not isinstance(shot.get('id'), str)
                    or not shot['id'] or shot['id'] in table or shot.get('start') != end
                    or type(shot.get('start')) is not int or type(shot.get('end')) is not int
                    or shot['end'] <= end):
                raise RefusedError('expected unique shot IDs and contiguous [start,end) frames')
            end = shot['end']
            table[shot['id']] = shot
    if not table or end != board.get('frames'):
        raise RefusedError('board must cover the entire movie')
    return table


def ffmpeg(movie, options):
    cmd = ['ffmpeg', '-v', 'error', '-nostdin', '-xerror', '-threads', '2',
           '-filter_threads', '1', '-i', str(movie), *options]
    result = subprocess.run(cmd, capture_output=True, timeout=220)
    if result.returncode:
        raise FailError('ffmpeg: ' + result.stderr.decode(errors='replace')[-250:].strip())
    return result.stdout


def dimensions(path):
    """Width and height of a movie's picture."""
    found = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                            '-of', 'csv=p=0:s=x', str(path)], capture_output=True, text=True, timeout=15).stdout
    try:
        width, height = (int(v) for v in found.strip().split('x'))
    except ValueError:
        raise RefusedError(f'no picture in {path.name}') from None
    return width, height


def pictures(path, frames, size, *, offset=0, crop=None):
    """These frames of a movie as pictures of one size. offset is the number of the first frame in the file."""
    from PIL import Image
    filters = ['select=' + '+'.join(f'eq(n\\,{f-offset})' for f in frames)]
    if crop:
        x, y, w, h = crop
        filters.append(f'crop={w}:{h}:{x}:{y}:exact=1')
    filters.append(f'scale={size[0]}:{size[1]}:flags=lanczos+accurate_rnd+full_chroma_int')
    raw = ffmpeg(path, ['-map', '0:v:0', '-vf', ','.join(filters), '-fps_mode', 'passthrough', '-frames:v', str(len(frames)),
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    each = size[0] * size[1] * 3
    if len(raw) != each * len(frames):
        raise RefusedError('could not extract selected frames')
    return [Image.frombytes('RGB', size, raw[i:i + each]) for i in range(0, len(raw), each)]


def save_review(path, data):
    """Publish a complete file with normal workspace permissions and no overwrite."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        stage = Path(tmp) / 'review'
        stage.write_bytes(data)
        try:
            os.link(stage, path)
        except FileExistsError:
            if path.is_symlink() or path.read_bytes() != data:
                raise RefusedError(f'different file at {path}, preserving it')


def _framehash(path, sha, cache):
    """Cache only FFmpeg's hash list. Recompute shot mapping on each review."""
    options = ['-map', '0:v:0', '-map', '0:a:0?', '-fps_mode:v', 'passthrough',
               '-threads:v', '1', '-c:v', 'rawvideo', '-c:a', 'pcm_s32le',
               '-f', 'framehash', '-hash', 'murmur3', '-']
    binary = shutil.which('ffmpeg')
    if not binary:
        raise FailError('movie comparison requires ffmpeg')
    key = hashlib.sha256(json.dumps([sha, sha256_file(binary), options]).encode()).digest()
    dest = cache / (key.hex() + '.hashes')
    try:
        data = dest.read_bytes()
        if hashlib.sha256(key + data[32:]).digest() == data[:32]:
            return data[32:], True
    except OSError:
        pass
    raw = ffmpeg(path, options)
    if sha256_file(path) != sha:
        raise RefusedError('movie changed during decode, retry')
    try:
        cache.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            stage = Path(tmp) / 'hashes'
            stage.write_bytes(hashlib.sha256(key + raw).digest() + raw)
            os.replace(stage, dest)
    except OSError:
        pass
    return raw, False


def _decode(raw):
    video, info = [], []
    audio = hashlib.sha256()
    has_audio = False
    for line in raw.splitlines():
        if line.startswith(b'0,'):
            video.append(line)
        elif line.startswith(b'1,'):
            has_audio = True
            audio.update(line)
        elif line.startswith((b'#tb 0:', b'#dimensions 0:', b'#sar 0:')):
            info.append(line)
        elif line.startswith((b'#tb 1:', b'#sample_rate 1:', b'#channel_layout_name 1:')):
            audio.update(line)
    if not video:
        raise FailError('no decoded video frames')
    return info, video, audio.hexdigest() if has_audio else None


def compare(current_hashes, previous_hashes, table, count):
    old_info, old, old_audio = _decode(previous_hashes)
    info, current, audio = _decode(current_hashes)
    if len(current) != count:
        raise FailError('decoded frame count differs from the board')
    changed = [i for i, frame in enumerate(current)
               if info != old_info or i >= len(old) or old[i] != frame]
    ranges = []
    for frame in changed:
        if ranges and ranges[-1][1] == frame:
            ranges[-1][1] += 1
        else:
            ranges.append([frame, frame + 1])
    ids = [name for name, shot in table.items()
           if any(shot['start'] < b and shot['end'] > a for a, b in ranges)]
    return dict(previous_frames=len(old), removed_tail=max(0, len(old) - count),
                changed_frames=len(changed), ranges=ranges, changed_shots=ids,
                audio_changed=audio != old_audio)


def earlier(out, sha, skip=None):
    """The newest archived cut with different bytes, or None."""
    choices = [p for p in (out / 'versions').glob('*.mp4') if p != skip]
    choices.sort(key=lambda p: (p.stat().st_mtime_ns, str(p)), reverse=True)
    return next((p for p in choices if sha256_file(inside(out, p)) != sha), None)


def changes(path, sha, previous, previous_sha, table, count, cache):
    """What differs between two decoded movies, by frame, shot and sound."""
    old, old_hit = _framehash(previous, previous_sha, cache)
    now, now_hit = _framehash(path, sha, cache)
    return dict(compare(now, old, table, count), hash_lists_reused=int(old_hit) + int(now_hit))


class Movie:
    def __init__(self, args, ctx):
        self.root, self.n = ctx.project_root, args.episode
        self.layout = Layout(self.root)
        self.out = self.part = self.layout.next
        self.candidate = self.layout.candidate
        self.path = inside(self.out, self.root / args.movie if args.movie else self.candidate)
        self.sha = sha256_file(self.path)
        self.sidecar = self.out / 'candidate.sha256'
        self.busy = self.path == self.candidate and args.command == 'review' and self._being_checked(ctx)
        if self.path == self.candidate and not self.busy:
            digest, name = sidecar_parts(inside(self.out, self.sidecar))
            if digest != self.sha or name not in (None, 'candidate.mp4', self.rel(self.path)):
                raise RefusedError('candidate sidecar does not match movie')
        base = self.part / 'shots.json'
        if args.board:
            base = self.root / args.board
        self.board = inside(self.root, base)
        board = read(self.board)
        self.shots = shots(board)
        self.count = board['frames']
        self.fps = board.get('fps', 30)
        paths = ([self.root / args.checks] if args.checks else
                 [self.path.with_suffix('') / 'checks.json',
                  self.path.parent / 'checks' / 'checks.json',
                  self.path.parent / 'checks.json',
                  self.layout.checks / 'checks.json' if self.path == self.candidate else self.path.parent / 'checks.json'])
        self.checks = None
        self.metrics = {}
        failed_preview = False
        for path in paths:
            if not path.is_file():
                continue
            data = read(inside(self.out, path))
            if isinstance(data, dict) and data.get('sha256') == self.sha:
                if (args.command == 'review' and not args.checks and not args.compare
                        and self.path == self.out / 'work/early/night/workprint.mp4'
                        and (args.frame is not None or args.frames is not None)
                        and data.get('status') == 'fail' and data.get('full_decode') == 'pass'
                        and data.get('frames') == self.count and data.get('shots') == len(self.shots)):
                    # Allow only a diagnostic look. Never attach failed checks as evidence.
                    failed_preview = True
                    break
                if (data.get('status') != 'pass' or data.get('failures') != []
                        or data.get('full_decode') != 'pass' or data.get('frames') != self.count
                        or data.get('shots') != len(self.shots)):
                    raise RefusedError('engine checks failed or disagree with the board')
                self.checks, self.metrics = path, data
                break
        if not self.checks and not self.busy and (args.checks or self.path == self.candidate or args.command == 'evidence'):
            raise RefusedError('need passing checks.json for this movie SHA, run engine/check.py or supply --checks')
        self.files = dict(movie=self.rel(self.path), board=self.rel(self.board))
        self.data = dict(sha256=self.sha, frames=self.count, shots=len(self.shots),
                         board_sha256=sha256_file(self.board))
        self.lines = [f'{self.rel(self.path)}  {self.sha[:12]}  {self.count} frames  {len(self.shots)} shots']
        if self.checks:
            self.files['checks'] = self.rel(self.checks)
            self.data['checks_sha256'] = sha256_file(self.checks)
            self.lines.append('Recorded full decode passed • ' + self.rel(self.checks))
        elif failed_preview:
            self.lines.append('FAILED workprint • diagnostic frames only')
            self.data['failed_preview'] = True
        else:
            self.lines.append('This movie is still being checked • good for looking, not for a verdict' if self.busy
                              else 'Unverified preview • using supplied board for frame numbers')
        if args.compare:
            cache = Path(ctx.cfg['limits']['cache_dir']) / 'review'
            self._compare(args.compare, args.dry_run, cache)

    def _being_checked(self, ctx):
        """The film's own job has written this movie and is checking it now, so there is no verdict yet."""
        job = jobs.last(ctx.cfg, self.root, self.n)
        return bool(job and job['state'] == 'running' and 'movie' in job.get('stages', {}))

    def rel(self, path):
        return str(path.relative_to(self.root))

    def destination(self, directory, name):
        guards = [self.layout.film(self.n), self.layout.release / 'state.json']
        if any(p.exists() or p.is_symlink() for p in guards):
            raise RefusedError('release inputs present, read-only review only')
        return inside(self.out, self.out / directory / name, output=True)

    def unchanged(self):
        for key in ('movie', 'checks', 'board', 'previous', 'speech_report'):
            digest = self.data.get('sha256' if key == 'movie' else key + '_sha256')
            if digest and sha256_file(self.root / self.files[key]) != digest:
                raise RefusedError(f'{key} changed during review, retry')

    def _compare(self, target, dry_run, cache):
        if target == 'previous':
            previous = earlier(self.out, self.sha, self.path)
            if previous is None:
                raise UsageError('no distinct archived movie, specify --compare MOVIE')
        else:
            previous = inside(self.out, self.root / target)
        self.files['previous'] = self.rel(previous)
        self.data['previous_sha256'] = sha256_file(previous)
        self.lines.append('Compare ' + self.rel(previous))
        if dry_run:
            return
        delta = changes(self.path, self.sha, previous, self.data['previous_sha256'], self.shots, self.count, cache)
        self.unchanged()
        self.data['comparison'] = delta
        ids = ', '.join(delta['changed_shots']) or 'none'
        if len(ids) > 200:
            ids = ids[:200].rsplit(', ', 1)[0] + ' … (all in --json)'
        self.lines += [f"{delta['changed_frames']} changed frames, {delta['removed_tail']} removed at end, "
                       + ('audio changed' if delta['audio_changed'] else 'audio unchanged'),
                       f"Changed shots ({len(delta['changed_shots'])}) {ids}"]
