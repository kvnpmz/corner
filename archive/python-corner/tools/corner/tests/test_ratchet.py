"""Exercise the ratchet against small synthetic records in a temporary project."""

import hashlib
import json

from common import CornerTestCase, contracts
from fixture_slot import prepare, bound_reports
from cornerctl.ratchet import measure


from measurements import evidence, put


def change(path, **fields):
    put(path, {**json.loads(path.read_text()), **fields})


def sample(folder, n, payload=b'candidate'):
    if folder.parent.name=='episodes':
        prepare(folder.parents[1],n)
    folder.mkdir(parents=True, exist_ok=True)
    sha = hashlib.sha256(payload).hexdigest()
    (folder / 'EPISODE.md').write_text(f'# Part {n}\n')
    (folder / 'candidate.mp4').write_bytes(payload)
    (folder / 'candidate.sha256').write_text(f'{sha}  episodes/part{n}/candidate.mp4\n')
    evidence(folder, sha, payload)
    if folder.parent.name=="episodes":
        put(folder/"checks/candidate-engine.json",{})
        bound_reports(folder.parents[1],n)


def deliver(root, n, payload=b'candidate'):
    from tempfile import TemporaryDirectory
    from pathlib import Path
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        sample(folder, n, payload)
        checks = json.loads((folder / 'checks/checks.json').read_text())
        render = json.loads((folder / 'checks/render.json').read_text())
    checks['file'] = f'films/part{n}.mp4'
    (root / checks['file']).write_bytes(payload)
    sha = checks['sha256']
    put(root / f'films/part{n}.checks.json', dict(
        episode=n,checks=checks,render=render,schema=2,contract=contracts.identity(n),manifest_sha256='0'*64,
        approval=dict(episode=n, approved_sha256=sha, candidate_sha256=sha),
        verified=dict(status='ok', master_sha256=sha)))


class RatchetTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.pins = self.project / 'benchmarks'
        self.pins.mkdir()
        self.base = self.project / 'films'
        self.next = self.project / 'episodes/part16'
        self.next.parent.mkdir()
        self.checks = self.next / 'checks/checks.json'
        deliver(self.project, 15)
        self.check(0, 15, '--record')

    def check(self, code, *args):
        proc, data = self.run_json('ratchet', *args)
        self.assertEqual(code, proc.returncode, data)
        return data

    def test_default_checks_evidence_but_never_creates_the_next_episode(self):
        self.assertEqual(15, self.check(0)['episode'])
        self.check(3, 16)
        self.assertFalse(self.next.exists())

    def test_compares_with_the_nearest_release_and_says_so(self):
        self.assertNotIn('next_step', self.check(0))
        sample(self.next, 16, b'new')
        data = self.check(0)
        self.assertEqual(15, data['baseline']['episode'])
        self.assertEqual(dict(part=15, why='the nearest earlier release', passed_over=[]), data['comparison'])
        self.assertIn('Compared with Part 15, the nearest earlier release', data['summary'])
        change(self.checks, large_changes=[1])
        self.check(3)
        self.assertIn('large_changes',self.metrics()[1])
        deliver(self.project, 16, b'new')
        self.next.rename(self.tmp / 'retired')
        self.next=self.project/'episodes/part17'
        sample(self.next, 17, b'next')
        self.assertEqual(16, self.check(0)['baseline']['episode'])
        self.assertEqual(15, self.check(0, 17, '--against', 15)['baseline']['episode'])
        self.assertEqual([self.pins / 'part15.json'], list(self.pins.iterdir()))

    def test_out_of_order_numbers_never_wait_for_a_missing_film(self):
        self.next = self.project/'episodes/part22'
        sample(self.next, 22, b'early number, late film')
        deliver(self.project, 24)
        data = self.check(0, 22)
        self.assertEqual((15, 'the nearest earlier release'), (data['comparison']['part'], data['comparison']['why']))
        for path in self.base.glob('part15.*'):
            path.unlink()
        data = self.check(0, 22)
        self.assertEqual(24, data['comparison']['part'])
        self.assertIn('nothing earlier is comparable', data['comparison']['why'])
        for path in self.base.glob('part24.*'):
            path.unlink()
        data = self.check(0, 22)
        self.assertEqual((None, []), (data['comparison']['part'], data['comparison']['passed_over']))
        self.assertIn('Nothing to compare with, no released film has comparable measurements', data['summary'])
        self.check(3, 22, '--against', 23)
        self.assertNotIn('23', ' '.join(data['summary']))

    def test_unverifiable_release_is_passed_over_by_name(self):
        deliver(self.project, 16)
        record = self.base / 'part16.checks.json'
        change(record, approval={})
        self.check(3)
        self.check(3, 16)
        self.next = self.project/'episodes/part17'
        sample(self.next, 17, b'next')
        data = self.check(0, 17)
        self.assertEqual(15, data['baseline']['episode'])
        self.assertEqual([16], [row['part'] for row in data['comparison']['passed_over']])
        self.check(3, 17, '--against', 16)
        deliver(self.project, 16)
        change(record, verified=dict(status='failed'))
        self.check(3, 16, '--record')
        self.assertEqual(15, self.check(0, 17)['baseline']['episode'])

    def test_drift_and_bad_sidecar(self):
        sample(self.next, 16)
        (self.next / 'candidate.sha256').write_text('wrong')
        self.check(3, 16)
        (self.base / 'part15.mp4').write_bytes(b'other')
        self.check(3, 15)

    def test_delivery_checks_movie_without_archive(self):
        args = ('evidence', 15, '--check-delivery')
        self.assertEqual(self.run_cli(*args).returncode, 0)
        (self.base / 'part15.mp4').write_bytes(b'corrupt')
        self.assertNotEqual(self.run_cli(*args).returncode, 0)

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
        self.check(3,16)
        values,errors=self.metrics()
        self.assertEqual(['large_changes','loudness or peak','sync'],errors)
        self.assertEqual(2,values['max_lag_samples'])
        self.assertFalse((self.pins / 'part16.json').exists())

    def test_approval_delivery_and_existing_files(self):
        sample(self.next, 16)
        self.check(3, 16, '--record')
        self.check(3, 17, '--record')
        self.assertFalse((self.pins / 'part16.json').exists())
        original = (self.pins / 'part15.json').read_bytes()
        self.check(3, 15, '--record')
        self.assertEqual(original, (self.pins / 'part15.json').read_bytes())

    def test_dry_run_review_and_new_baseline(self):
        sample(self.next, 16)
        change(self.checks, true_peak_dBTP=-1.5)
        self.check(3,16)
        self.assertEqual(.5,self.metrics()[0]['dBTP']-self.check(0,15)['measurements']['dBTP'])
        deliver(self.project, 16)
        self.next.rename(self.tmp / 'retired')
        preview = self.check(0, 16, '--record', '--dry-run')
        self.assertFalse((self.pins / 'part16.json').exists())
        self.check(0, 16, '--record')
        self.assertEqual(preview['record'], self.check(0)['measurements'])
        change(self.pins / 'part16.json', LUFS=-16)
        self.check(3)

    def test_links_refused(self):
        self.next.symlink_to(self.base)
        self.check(3, 16)
        self.check(3, 16, '--record')

    def metrics(self):
        return measure(json.loads(self.checks.read_bytes()),json.loads((self.checks.parent/'render.json').read_bytes()),16)

    def test_exact_limits_and_just_outside(self):
        sample(self.next,16)
        data=json.loads(self.checks.read_bytes())
        for level in [-16.501,-16.5,-13.8,-13.799]:
            change(self.checks,integrated_LUFS=level)
            self.assertEqual(bool(self.metrics()[1]),level<-16.5 or level>-13.8)
        for value in (-1.0,-.999):
            change(self.checks,integrated_LUFS=-15,true_peak_dBTP=value)
            self.assertEqual(bool(self.metrics()[1]),value>-1)
        for lag in (-2,-1,1,2):
            for r in (.8999,.90):
                data['sync_windows'][1].update(delay_samples=lag,correlation=r)
                put(self.checks,data)
                self.assertEqual(bool(self.metrics()[1]),abs(lag)>1 or r<.9)
