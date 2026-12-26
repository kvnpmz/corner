"""Isolated tests of the scene graph, real take conform, CLI jobs, forks and rollback."""
import contextlib
import hashlib
import io
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch
import wave

from common import CornerTestCase, FIXTURES, TOOLS

ENGINE = TOOLS.parents[1] / 'corner/engine'
sys.path.insert(0, str(ENGINE))
import numpy as np
from common import engine_context, prior
with engine_context():
    import directed
    import sound
    import voicebank
from directions import COLUMNS, EditBoundsError, animate, camera_frames, read, resolve, resolve_scene


class GraphTests(unittest.TestCase):
    def setUp(self):
        self.scene = read(FIXTURES / 'short.json')
        self.events = [dict(id='four', speaker='M', start=0, end=16),
                       dict(id='what', speaker='G', start=66, end=96)]

    def compile(self):
        plan = resolve_scene(self.scene, self.events)
        board = plan[0]
        art = {k: np.zeros((board['frames'], 4)) for k in 'MG'}
        art['M'][:16] = [.5, .4, .3, .2]
        camera_frames(self.scene, board)
        return animate(self.scene, self.events, plan, art)

    def test_real_ending_graph(self):
        scene = dict(version=1, end='line.stop.end+44', actors={'M': {}, 'G': {}},
                     cameras={'car':'python'}, actions=read(FIXTURES/'ending.json'),
                     shots=[dict(id='quote', at=0, camera='car', visible=['G']),
                            dict(id='peace', at='line.stop.end-3', camera='car', visible=['M','G'])])
        for delay in (0, 6):
            e = [dict(id='stop', start=1460+delay, end=1533+delay, speaker='G')]
            plan = resolve(scene, e)
            board, beats, _ = plan
            self.assertEqual(board['shots'][1]['start'], 1530+delay)
            art = {k: np.zeros((board['frames'], 4)) for k in 'MG'}
            a = animate(scene, e, plan, art)
            self.assertEqual(np.argmax(a['silent']['M']), 1542+delay)
            self.assertEqual(np.argmax(np.array(a['actors']['M'])[:, COLUMNS.index('blink')]), 1550+delay)
            self.assertEqual(a['actors']['G'][-1][COLUMNS.index('bx')], -3)

    def test_film_length_uses_the_resolved_end(self):
        for n in (1499, 1500, 1637, 1800, 1801):
            for end in (n, f'line.what.end+{n - self.events[-1]["end"]}'):
                with self.subTest(end=end, frames=n):
                    self.scene['end'] = end
                    if 1500 <= n <= 1800:
                        board = resolve(self.scene, self.events)[0]
                        self.assertEqual((board['frames'], board['shots'][-1]['end']), (n, n))
                    else:
                        with self.assertRaisesRegex(EditBoundsError, f'{n}.*1500.*1800'):
                            resolve(self.scene, self.events)

    def test_camera_and_speech_independent(self):
        self.scene['shots'][0]['visible'] = ['G']
        board, _, _ = resolve_scene(self.scene, self.events)
        self.assertEqual(board['shots'][0]['offscreen'], ['M'])
        cams = camera_frames(self.scene, board)
        self.assertEqual(cams[61][1:], self.scene['cameras']['glass']['to'])
        self.assertEqual(cams[62][1:], self.scene['cameras']['second'])
        a = self.compile()
        self.assertEqual(a['actors']['M'][2][9:13], [.5,.4,.3,.2])
        self.assertEqual(a['actors']['M'][106][9], 0)
        self.assertGreater(a['silent']['M'][106], 1)
        g = np.array(a['actors']['G'])
        self.assertEqual(g[13, 16], 11)
        self.assertLess(g[13, 7], g[17, 7])
        self.assertEqual(g[17, 7], 18)
        self.assertEqual(self.compile(), a)

    def test_camera_holds_either_side_of_a_named_move(self):
        camera = self.scene['cameras']['glass']
        self.events[0].update(text='He was punctual.', words=[0., .15, .4], startSample=0)
        for settings in (dict(at='word.four.punctual', over=20), dict(until='cue.dip.peak', over=20),
                         dict(at='line.four.end-4', until='cue.dip.peak', curve='linear')):
            self.scene['cameras']['glass'] = camera | settings
            board = resolve_scene(self.scene, self.events)[0]
            self.assertEqual(board['shots'][0]['move'], dict(first=12, last=32))
            rows = camera_frames(self.scene, board)
            self.assertTrue(all(r[1:] == camera['from'] for r in rows[:13]))
            self.assertTrue(all(r[1:] == camera['to'] for r in rows[32:62]))
            self.assertAlmostEqual(rows[22][-1], 53)
            self.assertAlmostEqual(rows[17][-1], 54 if 'curve' in settings else 54.375)
        for settings in (dict(at=30, over=32), dict(at=1, until=1), dict(at=1, over=0),
                         dict(at=30, until=50, over=20), dict(until='word.four.missing')):
            self.scene['cameras']['glass'] = camera | settings
            with self.assertRaises(ValueError):
                self.compile()

    def test_profiles_recovery_and_custom_rig(self):
        self.scene['actors']['M'].update(tempo=2, strength=.5, rest={'roll':2})
        self.scene['actions'] = [['yes','M','nod',30], ['recover','M','settle',60,{'fall':4}],
                                 ['eye','M','phrase','cue.yes.end+10',
                                  {'channels':'gazeX', 'keys':[[-4,0],[0,6],[4,0]]}]]
        rows = np.array(self.compile()['actors']['M'])
        self.assertEqual(rows[30,6], 3)
        self.assertTrue((rows[:,8] == 2).all())
        self.assertEqual(rows[34,6], 0)
        self.assertEqual(rows[45,16], 3)
        self.assertEqual(rows[60,3], -1.5)
        self.assertEqual(rows[64,3], 0)
        plan = resolve_scene(self.scene, self.events)
        art = {k:np.zeros((132,4)) for k in 'MG'}
        with self.assertRaisesRegex(ValueError, 'M.*rig column'):
            animate(self.scene, self.events, plan, art, base=lambda *args: 0.)

    def test_fail_closed(self):
        for target, change, label in [
            (0, dict(at='line.unknown.end'), 'notice'),
            (0, dict(lead=2.5), 'notice'),
            (0, dict(actor='X'), 'notice'),
            (0, dict(do='magic'), 'notice'),
            (0, dict(at='cue.dip.end', values={'jaw':.7}), 'notice'),
            (1, dict(at='cue.glimpse.start'), 'circular'),
            (2, dict(at=-2), 'dip'),
            (2, dict(id='notice'), 'unique'),
            (2, dict(hold=900), 'dip'),
            (2, dict(at=True), 'dip'),
            (3, dict(at='shot.missing.start+1'), 'forward'),
            (4, dict(strength=float('nan')), 'hint'),
            (5, dict(at=12), 'speech'),
            (6, dict(width=0), 'swallow'),
        ]:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, label):
                self.setUp()
                self.scene['actions'][target].update(change)
                self.compile()

    def test_cut_cycle_and_camera(self):
        shot = self.scene['shots'][0]
        for change, label in [(dict(at='shot.hook.end'), 'hook'),
                              (dict(at=1), 'hook'), (dict(at=0, camera='bad'), 'camera')]:
            shot.update(change)
            with self.assertRaisesRegex(ValueError, label):
                self.compile()
        shot.update(camera='glass')
        self.scene['shots'][1]['at'] = 'shot.hook.end'
        with self.assertRaisesRegex(ValueError, 'circular'):
            self.compile()
        self.scene['shots'][1]['at'] = 62
        self.scene['cameras']['glass']['from'][6] = 0
        with self.assertRaisesRegex(ValueError, 'lens'):
            self.compile()

    def test_overlap_and_explicit_blend(self):
        cue = dict(id='another', actor='M', do='nod', at='cue.dip.peak')
        self.scene['actions'].append(cue)
        with self.assertRaisesRegex(ValueError, 'another.*pitch.*dip'):
            self.compile()
        cue['blend'] = 'add'
        self.assertEqual(self.compile()['actors']['M'][32][6], 9)

    def test_bend_folds_the_body_over_and_gives_it_back(self):
        self.scene['actions'] = []
        plain = np.array(self.compile()['actors']['G'])
        self.scene['actions'] = [['pick', 'G', 'bend', 45, {'hold': 6}]]
        bent = np.array(self.compile()['actors']['G']) - plain
        y, bx = COLUMNS.index('y'), COLUMNS.index('bx')
        for f in (45, 51):
            np.testing.assert_allclose(bent[f, [y, bx]], [-.1, 38], atol=1e-9)
        self.assertTrue(0 < bent[30, bx] < 38 and 0 < bent[60, bx] < 38)
        np.testing.assert_allclose(bent[[0, 20, 76, 131]], 0, atol=1e-9)
        np.testing.assert_array_equal(np.delete(bent, [y, bx], 1), 0)
        self.scene['actions'].append(['sag', 'G', 'lean', 52])
        with self.assertRaisesRegex(ValueError, 'sag.*bx.*pick'):
            self.compile()

    def test_until_holds_a_gesture_to_a_place_in_the_film(self):
        self.scene['actions'] = [['down', 'M', 'nod', 30, {'until': 'line.what.start'}]]
        pitch = np.array(self.compile()['actors']['M'])[:, COLUMNS.index('pitch')]
        self.assertEqual((pitch[30], pitch[66], pitch[74]), (6, 6, 0))
        self.scene['actions'][0][4]['hold'] = 4
        with self.assertRaisesRegex(ValueError, 'down.*hold or until'):
            self.compile()

    def test_compact_and_named_are_equivalent(self):
        expected = self.compile()
        self.scene['actions'][2] = ['dip', 'M', 'nod', 32, {'strength':.5}]
        self.scene['actions'][5] = ['answer', 'M', 'almost', 'line.what.end+10']
        self.assertEqual(expected, self.compile())
        self.scene['actions'][2][4] = {'at': 53}
        with self.assertRaisesRegex(ValueError, 'dip'):
            self.compile()

    def test_failed_publication_rolls_back(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path/'b').write_bytes(b'previous')
            (path/'direction.json').write_bytes(b'good')
            replace = os.replace
            def fail(src, dest):
                if dest.name == 'direction.json':
                    raise OSError('interrupted')
                replace(src, dest)
            with patch.object(os, 'replace', fail), self.assertRaises(OSError):
                directed.publish(path, {'a': b'new', 'b': b'new', 'direction.json': b'new'})
            self.assertEqual({p.name:p.read_bytes() for p in path.iterdir()},
                             {'b':b'previous', 'direction.json':b'good'})


    def test_the_music_a_mix_names_is_an_input(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.chdir(folder):
            here = Path('episodes/part18')
            for name in ('episodes/part18', 'audio/music'):
                Path(name).mkdir(parents=True)
            (here/'approved.json').write_text('{}')
            (here/'mix.py').write_text('bed = sound.raw("audio/music/neon_drive.v2.wav")\n')
            song = Path('audio/music/neon_drive.v2.wav')
            empty = types.SimpleNamespace()
            with patch.object(directed, 'HERE', here), patch.dict(sys.modules, blocking=empty, readings=empty):
                with self.assertRaisesRegex(ValueError, 'neon_drive.v2.wav'):
                    directed.dependencies()
                song.write_bytes(b'music')
                self.assertEqual(directed.dependencies(), {song})


class DirectCLI(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.ep = self.project/'episodes/part18'
        prior(self.project,17)
        shutil.copytree(TOOLS/'cornerctl',self.tmp/'tools/corner/cornerctl')
        shutil.copytree(TOOLS/'templates',self.tmp/'tools/corner/templates')
        shutil.copytree(TOOLS/'release/cornerrelease',self.tmp/'tools/corner/release/cornerrelease')
        for name in ('video_check.py','video_check.requirements.txt'):
            shutil.copy2(TOOLS.parent/name,self.tmp/'tools'/name)
        subprocess.run(['git','init','-q'],cwd=self.tmp,check=True)
        for key,value in [('user.name','fixture'),('user.email','fixture@localhost')]:
            subprocess.run(['git','config','--local',key,value],cwd=self.tmp,check=True)
        subprocess.run(['git','commit','--allow-empty','-qm','scratch start'],cwd=self.tmp,check=True)
        shutil.copytree(ENGINE, self.project/'engine')
        self.assertEqual(self.run_cli('fork',18,'--from',17,'--dry-run').returncode,0)
        self.assertFalse(self.ep.exists())
        self.assertEqual(self.run_cli('fork',18,'--from',17).returncode,0)
        self.assertEqual(read(self.ep/'cues.json')['shots'], [])
        self.assertFalse((self.ep/'SCRIPT.md').exists())
        self.assertFalse((self.ep/'approved.json').exists())

    def snapshot(self):
        return {p.relative_to(self.project): p.read_bytes() if p.is_file() else None
                for p in self.project.rglob('*')}

    def fixture(self):
        shutil.copytree(ENGINE.parent/'library/cast', self.project/'library/cast')
        self.wav = self.project/sound.takepath('javert', 'One.', 'a')
        self.wav.parent.mkdir(parents=True)
        samples = 7744
        with wave.open(str(self.wav),'wb') as stream:
            stream.setparams((1,2,48000,0,'NONE',''))
            stream.writeframes(b''.join(struct.pack('<h', int(9000*math.sin(i*.06))) for i in range(samples)))
        shutil.copy(self.wav, self.project/sound.takepath('javert', 'One.', 'b'))
        (self.ep/'SCRIPT.md').write_text('**G / one** One.\n')
        spec = dict(lines=dict(one=dict(direction='quiet', sample=500, pick=0, why='clean attack',
                                        reads=[dict(tag='a'),dict(tag='b')])))
        (self.ep/'voices.json').write_text(json.dumps(spec))
        scene = dict(version=1, actors={'M':{},'G':{}}, end='line.one.end+1494',
                     cameras={'c':[0,1,2,0,1,0,45]}, shots=[dict(id='a',at=0,visible=['M'],camera='c')],
                     actions=[dict(id='try',actor='M',do='almost',at='line.one.end+9')])
        (self.ep/'cues.json').write_text(json.dumps(scene))
        self.lock()

    def lock(self):
        with contextlib.chdir(self.project), contextlib.redirect_stdout(io.StringIO()), \
                patch.object(sound, "hear", side_effect=lambda *paths:["One."]*len(paths)), \
                patch.object(voicebank.words, "listen", side_effect=lambda takes:[None]*len(takes)):
            voicebank.audition()
            voicebank.conform(True)

    def production_project(self):
        self.fixture()
        shutil.copy(TOOLS/"corner", self.tmp/"tools/corner")
        shutil.copy(TOOLS/"release/corner-release", self.tmp/"tools/corner/release")
        self.cfg.write_text(self.cfg.read_text().replace("/workspace/tools/corner/release/corner-release",
                           str(self.tmp/"tools/corner/release/corner-release")))
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=self.tmp, text=True).strip()

        shutil.copy(ENGINE.parent/".gitignore", self.project)
        (self.ep/"mix.py").write_text("GAIN = 6  # the short test tone otherwise encodes at -21.1 LUFS\ndef design(session): pass\n")
        git("add", "tools", "project/engine", "project/library", "project/.gitignore")
        git("commit", "-qm", "infrastructure")
        return git

    def test_parallel_preparations_and_local_cue_correction(self):
        from concurrent.futures import ThreadPoolExecutor
        git = self.production_project()
        def prepare(n):
            proc = self.run_cli("prepare", n, "--wait", 60, timeout=90)
            self.assertEqual(proc.returncode, 0, proc.stdout)
            self.assertNotIn("state=running", proc.stdout)
        prepare(18)
        first = read(self.ep/"shots.json")["frames"]
        early = self.ep/"work/early/night/workprint.mp4"
        early.parent.mkdir(parents=True, exist_ok=True)
        early.write_bytes(b"keep for comparison")
        cues = read(self.ep/"cues.json")
        cues["end"] = "line.one.end+1500"
        (self.ep/"cues.json").write_text(json.dumps(cues))

        other = self.project/"episodes/part19"
        self.assertEqual(self.run_cli("fork", 19, "--from", 17).returncode, 0)
        for name in ("SCRIPT.md", "cues.json", "voices.json", "mix.py"):
            shutil.copy(self.ep/name, other/name)
        shutil.copytree(self.ep/"checks/night", other/"checks/night")
        options = other/"checks/night/options.json"
        options.write_text(options.read_text().replace("episodes/part18/", "episodes/part19/"))
        proc = self.run_cli("build", 19, "approve", "--wait", 60, timeout=90)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        before = git("rev-parse", "HEAD")
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(prepare, [18, 19]))
        revisions = git("rev-list", before + "..HEAD").splitlines()
        self.assertEqual(len(revisions), 4)
        for rev in revisions:
            subject = git("show", "-s", "--format=%s", rev)
            n = int(subject.split()[2])
            names = git("diff", "--name-only", rev+"^", rev).splitlines()
            self.assertTrue(names and all(x.startswith(f"project/episodes/part{n}/") for x in names))
        self.assertEqual(read(self.ep/"shots.json")["frames"], first + 6)
        self.assertEqual(early.read_bytes(), b"keep for comparison")

    def test_prepare_commits_only_the_episode_before_final_prep(self):
        git = self.production_project()
        other = self.project/"episodes/part19"
        other.mkdir()
        (other/"note").write_text("staged")
        git("add", "project/episodes/part19")
        (other/"note").write_text("unstaged")
        before = git("rev-parse", "HEAD")
        self.assertEqual(self.run_cli("prepare", 18, "--dry-run").returncode, 0)
        self.assertEqual(git("rev-parse", "HEAD"), before)
        for i in range(2):
            result = self.run_cli("prepare", 18, "--wait", 60, timeout=70)
            self.assertEqual(result.returncode, 0, result.stdout)
            if not i:
                head = git("rev-parse", "HEAD")
                self.assertIn("cues.json", git("ls-tree", "HEAD^:project/episodes/part18"))
                self.assertNotIn("direction.json", git("ls-tree", "HEAD^:project/episodes/part18"))
                self.assertNotIn("episodes/part18/cues.json", read(self.ep/"direction.json")["saved"])
            else:
                self.assertIn("current preparation", result.stdout)
                self.assertEqual(git("rev-parse", "HEAD"), head)
        self.assertEqual(git("diff", "--cached", "--name-only"), "project/episodes/part19/note")
        self.assertEqual(git("show", ":project/episodes/part19/note"), "staged")
        self.assertEqual((other/"note").read_text(), "unstaged")
        names = git("diff", "--name-only", before, "HEAD").splitlines()
        self.assertTrue(names and all(x.startswith("project/episodes/part18/") for x in names))
        shared = self.project/"engine/gestures.py"
        shared.write_text(shared.read_text() + "\n")
        result = self.run_cli("prepare", 18, "--wait", 60, timeout=70)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("shared files have uncommitted changes: engine/gestures.py. Somebody may still", result.stdout)
        self.assertIn("Do not commit or revert them unless they are yours", result.stdout)
        git("checkout", "--", "project/engine/gestures.py")
        head = git("rev-parse", "HEAD")
        (self.ep/"mix.py").write_text("# staged\n")
        git("add", "project/episodes/part18/mix.py")
        self.assertIn("resolve staged", self.run_cli("prepare", 18).stdout)
        self.assertEqual(git("rev-parse", "HEAD"), head)

    def test_take_shows_current_picks_before_compile(self):
        self.fixture()
        voices = read(self.ep/'voices.json')
        voices['lines']['one']['sample'] = 33599
        (self.ep/'voices.json').write_text(json.dumps(voices))
        proc, data = self.run_json('direct', 18, 'take', 'one')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        picked, other = data['takes']['one']
        self.assertEqual(picked['words'], [[0, 'One.']])
        self.assertEqual(picked['placed'], {'one': 20})
        self.assertNotIn('placed', other)
        self.assertIn('estimated take frames', data['summary'][1])
        self.assertIn('film frames one=20', data['summary'][2])
        proc, data = self.run_json('direct', 18, 'takes', '--timing')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(data['timing']['rows'][0], dict(line='one', pick=0, start=20, end=26, assumed=False))
        del voices['lines']['one']['pick']
        (self.ep/'voices.json').write_text(json.dumps(voices))
        proc, data = self.run_json('direct', 18, 'takes', '--timing')
        self.assertTrue(data['timing']['rows'][0]['assumed'])
        self.assertFalse((self.ep/'performance.json').exists())

    def test_preservation_and_read_only(self):
        self.fixture()
        (self.ep/'blocking.py').write_text('CUSTOM=1\n')
        before = self.snapshot()
        self.assertEqual(self.run_cli('fork',18,'--from',17).returncode,3)
        for args in [('direct',18,'check'), ('direct',18,'actor','M'),
                     ('direct',18,'shot','a'), ('direct',18,'compile','--dry-run'),
                     ('direct',18,'preview','try','--dry-run')]:
            proc, data = self.run_json(*args)
            self.assertEqual(proc.returncode,0,proc.stdout)
            self.assertTrue(data['ok'])
            self.assertEqual(self.snapshot(),before)
        self.assertFalse((self.ep/'checks/cli').exists())
        self.assertEqual([f.name for f in (self.tmp/'locks').iterdir()],['new.lock'])
        self.assertEqual(self.run_cli('direct',19,'compile').returncode,3)

    def test_compile_and_stale(self):
        self.fixture()

        def finished(*cmd):
            for _ in range(6):
                result = self.run_cli(*cmd)
                if 'state=running' not in result.stdout:
                    return result
            self.fail(result.stdout)

        original = None
        for i in range(2):
            proc = finished('direct',18,'compile')
            self.assertEqual(proc.returncode,0,proc.stdout)
            now = {k:(self.ep/k).read_bytes() for k in (*directed.OUTPUT,directed.RECEIPT)}
            if i:
                self.assertEqual(now, original)
            original = now
        self.assertEqual(now['candidate.srt'], b'1\n00:00:00,000 --> 00:00:00,800\nOne.\n')
        for path in [self.ep/'cues.json',self.ep/'craft.py',self.project/'engine/gestures.py',
                     self.wav,self.ep/'approved.json',self.ep/'animation.json']:
            raw = path.read_bytes()
            path.write_bytes(raw+b' ')
            proc = finished('build',18,'candidate')
            self.assertEqual(proc.returncode,1,proc.stdout)
            self.assertIn('stale',proc.stdout)
            path.write_bytes(raw)
        self.wav.write_bytes(b'changed')
        self.assertEqual(finished('direct',18,'compile').returncode,1)
        (self.ep/'cues.json').write_text('{"version":1,"version":2}')
        self.assertIn('duplicate',finished('direct',18,'compile').stdout)
        self.assertEqual({k:(self.ep/k).read_bytes() for k in original},original)

    def test_out_of_range_edit_never_replaces_a_good_conform(self):
        self.fixture()
        cues = self.ep / 'cues.json'
        scene = read(cues)
        good = self.run_cli('direct', 18, 'compile', '--wait', 20)
        self.assertEqual(good.returncode, 0, good.stdout)
        saved = {name: (self.ep/name).read_bytes() for name in (*directed.OUTPUT, directed.RECEIPT)}
        for end in (1499, 1801):
            cues.write_text(json.dumps(dict(scene, end=end)))
            for mode in ('check', 'compile'):
                with self.subTest(end=end, mode=mode):
                    failed = self.run_cli('direct', 18, mode, '--wait', 20)
                    self.assertEqual(failed.returncode, 1, failed.stdout)
                    self.assertRegex(failed.stdout, f'{end}.*1500.*1800')
                    self.assertEqual({name: (self.ep/name).read_bytes() for name in saved}, saved)

    def test_errors_name_the_missing_step_or_the_episode_file(self):
        self.fixture()
        lock = (self.ep/'approved.json').read_bytes()
        (self.ep/'approved.json').unlink()
        proc = self.run_cli('direct', 18, 'check')
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn('lock the takes first with corner build 18 approve', proc.stdout)
        (self.ep/'approved.json').write_bytes(lock)
        (self.ep/'blocking.py').write_text('def base(actor, frame, events, speech):\n    return {"m": 1}[actor]\n')
        self.assertIn("blocking.py:2 in base: KeyError 'M'", self.run_cli('direct', 18, 'check').stdout)

    def test_loading_a_saved_edit_checks_its_length_even_with_a_matching_receipt(self):
        self.fixture()
        result = self.run_cli('direct', 18, 'compile', '--wait', 20)
        self.assertEqual(result.returncode, 0, result.stdout)
        shots = self.ep/'shots.json'
        stamp = self.ep/'direction.json'
        receipt = read(stamp)
        for n in (1499, 1801):
            with self.subTest(frames=n):
                shots.write_bytes(directed.encode(dict(read(shots), frames=n)))
                receipt['outputs']['shots.json'] = directed.digest(shots.read_bytes())
                stamp.write_bytes(directed.encode(receipt))
                proc = subprocess.run(['sh', 'episodes/part18/run', 'episodes/part18/prepare.py', 'ready'],
                                      cwd=self.project, capture_output=True, text=True)
                self.assertNotEqual(proc.returncode, 0)
                self.assertRegex(proc.stderr, f'{n}.*1500.*1800')

    def test_prep_capture_and_release_drift(self):
        self.fixture()
        extra = self.ep/'checks/options.json'
        extra.parent.mkdir(exist_ok=True)
        extra.write_text('[]')
        (self.ep/'blocking.py').write_text('def inputs(): return ["episodes/part18/checks/options.json"]\n')
        (self.ep/'mix.py').write_text('GAIN = 6  # the short test tone otherwise encodes at -21.1 LUFS\ndef design(session): pass\n')
        (self.ep/'gates.py').write_text('import play\nplay.data()\nassert play.N==1500\n')
        done = self.run_cli('build',18,'prep','--wait',30)
        self.assertEqual(done.returncode,0,done.stdout)
        receipt = read(self.ep/'direction.json')
        self.assertEqual(set(receipt['saved']),set(receipt['inputs']))
        self.assertTrue({str(self.wav.relative_to(self.project)), 'episodes/part18/checks/night/options.json',
                         'episodes/part18/checks/options.json','episodes/part18/take-decisions.json',
                         'episodes/part18/voices.json'}<=set(receipt['saved']))
        for name in receipt['saved']:
            copy = self.ep/'checks/direction-inputs'/receipt['inputs'][name]
            self.assertEqual(copy.read_bytes(), (self.project/name).read_bytes())
            self.assertFalse(copy.samefile(self.project/name))
        movie = self.ep/'candidate.mp4'
        movie.write_bytes(b'candidate')
        sha = hashlib.sha256(movie.read_bytes()).hexdigest()
        (self.ep/'candidate.sha256').write_text(f'{sha}  episodes/part18/candidate.mp4\n')
        stamp = read(self.ep/'prepared.json')
        report = self.ep/'checks/render.json'
        record = dict(movie=sha, direction=stamp['direction'], audio=stamp['mix'])
        report.write_text(json.dumps(record))
        def stale():
            _, data = self.run_json('release',18,'--preflight')
            return any(item['key']=='direction-stale' for item in data['preflight']['findings'])
        self.assertTrue(stale())
        record['pipeline'] = dict(renderer='engine/movie.py@1', meshWorkers=3, readbacks=3,
                                  encodedFrames=1500, encoderThread=True, workerFallback=None)
        report.write_text(json.dumps(record))
        for field, value in [('meshWorkers', 0), ('encodedFrames', 1499), ('readbacks', 0),
                             ('workerFallback', 'early GL'), ('encoderThread', False), ('renderer', 'old')]:
            report.write_text(json.dumps(dict(record, pipeline=dict(record['pipeline'], **{field:value}))))
            self.assertTrue(stale(), field)
            result = subprocess.run(['sh','episodes/part18/run','episodes/part18/prepare.py','candidate'], cwd=self.project,
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('pipeline evidence', result.stderr)
        report.write_text(json.dumps(record))
        self.assertFalse(stale())
        for path in [extra, self.ep/'cues.json', self.ep/'audio/mix.wav', self.ep/'audio/foley.wav', copy]:
            raw = path.read_bytes()
            path.write_bytes(raw+b' ')
            self.assertTrue(stale(), path)
            attempt = self.run_cli('verify',18,'--changed','--wait',20)
            self.assertNotEqual(attempt.returncode,0,attempt.stdout)
            self.assertIn('direction-ready', attempt.stdout)
            path.write_bytes(raw)
        self.assertFalse(stale())

    def test_reject_links_and_approved(self):
        (self.ep/'checks').symlink_to(self.tmp)
        self.assertEqual(self.run_cli('direct',18,'compile').returncode,3)
        (self.ep/'checks').unlink()
        release = self.ep/'checks/release'
        release.mkdir(parents=True)
        (release/'approval.json').write_text('{}')
        self.assertEqual(self.run_cli('direct',18,'compile').returncode,3)
        (self.project/'films/part18.mp4').touch()
        self.assertEqual(self.run_cli('direct',18,'preview','a').returncode,3)

    def test_preserved_legacy_entry_cannot_silently_drive_a_scene(self):
        self.fixture()
        player = self.ep/'play.py'
        legacy = 'def data(): pass\n'
        player.write_text(legacy)
        self.assertEqual(self.run_cli('fork',18,'--from',17).returncode,3)
        self.assertEqual(player.read_text(),legacy)
        for args in [('build',18,'prep'), ('direct',18,'preview','try'), ('verify',18)]:
            proc = self.run_cli(*args)
            self.assertEqual(proc.returncode,3,proc.stdout)
            self.assertIn('play.py',proc.stdout)
        self.assertFalse((self.ep/'checks/cli').exists())

    def test_replacement_take_and_job_result(self):
        self.fixture()
        command = ('direct',18,'compile')
        proc, job = self.run_json(*command,'--detach')
        self.assertEqual(proc.returncode,0,proc.stdout)
        self.assertIn('running',job['summary'][0])
        self.assertIn('corner direct 18 compile',job['next'])
        proc, done = self.run_json(*command)
        self.assertEqual(proc.returncode,0,proc.stdout)
        self.assertEqual(job['log'],done['log'])
        receipt = Path(done['artifacts']['compile'])
        original = receipt.read_bytes()
        prev = read(self.ep/'performance.json')[0]
        self.assertEqual(prev['take'], 'a')
        with wave.open(str(self.wav), 'rb') as stream:
            audio = stream.readframes(stream.getnframes())
        other = self.project/sound.takepath('javert','One.','b')
        with wave.open(str(other), 'wb') as stream:
            stream.setparams((1,2,48000,0,'NONE',''))
            stream.writeframes(audio * 2)
        spec = read(self.ep/'voices.json')
        spec['lines']['one']['pick'] = 1
        (self.ep/'voices.json').write_text(json.dumps(spec))
        self.assertEqual(self.run_cli(*command).returncode, 1)
        self.lock()
        proc, info = self.run_json(*command)
        self.assertEqual(proc.returncode,0,proc.stdout)
        self.assertNotEqual(receipt.read_bytes(),original)
        self.assertEqual(read(receipt)['beats']['try']['peak'],19)
        prev.update(take='b',path=str(other.relative_to(self.project)),sha256=sound.digest(other),
                    samples=15488,endSample=15988,end=10)
        self.assertEqual(read(self.ep/'performance.json'),[prev])
        self.assertEqual(read(self.ep/'shots.json')['frames'],1504)
        self.assertEqual((self.ep/'candidate.srt').read_text(), '1\n00:00:00,000 --> 00:00:00,800\nOne.\n')

    def test_new_episode_has_both_checks_and_waits_for_its_brief(self):
        proc, data = self.run_json('prompt','iterate',18,'--notes','look')
        self.assertEqual(proc.returncode,0,proc.stdout)
        self.assertIn('episodes/part18',data['prompt'])
        self.assertIn('SHA-256',data['prompt'])
        proc, data = self.run_json('prompt','produce',18)
        self.assertEqual(proc.returncode,3,proc.stdout)
        self.assertIn('restore episodes/part18/PROMPT.md',data['errors'][0])
        proc, plan = self.run_json('verify',18,'--dry-run')
        self.assertEqual(proc.returncode,0,proc.stdout)
        names = {s['name'] for s in plan['plan']}
        self.assertTrue({'video-normal','video-deep','direction-ready','review-direction-verify',
                         'review-direction-candidate','engine-check','preflight'} <= names)
        self.assertFalse((self.ep/'checks').exists())

    def test_movie_dispatch_bypasses_even_a_misleading_episode_renderer(self):
        table = self.ep/'table_render.py'
        self.assertIn('from render_cut import main', table.read_text())
        self.assertNotIn('episodes/part18/table_render.py', (self.ep/'build.sh').read_text())
        self.assertIn('batch_type', (self.ep/'play.py').read_text())
        old = '# directed movie.encode(play,\nraise SystemExit("legacy renderer ran")\n'
        table.write_text(old)
        self.assertEqual(self.run_cli('fork',18,'--from',17).returncode, 3)
        self.assertEqual(table.read_text(), old)
        for args in [('build',18,'candidate'), ('build',18,'workprint'), ('build',18,'look'),
                     ('build',18,'beat','answer'), ('direct',18,'preview','answer')]:
            proc = self.run_cli(*args,'--dry-run')
            self.assertEqual(proc.returncode, 0, proc.stdout)
            self.assertIn('sh episodes/part18/run engine/render_cut.py', proc.stdout)
            self.assertNotIn('episodes/part18/table_render.py', proc.stdout)
        self.assertFalse((self.ep/'checks').exists())

    def test_wiring_does_not_depend_on_cue_markers_or_comments(self):
        (self.ep/'cues.json').unlink()
        for name in ('play.py', 'run', 'prepare.py'):
            path = self.ep/name
            raw = path.read_bytes()
            path.write_text('# directed def prepare( movie.encode(\n')
            proc = self.run_cli('build',18,'candidate','--dry-run')
            self.assertEqual(proc.returncode, 3, proc.stdout)
            self.assertIn(name, proc.stdout)
            path.write_bytes(raw)
        self.assertFalse((self.ep/'checks').exists())

    def test_candidate_cannot_collect_a_different_render_job(self):
        import fcntl
        folder = self.tmp/'locks'
        folder.mkdir(exist_ok=True)
        old = dict(status='running', episode=18, kind='build', mode='candidate', cwd=str(self.project),
                   command=['bash','episodes/part18/build.sh','candidate'])
        record = folder/'part18.job.json'
        record.write_text(json.dumps(old))
        with (folder/'part18.lock').open('w') as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            proc = self.run_cli('build',18,'candidate','--detach')
            self.assertEqual(proc.returncode,3,proc.stdout)
            self.assertIn('different job',proc.stdout)
        record.write_text(json.dumps(dict(old, status='done', exit_code=0, reported=False)))
        proc = self.run_cli('build',18,'candidate','--wait',20)
        self.assertEqual(proc.returncode,1,proc.stdout)
        self.assertEqual(read(record)['command'], ['sh','episodes/part18/run','engine/render_cut.py','candidate'])
        self.assertFalse((self.ep/'candidate.sha256').exists())

    def test_next_fork_preserves_wiring_without_duplicating_or_inheriting_story(self):
        self.fixture()
        (self.ep/'blocking.py').write_text('OLD_STORY = True\n')
        self.ep.rename(self.tmp/'archive/corner/part18')
        prior(self.project,18)
        self.ep=self.project/'episodes/part19'
        proc = self.run_cli('fork',19)
        self.assertEqual(proc.returncode,0,proc.stdout)
        self.assertEqual(read(self.ep/'cues.json')['actions'],[])
        self.assertNotIn('OLD_STORY',(self.ep/'blocking.py').read_text())
        self.assertEqual((self.ep/'build.sh').read_text().count('# Directed scene v1'),1)
        self.assertIn('films/part19.mp4',(self.ep/'build.sh').read_text())
        self.assertIn('from render_cut import main', (self.ep/'table_render.py').read_text())
        self.assertIn('exec sh episodes/part19/run engine/render_cut.py', (self.ep/'build.sh').read_text())
        self.assertEqual((self.ep/'release.toml').read_text().count('name = "direction-verify"'),1)
        self.assertFalse((self.ep/'approved.json').exists())
