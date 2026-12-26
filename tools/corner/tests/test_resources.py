"""Real detached jobs on two private slots. No models or movies required."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import sys
import time
import unittest
from unittest.mock import patch

from hypothesis import given, strategies as st
import numpy as np

from common import CornerTestCase, TOOLS, stamped
from cornerctl import capacity, resources, telemetry, verifyrun
from cornerctl.config import DEFAULTS, load_config
from cornerctl.errors import UsageError
from cornerctl.util import alive
sys.path.insert(0, str(TOOLS.parents[1] / "corner/engine"))
import recognition
import words
from cornerctl.resources import allocation


class Resources(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.install_fake_build(12)
        stamped(self.project, 13)
        self.locks = self.tmp / 'locks'
        (self.project/'engine/production.py').write_text("""
import os, sys, time
from pathlib import Path
part = Path(os.environ['CORNER_SLOT'])
with (part/'began').open('a') as file:
    print(sys.argv[1], file=file)
deadline = time.monotonic() + 30
while not (part/'go').exists():
    if time.monotonic() > deadline:
        sys.exit('timeout')
    time.sleep(.02)
if (part/'fail').exists():
    sys.exit('FAIL audition')
options = part/'checks/night/options.json'
options.write_text('{"fresh":[]}')
print("PASS finished")
""")

    def tearDown(self):
        for n in (12, 13):
            self.part(n, 'go').touch()
            self.run_cli('stop', n)
        super().tearDown()

    def part(self, n, name):
        return self.project/f'episodes/part{n}'/name

    def job(self, n):
        return json.loads((self.locks/f'part{n}.job.json').read_bytes())

    def until(self, condition):
        deadline = time.monotonic() + 10
        while not condition():
            self.assertLess(time.monotonic(), deadline)
            time.sleep(.03)

    def start(self, n):
        proc = self.run_cli('build', n, 'voices', '--detach')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def queue(self):
        self.start(12)
        self.until(lambda: self.part(12, 'began').exists())
        self.start(13)
        self.until(lambda: self.job(13).get('waiting_for'))
        self.assertFalse(self.part(13, 'began').exists())

    def test_queue_rejoins_and_failure_frees_the_slot(self):
        self.queue()
        _, info = self.run_json('status', 13, '--brief')
        self.assertEqual(info['progress']['stage'], 'queued')
        self.assertIn('Part 12', info['progress']['doing'])
        self.assertEqual(self.run_cli('build', 13, 'prep').returncode, 3)
        self.part(13, 'SCRIPT.md').touch()
        self.part(12, 'fail').touch()
        self.part(12, 'go').touch()
        self.part(13, 'go').touch()
        self.assertEqual(self.run_cli('build', 12, 'voices').returncode, 1)
        done = self.run_cli('build', 13, 'voices')
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertNotIn('changed after this began', done.stdout)
        self.assertEqual(self.part(13, 'began').read_text(), 'voices\n')

    def test_two_render_slots_and_one_independent_voice(self):
        stamped(self.project, 14)
        stamped(self.project, 15)
        (self.project/'engine/render_cut.py').write_text((self.project/'engine/production.py').read_text())
        try:
            for n in (12, 13, 14):
                self.part(n, 'checks/night').mkdir(parents=True)
                proc = self.run_cli('build', n, 'look', '--detach')
                self.assertEqual(proc.returncode, 0, proc.stdout)
                if n != 14:
                    self.until(lambda: self.part(n, 'began').exists())
            self.until(lambda: self.job(14).get('waiting_for'))
            self.assertFalse(self.part(14, 'began').exists())
            self.part(15, 'go').touch()
            self.assertEqual(self.run_cli('build', 15, 'voices').returncode, 0)
            self.assertEqual(self.run_cli('build', 15, 'beat', 'test').returncode, 0)
            self.assertIsNone(self.job(15)['resources']['pool'])
            self.part(12, 'go').touch()
            self.part(14, 'go').touch()
            done = self.run_cli('build', 14, 'look')
            self.assertEqual(done.returncode, 0, done.stdout)
            self.assertEqual(self.part(14, 'began').read_text(), 'look\n')
        finally:
            for n in (14, 15):
                self.run_cli('stop', n)

    def test_queued_stop_never_launches_and_other_work_is_free(self):
        self.queue()
        self.assertEqual(self.run_cli('stop', 13).returncode, 0)
        self.assertTrue(self.job(13)['stopped'])
        self.part(13, 'go').touch()
        self.assertEqual(self.run_cli('build', 13, 'models').returncode, 0)
        self.assertEqual(self.part(13, 'began').read_text(), 'models\n')
        self.assertEqual(self.job(12)['status'], 'running')

    def test_deadline_is_pending_and_detach_is_explicit(self):
        self.cfg.write_text(self.cfg.read_text().replace('build_wait_seconds = 5', 'build_wait_seconds = 1'))
        pending = self.run_cli('build', 12, 'voices')
        self.assertEqual(pending.returncode, 5, pending.stdout)
        self.assertIn('RESULT running', pending.stdout)
        self.assertIn('state=running', pending.stdout)
        self.assertEqual(self.run_cli('build', 12, 'voices', '--wait', 0).returncode, 0)
        proc, data = self.run_json('build', 12, 'voices', '--until', 'movie')
        self.assertEqual((proc.returncode, data['result'], data['ok'], data['state']), (5, 'running', False, 'running'))
        self.part(12, 'go').touch()
        self.assertEqual(self.run_cli('build', 12, 'voices', '--wait', 10).returncode, 0)
        self.assertEqual(self.part(12, 'began').read_text(), 'voices\n')

    def test_take_reader_waits_without_starting_or_consuming_a_job(self):
        self.start(12)
        self.until(lambda: self.part(12, 'began').exists())
        self.part(12, 'checks/night/options.json').write_text('{"old":[]}')
        pending, data = self.run_json('direct', 12, 'takes', '--wait', 0)
        self.assertEqual(pending.returncode, 5)
        self.assertEqual(data['next'][0], 'corner direct 12 takes')
        with ThreadPoolExecutor(1) as pool:
            request = pool.submit(self.run_json, 'direct', 12, 'takes', '--wait', 10)
            time.sleep(.6)
            self.part(12, 'go').touch()
            proc, data = request.result()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(data['takes'], {'fresh': []})
        self.assertIn('(attached)', self.run_cli('build', 12, 'voices').stdout)
        self.part(12, 'fail').touch()
        self.assertEqual(self.run_cli('build', 12, 'voices').returncode, 1)
        self.assertEqual(self.run_cli('direct', 12, 'takes').returncode, 1)
        self.assertEqual(self.part(12, 'began').read_text(), 'voices\nvoices\n')

    def test_bounded_queue_and_invalid_config(self):
        self.cfg.write_text(self.cfg.read_text().replace('[limits]', '[limits]\nqueue_timeout_seconds = 1'))
        self.start(12)
        self.until(lambda: self.part(12, 'began').exists())
        expired = self.run_cli('build', 13, 'voices')
        self.assertEqual(expired.returncode, 1, expired.stdout)
        self.assertIn('queue timeout', expired.stdout)
        self.assertFalse(self.part(13, 'began').exists())
        for bad in ('voice_slots = -1', 'voice_slots = true', 'queue_timeout_seconds = 0'):
            self._write_config()
            self.cfg.write_text(self.cfg.read_text().replace('[limits]', '[limits]\n' + bad))
            self.assertEqual(self.run_cli('build', 13, 'voices').returncode, 2, bad)

    def test_interrupted_supervisor_does_not_free_a_live_command(self):
        self.queue()
        os.kill(int((self.locks/'part12.lock').read_text()), signal.SIGKILL)
        self.assertEqual(self.run_cli('build', 13, 'voices', '--wait', 1).returncode, 5)
        self.assertFalse(self.part(13, 'began').exists())
        for n in (12, 13):
            self.part(n, 'go').touch()
        self.assertEqual(self.run_cli('build', 13, 'voices').returncode, 0)
        self.assertEqual(self.run_json('status', 12, '--brief')[1]['job']['state'], 'cut off')

    def test_policy_only_limits_heavy_jobs(self):
        limits = dict(render_slots=2, voice_slots=1, queue_timeout_seconds=60)
        for kind, mode in [('prepare', '--candidate'), ('build', 'candidate'), ('build', 'workprint'), ('build', 'look')]:
            self.assertEqual(allocation(kind, mode, limits), ['--pool', 'render', '--slots', '2', '--queue-timeout', '60'])
            self.assertFalse(allocation(kind, mode, dict(limits, render_slots=0)))
        for kind, mode in [('prepare', ''), ('build', 'approve'), ('build', 'beat shot'), ('direct', 'preview shot')]:
            self.assertFalse(allocation(kind, mode, limits))

    def speech(self, slots=1, timeout=30):
        self.cfg.write_text(self.cfg.read_text().replace('[limits]', f'''[limits]
transcribe_slots = {slots}
queue_timeout_seconds = {timeout}
sizing = "quota"
cpu_threads = 2'''))
        # Keep the actual launcher's exec, file-descriptor handling, HTTP loop
        # and cleanup. Only the private binary and the model are doubles.
        folder = self.project / 'listener'
        folder.mkdir(exist_ok=True)
        shutil.copy2(TOOLS.parent/'parakeet/hear', folder/'hear')
        (folder/'SHA256SUMS').write_text('model 1')
        server = folder/'parakeet'
        server.write_text("""#!/workspace/venv/bin/python -B
from http.server import BaseHTTPRequestHandler, HTTPServer
import os, sys, time
from pathlib import Path
part = Path(os.environ['CORNER_SLOT'])
class Answer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
    def do_POST(self):
        self.rfile.read(int(self.headers['Content-Length']))
        (part/'server').write_text(f'{os.getpid()} {os.getppid()}')
        deadline = time.monotonic() + 30
        while not (part/'go').exists() and time.monotonic() < deadline:
            time.sleep(.025)
        self.do_GET()
        self.wfile.write(b'{"text":"answer"}')
HTTPServer(('127.0.0.1', int(sys.argv[2])), Answer).serve_forever()
""")
        server.chmod(0o755)
        script = """
import os, sys, time
from pathlib import Path
import numpy as np
from cornerctl import resources
import sound, soundstage, words
part = Path(os.environ['CORNER_SLOT'])
assert os.environ['CORNER_MESH_WORKERS'] == '1'
sound.hearer = Path('listener/hear').resolve()
(part/'began').write_text(str(os.getpid()))
def align(takes, folder):
    assert len(takes) == 1
    with resources.recognition('inner', 1, 1) as fds:
        (part/'alignment').write_text(str(len(fds)))
        until = time.monotonic() + 25
        while not (part/'go').exists() and time.monotonic() < until:
            time.sleep(.025)
    return [[0]]
if sys.argv[1] == 'voices':
    words._listen = align
    assert words.listen([(np.ones(100), 'Hi')] * 2, Path('.')) == [[0], [0]]
else:
    path = part/'recording.wav'
    path.write_bytes(b'audio')
    heard, asked = soundstage.transcripts(path, path)
    assert heard == ['answer', 'answer']
    (part/'asked').write_text(str(asked))
"""
        for name in ('production', 'render_cut'):
            (self.project / f'engine/{name}.py').write_text(script)
        for n in (12, 13):
            self.part(n, 'checks/night').mkdir(parents=True, exist_ok=True)

    def listening(self, n):
        proc = self.run_cli('build', n, 'look', '--detach')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.until(lambda: self.part(n, 'began').exists())

    def waiting(self, n):
        self.until(lambda: self.run_json('status', n, '--brief')[1]['job'].get('nested_wait'))
        self.assertFalse(self.part(n, 'server').exists())

    def test_shared_transcription_across_jobs(self):
        self.speech()
        self.start(12)
        self.until(lambda: self.part(12, 'alignment').exists())
        self.assertEqual(self.part(12, 'alignment').read_text(), '1')
        self.listening(13)
        self.waiting(13)
        self.assertEqual(self.run_cli('build', 13, 'look', '--wait', 1).returncode, 5)
        self.assertEqual(self.run_cli('build', 13, 'voices').returncode, 3)
        self.part(12, 'go').touch()
        self.until(lambda: self.part(13, 'server').exists())
        self.part(13, 'go').touch()
        done = self.run_cli('build', 13, 'look', '--wait', 10)
        self.assertEqual(done.returncode, 0, done.stdout)
        record = self.job(13)['resources']
        self.assertEqual((record['pool'], record['slots'], record['mesh_workers']), ('render', 2, 1))
        self.assertLessEqual(record['requested'], record['admitted'])
        self.assertLessEqual(record['admitted'], record['work_started'])
        self.assertLessEqual(record['work_started'], record['completed'])
        self.assertEqual(record['queue_seconds'], 0)
        self.assertEqual(sum(r.get('starts', 0) for r in record['activity']), 1)
        self.assertGreater(sum(r.get('queue_seconds', 0) for r in record['activity']), .5)
        self.assertGreater(record['execution_seconds'], .5)
        self.assertEqual(self.part(13, 'asked').read_text(), '1')

    def test_cache_hit_needs_no_admission(self):
        self.speech()
        self.part(13, 'go').touch()
        self.assertEqual(self.run_cli('build', 13, 'review', '--wait', 10).returncode, 0)
        self.part(13, 'server').unlink()
        self.start(12)
        self.until(lambda: self.part(12, 'alignment').exists())
        self.assertEqual(self.run_cli('build', 13, 'review', '--wait', 8).returncode, 0)
        self.assertFalse(self.part(13, 'server').exists())
        self.assertEqual(self.part(13, 'asked').read_text(), '0')
        self.assertEqual(self.job(13)['resources']['activity'][0]['reused'], 2)

    def test_transcription_stop_and_timeout(self):
        self.speech(timeout=2)
        self.start(12)
        self.until(lambda: self.part(12, 'alignment').exists())
        self.listening(13)
        self.waiting(13)
        self.assertEqual(self.run_cli('stop', 13).returncode, 0)
        self.assertTrue(self.job(13)['stopped'])
        expired = self.run_cli('build', 13, 'look', '--wait', 8)
        self.assertEqual(expired.returncode, 1, expired.stdout)
        self.assertIn('queue timeout', Path(self.job(13)['log']).read_text())
        self.assertFalse(self.part(13, 'server').exists())
        self.assertEqual(self.run_cli('stop', 12).returncode, 0)
        self.listening(13)
        self.until(lambda: self.part(13, 'server').exists())
        pids = list(map(int, self.part(13, 'server').read_text().split()))
        self.assertEqual(self.run_cli('stop', 13).returncode, 0)
        self.until(lambda: not any(map(alive, pids)))
        self.assert_slot_free()

    def assert_slot_free(self):
        import fcntl
        with (self.locks / 'transcribe-0.lock').open() as fp:
            fcntl.flock(fp, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_transcription_survives_supervisor_loss(self):
        self.speech()
        self.listening(12)
        self.until(lambda: self.part(12, 'server').exists())
        server, launcher = map(int, self.part(12, 'server').read_text().split())
        for pid in (launcher, server):
            self.assertTrue(any(f.resolve() == self.locks/'transcribe-0.lock' for f in Path(f'/proc/{pid}/fd').iterdir()))
        os.kill(self.job(12)['pid'], signal.SIGKILL)
        os.kill(int(self.part(12, 'began').read_text()), signal.SIGKILL)
        self.listening(13)
        self.waiting(13)
        self.assertTrue(alive(server))
        os.kill(launcher, signal.SIGKILL)
        self.until(lambda: not alive(server))
        self.until(lambda: self.part(13, 'server').exists())

    def test_clean_verification_deadline_bounds_nested_recognition(self):
        self.speech()
        self.start(12)
        self.until(lambda: self.part(12, 'alignment').exists())
        with patch.dict(os.environ, CORNER_CONFIG=str(self.cfg), CORNER_PRIVATE='no', CORNER_RUN_ID='bad'):
            env = verifyrun.step_env(load_config())
        self.assertEqual(env['CORNER_LOCK_DIR'], str(self.locks))
        self.assertNotIn('CORNER_PRIVATE', env)
        self.assertNotIn('CORNER_RUN_ID', env)
        cmd = ['sh', 'episodes/part13/run', 'engine/production.py', 'dialogue']
        # Include interpreter and SciPy startup under load, then confirm the
        # step reached the queue, not merely that the process timed out.
        with patch.dict(os.environ, CORNER_RUN_ID='1' * 32):
            code, elapsed, timeout = verifyrun.run_command(cmd, self.project, env, self.tmp/'log', 6)
        rows = telemetry.collect(dict(env, CORNER_RUN_ID='1' * 32), finish=True)
        self.assertTrue(any(row.get('waiting') for row in rows), rows)
        self.assertNotEqual(code, 0)
        self.assertLess(elapsed, 10)
        self.assertTrue(self.part(13, 'began').exists())
        self.assertFalse(self.part(13, 'server').exists())
        self.assertEqual(self.run_cli('stop', 12).returncode, 0)
        code, elapsed, timeout = verifyrun.run_command(cmd, self.project, env, self.tmp/'log2', 7)
        self.assertTrue(timeout)
        self.assertNotEqual(code, 0)
        pids = list(map(int, self.part(13, 'server').read_text().split()))
        self.until(lambda: not any(map(alive, pids)))
        self.assert_slot_free()

    def test_disabled_and_two_slots_allow_concurrent_batches(self):
        for slots in (0, 2):
            self._write_config()
            self.speech(slots)
            self.start(12)
            self.until(lambda: self.part(12, 'alignment').exists())
            self.listening(13)
            self.until(lambda: self.part(13, 'server').exists())
            self.assertEqual(len(list(self.locks.glob('transcribe-*.lock'))), slots)
            for n, mode in ((12, 'voices'), (13, 'look')):
                self.part(n, 'go').touch()
                self.assertEqual(self.run_cli('build', n, mode, '--wait', 10).returncode, 0)
                for name in ('began', 'alignment', 'server', 'go', 'work/tmp/cache/heard.json'):
                    self.part(n, name).unlink(missing_ok=True)

    def test_invalid_limits_never_launch(self):
        for bad in ('mesh_workers = 7', 'cpu_threads = false', 'sizing = "automatic"',
                    'transcribe_slots = 65', 'sizing = 1', 'transcribe_slots = -1'):
            self._write_config()
            self.cfg.write_text(self.cfg.read_text().replace('[limits]', '[limits]\n' + bad))
            proc = self.run_cli('build', 12, 'prep')
            self.assertEqual(proc.returncode, 2, (bad, proc.stdout))
            self.assertFalse(self.part(12, 'began').exists())

    def test_rehearsal_beside_writer(self):
        self.part(12, 'cues.json').write_text('{}')
        self.cfg.write_text(self.cfg.read_text().replace('[limits]', '[limits]\nmesh_workers = 1'))
        (self.tmp/'tools/corner/cornerctl/previews.py').write_text("""
import os, sys, json
from pathlib import Path
assert os.environ['CORNER_MESH_WORKERS'] == '1'
if sys.argv[1] == '2':
    sys.exit('bad rehearsal')
print(json.dumps(dict(sheet='sheet', size=[10, 10], known=False, frames=[1], shots=['a'], current=True)))
""")
        self.start(12)
        self.until(lambda: self.part(12, 'began').exists())
        for frame, expected in ((1, 0), (2, 1)):
            proc = self.run_cli('direct', 12, 'rehearse', frame)
            self.assertEqual(proc.returncode, expected, proc.stdout)
            self.assertIn('run=', proc.stdout)
        # A completed trial can report a failed property even when its subprocess succeeded.
        (self.tmp/'tools/corner/cornerctl/measure.py').write_text("""
import json
print(json.dumps(dict(failed=['clearance'], advice=[], checked=['clearance'], current=True)))
""")
        self.assertEqual(self.run_cli('direct', 12, 'trial').returncode, 1)
        rows = [json.loads(row) for row in self.part(12, 'checks/cli/events.jsonl').read_text().splitlines()]
        self.assertEqual([row['result'] for row in rows], ['ok', 'fail', 'fail'])
        self.assertEqual(self.job(12)['status'], 'running')


class Decisions(unittest.TestCase):
    @given(st.integers(1, 10**8), st.integers(1, 10**6))
    def test_quota_bounds_worker_counts(self, amount, period):
        self.assertEqual(capacity.quota(f"{amount} {period}"), max(1, amount // period))
        self.assertIsNone(capacity.quota(f"max {period}"))
        self.assertIsNone(capacity.quota(f"{amount} 0"))

    def test_capacity_fallbacks(self):
        c = capacity.capacity(12, [capacity.quota("800000 100000"), capacity.cpus("0-3,5-11")])
        self.assertEqual((c.budget, capacity.workers(c, "quota"), capacity.workers(c, "current")), (8, 4, 6))
        self.assertEqual(capacity.capacity(None, [None]).budget, 1)
        for text in ('0 0', '-1 2', '1 -2', 'max', '', '10 x', '2 3 4', '3_0 2', '+2 1'):
            self.assertIsNone(capacity.quota(text))
        for text in ('0,', '1-0', 'x', '2,2', ''):
            self.assertIsNone(capacity.cpus(text))
        mounts = '33 1 0:10 /team /c rw - cgroup2 cgroup rw'
        self.assertEqual(list(capacity.cgroups('0::/team/group/a', mounts)),
                         list(map(Path, ['/c/group/a', '/c/group', '/c'])))
        self.assertEqual(capacity.capacity(12, [8, 2, 5], 7).budget, 2)

    @given(st.integers(1, 256), st.integers(1, 256), st.integers(1, 256), st.integers(1, 80),
           st.integers(0, 6), st.sampled_from(['quota', 'current']))
    def test_capacity_monotonicity(self, visible, allowed, ceiling, useful, override, policy):
        c = capacity.capacity(visible, [allowed], ceiling)
        other = capacity.capacity(visible, [allowed])
        self.assertTrue(1 <= c.budget <= min(ceiling, other.budget))
        count = capacity.workers(c, policy, override, useful)
        self.assertTrue(1 <= count <= min(6, useful, c.budget))
        self.assertLessEqual(count, capacity.workers(other, policy, override, useful))

    @given(st.sampled_from(['voices', 'look', 'beat', 'workprint', 'candidate', 'prep', 'clip', 'review']),
           st.text(max_size=45), st.integers(0, 64))
    def test_policy_routing(self, mode, target, slots):
        limits = dict(voice_slots=slots, render_slots=slots, queue_timeout_seconds=900)
        expected = {'voices': 'voice', 'look': 'render', 'workprint': 'render', 'candidate': 'render'}.get(mode)
        self.assertEqual(resources.pool_for('build', shlex.join([mode, target])), expected)
        self.assertEqual(bool(allocation('build', shlex.join([mode, target]), limits)), bool(expected and slots))

    @given(st.sampled_from(['cpu_threads', 'mesh_workers', 'transcribe_slots']),
           st.one_of(st.booleans(), st.floats(), st.text(), st.integers(-20, 5000)))
    def test_configuration_validation(self, key, value):
        limits = dict(DEFAULTS['limits'], **{key: value})
        high = dict(cpu_threads=4096, mesh_workers=6, transcribe_slots=64)[key]
        if type(value) is int and 0 <= value <= high:
            resources.validate(limits)
        else:
            with self.assertRaises(UsageError):
                resources.validate(limits)

    @given(st.lists(st.integers(0, 10), max_size=100))
    def test_ordered_deduplication(self, items):
        first, order = recognition.distinct(items)
        answers = [items[i] for i in first]
        self.assertEqual(answers, list(dict.fromkeys(items)))
        self.assertEqual([answers[i] for i in order], items)

    @given(st.binary(min_size=1, max_size=150), st.text(max_size=25))
    def test_alignment_identity(self, raw, text):
        x = np.frombuffer(raw, np.uint8).astype('f') / 256
        original = words.alignment_key(x, text)
        self.assertEqual(original, words.alignment_key(x.copy(), text))
        self.assertNotEqual(original, words.alignment_key(x, text + '!'))
        # Below a WAV quantization step. The unquantized alignment is still different.
        y = x.copy()
        y[0] += 1e-6
        np.testing.assert_array_equal((x * 32000).astype('<i2'), (y * 32000).astype('<i2'))
        self.assertNotEqual(original, words.alignment_key(y, text))

    @given(st.lists(st.integers(0, 10**6), min_size=5, max_size=5))
    def test_resource_timings_separate_queue_and_execution(self, ticks):
        start, wait, admitted, work, end = sorted(ticks)
        d = telemetry.durations(start, admitted, work, end, queued=wait)
        self.assertEqual(d['queue_seconds'] + d['execution_seconds'] + wait-start + work-admitted, d['total_seconds'])
        self.assertEqual(telemetry.durations(start, None, None, end, queued=wait)['execution_seconds'], 0)
