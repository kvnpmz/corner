"""Exercise the ratchet against small synthetic records in a temporary project."""

import hashlib
import json

from common import CornerTestCase


def put(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj))


def change(path, **fields):
    put(path, {**json.loads(path.read_text()), **fields})


def sample(folder, n, payload=b'candidate', released=True):
    folder.mkdir(parents=True, exist_ok=True)
    sha = hashlib.sha256(payload).hexdigest()
    (folder / 'candidate.mp4').write_bytes(payload)
    sidecar = folder / 'candidate.sha256'
    name = f'out/part{n}/candidate.mp4'
    sidecar.write_text(f'{sha}  {name}\n')
    put(folder / 'candidate/checks.json', dict(
        file=name, sha256=sha, bytes=len(payload), frames=3, camera_frames=3,
        mix_samples_per_channel=4800, duration_seconds=0.1, full_decode='pass',
        video='720x1280 30/1 H.264 High yuv420p BT.709', audio='AAC-LC stereo 48000',
        faststart=True, shots=1, voices=1, integrated_LUFS=-15, true_peak_dBTP=-2,
        sync_windows=[dict(start_sample=i, length=100, delay_samples=0, correlation=.99)
                      for i in (0, 1600, 3200)], suspect_exposure=[], unexpected_duplicates=[],
        near_freeze_ranges=[], large_changes=[], zero_motion_noncut_frames=0,
        status='pass', failures=[]))
    (folder / 'candidate/master.csv').write_text('# frame,motion\n0,0\n1,10\n2,12\n')
    put(folder / 'render.json', dict(frames=3, movie=sha, preset='fast', msaa=4,
                                     internalWidth=720, mapTaps=4))
    if not released:
        return
    steps = {k: dict(status='ok') for k in ('approve', 'promote', 'verify', 'guides',
                                             'pack', 'rebuild', 'deliver')}
    steps['approve'].update(approved_sha256=sha, candidate_sha256=sha, sidecar_sha256=sha)
    steps['promote'].update(master_sha256=sha)
    steps['verify'].update(master_sha256=sha)
    steps['rebuild'].update(rebuilt_sha256=sha, seconds=1.5)
    steps['deliver'].update(files=5)
    put(folder / 'release/state.json', dict(episode=n, steps=steps))
    put(folder / 'release/approval.json', dict(
        episode=n, approved_sha256=sha, candidate_sha256=sha,
        candidate_sidecar_sha256=hashlib.sha256(sidecar.read_bytes()).hexdigest()))


class RatchetTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.pins = self.project / 'benchmarks'
        self.pins.mkdir()
        self.base = self.project / 'out/part15'
        self.next = self.project / 'out/part16'
        self.checks = self.next / 'candidate/checks.json'
        sample(self.base, 15)
        self.check(0, 15, '--record')

    def check(self, code, *args):
        proc, data = self.run_json('ratchet', *args)
        self.assertEqual(code, proc.returncode, data)
        return data

    def test_default_checks_evidence_but_never_creates_the_next_episode(self):
        self.assertEqual(15, self.check(0)['episode'])
        self.check(3, 16)
        self.assertFalse(self.next.exists())
        self.assertFalse((self.project / 'part16').exists())
        self.assertFalse((self.base / 'release/master.mp4').exists())

    def test_automatically_compare_and_follow_new_deliveries_without_writes(self):
        self.assertEqual('corner prompt plan 16', self.check(0)['next_step'])
        brief = self.project / 'part16/PROMPT.md'
        brief.parent.mkdir()
        brief.write_text('Brief')
        self.assertEqual('corner prompt produce 16', self.check(0)['next_step'])
        sample(self.next, 16, b'new', released=False)
        self.assertEqual(15, self.check(0)['baseline']['episode'])
        change(self.checks, large_changes=[1])
        self.assertEqual(['large_changes'], self.check(1)['errors'])
        sample(self.next, 16, b'new')
        self.assertEqual('corner prompt plan 17', self.check(0)['next_step'])
        sample(self.project / 'out/part17', 17, b'next', released=False)
        self.assertEqual(16, self.check(0)['baseline']['episode'])
        self.assertEqual([self.pins / 'part15.json'], list(self.pins.iterdir()))

    def test_incomplete_or_untrusted_delivery_cannot_become_baseline(self):
        sample(self.next, 16)
        change(self.next / 'release/approval.json', approved_sha256='bad')
        self.check(3)
        self.check(3, 16)
        self.check(3, 17)
        sample(self.next, 16)
        change(self.next / 'release/state.json', steps={})
        self.assertEqual(15, self.check(0)['baseline']['episode'])
        self.check(3, 17)

    def test_drift_and_bad_sidecar(self):
        sample(self.next, 16)
        (self.next / 'candidate.sha256').write_text((self.base / 'candidate.sha256').read_text())
        self.check(3, 16)
        (self.base / 'candidate.mp4').write_bytes(b'other')
        self.check(3)

    def test_nonfinite_audio_missing_windows_and_invalid_clocks(self):
        for fields in (dict(sync_windows=[]), dict(true_peak_dBTP=float('nan')),
                       dict(camera_frames=4), dict(mix_samples_per_channel=4700),
                       dict(faststart=False), dict(near_freeze_ranges=None)):
            with self.subTest(fields=fields):
                sample(self.next, 16)
                change(self.checks, **fields)
                self.check(3, 16)

    def test_catches_regressions_even_if_engine_status_says_pass(self):
        sample(self.next, 16)
        windows = json.loads(self.checks.read_text())['sync_windows']
        windows[2]['delay_samples'] = -2
        change(self.checks, large_changes=[2], true_peak_dBTP=-0.9, sync_windows=windows)
        result = self.check(1, 16, '--record')
        self.assertEqual(['large_changes', 'loudness or peak', 'sync'], result['errors'])
        self.assertEqual(2, result['delta']['max_lag_samples'])
        self.assertFalse((self.pins / 'part16.json').exists())

    def test_approval_delivery_and_existing_files(self):
        sample(self.next, 16)
        change(self.next / 'release/approval.json', approved_sha256='different')
        self.check(3, 16, '--record')
        sample(self.next, 16)
        change(self.next / 'release/state.json', steps={})
        self.check(3, 16, '--record')
        self.check(3, 17, '--record')
        self.assertFalse((self.pins / 'part16.json').exists())
        original = (self.pins / 'part15.json').read_bytes()
        self.check(3, 15, '--record')
        self.assertEqual(original, (self.pins / 'part15.json').read_bytes())

    def test_dry_run_review_and_new_baseline(self):
        sample(self.next, 16)
        change(self.checks, true_peak_dBTP=-1.5)
        self.assertEqual(.5, self.check(0, 16)['delta']['dBTP'])
        preview = self.check(0, 16, '--record', '--dry-run')
        self.assertFalse((self.pins / 'part16.json').exists())
        self.check(0, 16, '--record')
        self.assertEqual(preview['record'], self.check(0)['measurements'])
        change(self.pins / 'part16.json', LUFS=-16)
        self.check(3)

    def test_replay_failed_before_and_reject_mismatched_settings(self):
        before = self.base / 'iterations/light'
        sample(before, 15, b'earlier')
        change(before / 'candidate/checks.json', status='fail', large_changes=[1],
               failures=['large_changes'])
        (before / 'candidate/master.csv').write_text('# frame,motion\n0,0\n1,27\n2,12\n')
        args = (15, '--before', 'light', '--frame', 1)
        pair = self.check(0, *args)['comparison']
        self.assertEqual((27, 10), (pair['before_motion'], pair['after_motion']))
        self.check(3, 15, '--before', 'light', '--frame', 3)
        change(before / 'render.json', preset='superfast')
        self.check(3, *args)
        self.check(2, 15, '--before', '../other')
        self.check(2, 15, '--frame', 0)

    def test_standard_archive_supports_frame_comparison(self):
        sample(self.next, 16, b'first', released=False)
        put(self.project / 'part16/shots.json',
            dict(frames=3, shots=[dict(id='turn', start=0, end=3)]))
        proc = self.run_cli('evidence', 16, '--archive-iteration', 'turn')
        self.assertEqual(0, proc.returncode, proc.stdout)
        sample(self.next, 16, b'second', released=False)
        args = (16, '--before', 'turn', '--frame', 2)
        self.assertEqual(12, self.check(0, *args)['comparison']['before_motion'])
        (self.next / 'iterations/turn/master.csv').write_text('stale')
        self.check(3, *args)

    def test_links_refused(self):
        self.next.symlink_to(self.base)
        self.check(3, 16)
        self.check(3, 16, '--record')
