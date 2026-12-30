"""From a filled-in plan to review movies: checks, pages for the agents, interruptions, retries and the report."""
import json
import os
import re
import signal
import subprocess
import sys
import time
import tomllib
import unittest
from datetime import timedelta
from pathlib import Path

from world import REPO, TOOL, World, busy, told

import batch as plans
import describe
import records
import runner
import summary
from store import Problem, is_locked, read_json, sha256

GOOD = '''[part54]
lane = "proven"
builds_on = [5]
family = "contest"
place = "occasion"
direction = "A polite charity auction where Marv keeps bidding against himself because he cannot stand the idea of losing to anybody."
wish = "Marv wears a bow tie."
test = "early-goon"
side = "yes"
why = "Contests did well, 71% stayed."

[part55]
lane = "variation"
builds_on = [6]
family = "code or cover"
place = "public place"
direction = "Undercover as a librarian, Gus has to whisper a warning while the whole reading room listens and takes notes."
wish = ""
test = ""
side = ""
why = ""
'''


class Case(unittest.TestCase):
    def setUp(self):
        self.world = World()
        self.addCleanup(self.world.close)
        self.place = self.world.place()
        for n in (5, 6):
            at = self.world.now - timedelta(days=4, hours=n)
            self.world.film(n, f'Film {n}', f'word{n:03d} story', 50.0 + n, at - timedelta(hours=8), premise=f'The word{n:03d} thing happens at the bakery.')
            self.world.post(n, at, f'word{n:03d} video', 50.0 + n)
        self.world.capture(self.world.now - timedelta(hours=2))

    def cli(self, *args):
        return subprocess.run([sys.executable, '-B', str(TOOL / 'cli.py'), *args], capture_output=True, text=True, env=dict(os.environ), timeout=60)

    def ready(self, parts='54-55', text=GOOD, lanes='1/1/0'):
        plans.prepare(self.place, plans.parse(parts), lanes)
        name = plans.name_of(plans.parse(parts))
        (plans.home(self.place, name) / plans.PLAN).write_text(text)
        return plans.check(self.place, name)

    def finish(self, name='54-55', seconds=30):
        end = time.time() + seconds
        while time.time() < end:
            if not runner.running(self.place, name) and plans.load(self.place, name)['state'] != 'started':
                return plans.load(self.place, name)
            time.sleep(0.05)
        self.fail((plans.home(self.place, name) / 'log.txt').read_text() + (plans.home(self.place, name) / 'runner.txt').read_text())


class Planning(Case):
    def test_numbers_are_read_the_way_people_write_them(self):
        for text, parts in (('54-58', [54, 55, 56, 57, 58]), ('54 to 56', [54, 55, 56]), ('54 through 55', [54, 55]), ('54, 55 and 57', [54, 55, 57]), ('60', [60])):
            self.assertEqual(plans.parse(text), parts)
        self.assertEqual(plans.name_of([54, 55, 57]), '54-55+57')
        self.assertEqual(plans.parse(plans.name_of([54, 55, 57])), [54, 55, 57])
        for text in ('', 'all', '58-54'):
            with self.assertRaises(Problem):
                plans.parse(text)

    def test_the_mix_evens_out_over_twenty_episodes(self):
        mix, saved, seen = dict(proven=70, variation=20, experiment=10), {}, []
        for batch in range(4):
            chosen = plans.lanes(saved, 5, mix)
            seen += chosen
            saved.update({batch * 5 + i: dict(intended=dict(lane=lane)) for i, lane in enumerate(chosen)})
        self.assertEqual({x: seen.count(x) for x in mix}, dict(proven=14, variation=4, experiment=2))
        self.assertEqual(plans.lanes({}, 5, mix), ['proven'] * 3 + ['variation', 'experiment'])

    def test_a_good_plan_is_written_down_before_anything_is_made(self):
        self.ready()
        meant = records.load(self.place, 54)['intended']
        self.assertEqual((meant['lane'], meant['test']['question'], meant['test']['condition']), ('proven', 'early-goon', 'goon_first <= 10'))
        self.assertEqual(self.world.calls(), [])
        self.assertFalse((self.world.root / 'corner/scripts/part54.md').exists())

    def test_the_agents_page_has_the_guidance_and_no_numbers(self):
        batch = self.ready()
        page = Path(batch['episodes']['54']['page']).read_text()
        for text in ('charity auction', 'Marv wears a bow tie.', 'Goon or gooning is said within the first 10 seconds.', 'The word005 thing happens at the bakery.', 'Undercover as a librarian', 'WRITING.md'):
            self.assertIn(text, page)
        self.assertIsNone(re.search(r'%|\bviews\b|stayed|YouTube|TikTok|Instagram|71', page))

    def test_bad_plans_are_refused_with_reasons(self):
        plans.prepare(self.place, [54, 55], '1/1/0')
        path = plans.home(self.place, '54-55') / plans.PLAN
        for old, new, why in (
                ('A polite charity auction', 'A film that gets 80% retention at a polite charity auction', 'not how films performed'),
                ('family = "contest"', 'family = "musical"', 'is not one of'),
                ('test = "early-goon"', 'test = "early-bird"', 'is unknown'),
                ('test = "early-goon"\nside = "yes"', 'test = "clear-early"\nside = "no"', 'against a rule of the owner'),
                ('test = "early-goon"', 'test = "rhyme-last"', 'never put to a test'),
                ('builds_on = [5]', 'builds_on = [999]', 'has no record'),
                ('lane = "variation"', 'lane = "experiment"', 'The lanes of this batch are'),
                ('A polite charity auction where Marv keeps bidding against himself because he cannot stand the idea of losing to anybody.', 'Something funny.', 'has 2 words'),
                ('A polite charity auction where Marv keeps bidding against himself because he cannot stand the idea of losing to anybody.',
                 'The word005 thing happens at the bakery again, and the word005 thing happens at the bakery once more.', 'retells Part 5')):
            path.write_text(GOOD.replace(old, new))
            with self.subTest(why), self.assertRaises(Problem) as got:
                plans.check(self.place, '54-55')
            self.assertIn(why, str(got.exception))
        self.assertIsNone(records.load(self.place, 54))

    def test_one_batch_does_not_tell_one_story_five_times(self):
        block = ('[part{n}]\nlane = "proven"\nbuilds_on = [5]\nfamily = "contest"\nplace = "home"\n'
                 'direction = "A long quiet evening number{n} with topic{n} and object{n} and person{n} that nobody planned for at all."\n\n')
        plans.prepare(self.place, plans.parse('54-58'), '5/0/0')
        (plans.home(self.place, '54-58') / plans.PLAN).write_text(''.join(block.format(n=n) for n in range(54, 59)))
        with self.assertRaises(Problem) as got:
            plans.check(self.place, '54-58')
        self.assertIn('share the story type "contest"', str(got.exception))
        self.assertIn('share the place "home"', str(got.exception))
        self.assertIn('all build on Part 5', str(got.exception))

    def test_taken_numbers_and_overlapping_batches_are_refused(self):
        with self.assertRaises(Problem) as got:
            plans.prepare(self.place, [5, 54])
        self.assertIn('Part 5 is not free', str(got.exception))
        self.ready()
        with self.assertRaises(Problem) as got:
            plans.prepare(self.place, [55, 56])
        self.assertIn('already belong', str(got.exception).replace('Part 55 already belong', 'already belong'))

    def test_a_dropped_batch_frees_its_numbers(self):
        self.ready()
        self.assertIn('Free for a new plan: Parts 54 and 55.', self.cli('drop', '54-55').stdout)
        self.assertEqual((records.load(self.place, 54), plans.load(self.place, '54-55')), (None, None))
        self.assertEqual(len(list((self.place.learning / 'batches').glob('54-55.dropped-*/plan.toml'))), 1)
        batch, _ = plans.prepare(self.place, [55, 56], '1/1/0')
        self.assertEqual(batch['state'], 'planning')
        self.assertEqual([b['name'] for b in plans.everything(self.place)], ['55-56'])

    def test_dropping_says_what_is_really_free(self):
        self.ready()
        (self.world.root / 'corner/scripts/part54.md').write_text('# A script\n')
        slot = self.world.root / 'corner/episodes/part55'
        slot.mkdir()
        for name in ('PROMPT.md', 'EPISODE.md'):
            (slot / name).write_text('half finished')
        shown = self.cli('drop', '54-55').stdout
        self.assertIn('A script or brief is already there: Part 54.', shown)
        self.assertIn('Production had begun: Part 55.', shown)
        self.assertNotIn('Free for a new plan', shown)

    def test_preparing_again_keeps_the_plan_and_renews_the_brief(self):
        plans.prepare(self.place, [54, 55], '1/1/0')
        path = plans.home(self.place, '54-55') / plans.PLAN
        path.write_text(GOOD)
        first = plans.load(self.place, '54-55')['brief']
        later = self.world.place(self.world.now + timedelta(days=1))
        plans.prepare(later, [54, 55], '1/1/0')
        self.assertEqual(path.read_text(), GOOD)
        self.assertNotEqual(plans.load(self.place, '54-55')['brief'], first)

    def test_a_script_of_the_owner_is_kept_and_only_made(self):
        script = self.world.root / 'corner/scripts/part54.md'
        script.write_text('# The owner wrote this\n')
        plans.prepare(self.place, [54, 55], '0/1/0')
        text = (plans.home(self.place, '54-55') / plans.PLAN).read_text()
        self.assertEqual(tomllib.loads(text)['part54']['lane'], 'owner')
        (plans.home(self.place, '54-55') / plans.PLAN).write_text('[part54]\nlane = "owner"\n\n' + GOOD[GOOD.index('[part55]'):])
        plans.check(self.place, '54-55')
        runner.start(self.place, '54-55')
        self.finish()
        self.assertEqual(script.read_text(), '# The owner wrote this\n')
        self.assertEqual([c['part'] for c in self.world.calls('write')], [55])


class Making(Case):
    def test_a_batch_runs_from_plan_to_report_and_the_guidance_reaches_the_agents(self):
        self.ready()
        runner.start(self.place, '54-55')
        batch = self.finish()
        self.assertEqual(batch['state'], 'finished')
        self.assertEqual({(c['kind'], c['part']) for c in self.world.calls()}, {(k, n) for k in ('write', 'plan', 'make', 'describe') for n in (54, 55)})
        self.assertEqual(len(self.world.calls()), 8)
        page = batch['episodes']['54']['page']
        write, plan, make = (next(c for c in self.world.calls(k) if c['part'] == 54) for k in ('write', 'plan', 'make'))
        self.assertTrue(write['text'].endswith(f'Its direction is in {page}.') and plan['text'].endswith(f'Its direction is in {page}.'))
        self.assertNotIn(page, make['text'])
        self.assertEqual((write['clean'], write['args'][1:5]), ('1', ['--provider', 'claude-acp', '--model', 'fable']))
        self.assertTrue(make['text'].startswith('Make The Corner Part 54 '))
        self.assertIn('Goon or gooning is said within the first 10 seconds.', (self.world.root / 'corner/scripts/part54.md').read_text())
        self.assertIn('Fixed: Goon or gooning is said within the first 10 seconds.', (self.world.root / 'corner/episodes/part54/PROMPT.md').read_text())
        text = summary.build(self.place, '54-55')
        for piece in ('2 of 2 review movies are ready', 'episodes/part54/candidate.mp4', batch['episodes']['54']['finished']['sha256'], 'the finished film does it', 'I approve Part N for release'):
            self.assertIn(piece, text)
        self.assertFalse(any((self.world.root / 'corner/films').glob('part5[45].*')), 'nothing may be released')

    def test_the_report_tells_the_owner_what_only_they_can_decide(self):
        self.ready(text=GOOD.replace('test = ""\nside = ""', 'test = "early-goon"\nside = "no"'))
        runner.start(self.place, '54-55')
        self.finish()
        path = plans.home(self.place, '54-55') / 'findings.json'
        found = read_json(path)
        found['questions']['gunshot'].update(strength='hint', side='no', platforms=[dict(
            platform='tiktok', label='watched the full video', unit='%', grade='likely', luck=0.01, won=1, pairs=10, days=2, yes_median=15.2, no_median=18.1, yes=[1], no=[2])])
        path.write_text(json.dumps(found))
        text = summary.build(self.place, '54-55')
        self.assertIn('Parts 54 and 55 try out both sides of one question', text)
        self.assertIn('## What only you can decide', text)
        self.assertIn('Films without a gunshot did better. TikTok, watched the full video: 18.1% against 15.2%, won 9 of 10', text)

    def test_what_was_planned_and_what_was_delivered_stay_apart(self):
        self.world.fake(late=[54])
        self.ready()
        runner.start(self.place, '54-55')
        self.finish()
        record = records.load(self.place, 54)
        self.assertEqual((record['intended']['family'], record['described']['family']), ('contest', 'called out'))
        self.assertGreater(record['measured']['goon_first'], 10)
        text = summary.build(self.place, '54-55')
        self.assertIn('does something else, so it does not count as a test', text)
        self.assertIn('called out instead of contest', text)

    def test_no_more_chats_at_once_than_allowed(self):
        self.assertEqual(self.side_by_side(), 2)

    def test_a_whole_batch_is_made_side_by_side(self):
        path = self.world.root / 'settings.toml'
        path.write_text(path.read_text().replace('films_at_once = 2', 'films_at_once = 5'))
        self.side_by_side()
        for kind in ('write', 'plan', 'make'):
            calls = self.world.calls(kind)
            self.assertLess(max(c['began'] for c in calls), min(c['ended'] for c in calls), kind)

    def side_by_side(self):
        """Make four episodes and count the most chats that were at work in the same moment."""
        self.world.fake(seconds=1.2)
        block = GOOD[GOOD.index('[part55]'):]
        kinds = ('contest', 'romance', 'small job', 'enemy loses')
        places = ('home', 'street', 'agency', 'coupe')
        words = ('zebra crossing lollipop warden refuses payment', 'submarine captain knits scarves nightly', 'violin teacher demands silence forever', 'beekeeper loses favourite queen downtown')
        text = ''.join(re.sub(r'direction = ".*"', f'direction = "{w} while something completely unlike anything else goes on around {w.split()[0]} people."', block.replace('part55', f'part{54 + i}')
                              .replace('code or cover', k).replace('public place', p).replace('[6]', f'[{5 + i % 2}]')) + '\n' for i, (k, p, w) in enumerate(zip(kinds, places, words)))
        self.ready('54-57', text, '0/4/0')
        runner.start(self.place, '54-57')
        self.finish('54-57')
        calls = self.world.calls()
        return max(sum(o['began'] <= c['began'] < o['ended'] for o in calls) for c in calls)

    def test_the_brief_stays_the_same_once_the_batch_has_started(self):
        batch = self.ready()
        runner.start(self.place, '54-55')
        self.finish()
        home = plans.home(self.place, '54-55')
        before = {p.name: p.read_text() for p in home.glob('*.md') if p.name != summary.FILE}
        self.world.capture(self.world.now - timedelta(minutes=5), part5=dict(stayed=99.0, views=90000))
        again, new = plans.prepare(self.place, [54, 55])
        self.assertIsNone(new)
        self.assertEqual(before, {p.name: p.read_text() for p in home.glob('*.md') if p.name != summary.FILE})
        self.assertEqual(again['brief'], batch['brief'])
        with self.assertRaises(Problem):
            plans.check(self.place, '54-55')

    def test_running_it_again_makes_nothing_twice(self):
        self.ready()
        runner.start(self.place, '54-55')
        self.finish()
        for _ in range(2):
            runner.start(self.place, '54-55')
            time.sleep(0.2)
        self.assertEqual(len(self.world.calls()), 8)

    @unittest.skipIf(os.geteuid(), 'only root can give files away')
    def test_every_new_file_goes_to_the_owner_of_the_workspace(self):
        os.chown(self.world.root, 1000, 1000)
        self.ready()
        runner.start(self.place, '54-55')
        self.finish()
        home = plans.home(self.place, '54-55')
        for path in (self.world.root / 'corner/scripts/part54.md', self.world.root / 'test/hands_off/part54/log.txt', home, *home.iterdir()):
            self.assertEqual(path.stat().st_uid, 1000, path)

    def test_a_changed_page_is_noticed_before_the_start(self):
        batch = self.ready()
        with open(batch['episodes']['54']['page'], 'a') as f:
            f.write('something else')
        with self.assertRaises(Problem):
            runner.start(self.place, '54-55')

    def test_nothing_starts_while_corner_is_not_ready(self):
        self.ready()
        (self.world.root / 'doctor.json').write_text(json.dumps(dict(ok=False, capabilities=[dict(name='voices', ok=False, detail='pocket-tts is gone')])))
        with self.assertRaises(Problem) as got:
            runner.start(self.place, '54-55')
        self.assertIn('pocket-tts is gone', str(got.exception))
        self.assertEqual(self.world.calls(), [])

    def test_changed_guides_are_reported(self):
        self.ready()
        runner.start(self.place, '54-55')
        (self.world.root / 'corner/WRITING.md').write_text('# New rules\n')
        self.finish()
        self.assertIn('corner/WRITING.md was changed while the batch was running', summary.build(self.place, '54-55'))

    def test_guides_changed_after_the_end_are_not_reported(self):
        self.ready()
        runner.start(self.place, '54-55')
        self.finish()
        (self.world.root / 'corner/WRITING.md').write_text('# New rules\n')
        self.assertNotIn('was changed while', summary.build(self.place, '54-55'))


class Looking(Case):
    def make(self, **rules):
        self.world.fake(**rules)
        self.ready()
        runner.start(self.place, '54-55')
        return self.finish(), summary.build(self.place, '54-55')

    def test_a_broken_film_is_repaired_before_the_owner_hears_of_it(self):
        batch, text = self.make(broken={'54': 1})
        repair, = self.world.calls('continue')
        self.assertEqual((repair['part'], self.world.looks(54), self.world.looks(55)), (54, [0, 1], [0]))
        self.assertTrue(repair['text'].startswith('Continue The Corner Part 54 with the notes below.'))
        self.assertIn('Gus, right sleeve: it ends in a hollow ring.', repair['text'])
        self.assertNotIn('RESULT', repair['text'])
        movie = self.world.root / 'corner/episodes/part54/candidate.mp4'
        self.assertEqual(batch['episodes']['54']['finished']['sha256'], sha256(movie))
        self.assertLess(repair['ended'], movie.stat().st_mtime + 1)
        self.assertEqual(text.count('* A fresh viewer found none.'), 2)

    def test_two_repairs_are_enough_and_the_report_says_what_is_left(self):
        batch, text = self.make(broken={'54': 9})
        self.assertEqual((len(self.world.calls('continue')), self.world.looks(54)), (2, [0, 1, 2]))
        self.assertTrue(batch['episodes']['54']['finished'])
        self.assertIn('* Still broken at 0:03.', text)

    def test_a_repair_needs_to_know_what_is_broken(self):
        batch, text = self.make(broken={'54': 1}, wordless=True)
        self.assertEqual((self.world.calls('continue'), self.world.looks(54)), ([], [0]))
        self.assertTrue(batch['episodes']['54']['finished'])
        self.assertIn('* Still broken at 0:03.', text)

    def test_a_film_nobody_could_look_at_is_reported_as_such(self):
        batch, text = self.make(blind=True)
        self.assertEqual((self.world.calls('continue'), text.count('* Nobody could check this version.')), ([], 2))

    def test_a_restart_does_not_skip_the_look(self):
        self.world.fake(look_seconds=1.5)
        self.ready()
        runner.start(self.place, '54-55')
        while not (self.world.looks(54) and self.world.looks(55)):
            time.sleep(0.02)
        runner.stop(self.place, '54-55', now=True)
        while runner.running(self.place, '54-55'):
            time.sleep(0.02)
        self.assertFalse(any(m.get('finished') for m in plans.load(self.place, '54-55')['episodes'].values()))
        self.world.fake(broken={'55': 1})
        runner.start(self.place, '54-55')
        self.assertTrue(all(m['finished'] for m in self.finish()['episodes'].values()))
        self.assertEqual((len(self.world.calls('make')), self.world.looks(54), self.world.looks(55)), (2, [0, 0], [0, 0, 1]))


class Trouble(Case):
    def test_a_failed_step_is_tried_again(self):
        self.world.fake(fail={'make 54': 1, 'write 55': 1})
        self.ready()
        runner.start(self.place, '54-55')
        batch = self.finish()
        self.assertTrue(all(m.get('finished') for m in batch['episodes'].values()))
        self.assertEqual(len(self.world.calls('make')), 3)
        self.assertIn('Production already started', [c for c in self.world.calls('make') if c['part'] == 54][1]['text'])
        self.assertIn('making the film took more than one try', summary.build(self.place, '54-55'))

    def test_one_hopeless_episode_does_not_hold_up_the_others(self):
        self.world.fake(fail={'plan 54': 9})
        self.ready()
        runner.start(self.place, '54-55')
        batch = self.finish()
        self.assertIn('failed 2 times', batch['episodes']['54']['stopped'])
        self.assertTrue(batch['episodes']['55']['finished'])
        self.assertEqual(self.cli('status', '54-55').returncode, 1)
        self.assertIn('1 of 2 review movies are ready', summary.build(self.place, '54-55'))
        self.world.fake()
        runner.start(self.place, '54-55')
        self.assertTrue(all(m.get('finished') for m in self.finish()['episodes'].values()))
        self.assertEqual(len([c for c in self.world.calls('write') if c['part'] == 54]), 1)

    def test_a_service_that_does_not_answer_costs_a_pause_and_not_a_try(self):
        path = self.world.root / 'settings.toml'
        path.write_text(path.read_text().replace('quick_seconds = 0', 'quick_seconds = 60'))
        self.world.fake(fail={'write 54': 4})
        self.ready()
        runner.start(self.place, '54-55')
        batch = self.finish()
        self.assertTrue(batch['episodes']['54']['finished'])
        self.assertEqual(sum(bool(t.get('quick')) for t in batch['episodes']['54']['tries']), 4)
        self.assertIn('ended after', (plans.home(self.place, '54-55') / 'log.txt').read_text())

    def test_a_crash_in_the_middle_loses_and_repeats_nothing(self):
        self.world.fake(seconds=0.8)
        self.ready()
        lock = plans.home(self.place, '54-55') / runner.LOCK
        for wanted in ('write', 'plan', 'make'):
            runner.start(self.place, '54-55')
            end = time.time() + 20
            while time.time() < end and not any(j['step'] == {'make': 'build'}.get(wanted, wanted) for j in plans.load(self.place, '54-55').get('now', {}).values()):
                time.sleep(0.02)
            for pid in self.workers():
                os.kill(pid, signal.SIGKILL)
            while is_locked(lock):
                time.sleep(0.02)
            self.assertEqual(runner.standing(self.place, '54-55')[1], 'interrupted')
        runner.start(self.place, '54-55')
        batch = self.finish()
        self.assertEqual(batch['state'], 'finished')
        made = [(c['kind'], c['part']) for c in self.world.calls() if c['kind'] != 'describe']
        self.assertEqual(sorted(made), sorted({(k, n) for k in ('write', 'plan', 'make') for n in (54, 55)}))

    def workers(self):
        return [pid for pid, words in busy(self.world.root).items() if {'work', '54-55'} <= set(words)]

    def test_stopping_by_hand_ends_the_chats_and_keeps_what_is_done(self):
        self.world.fake(seconds=0.6)
        self.ready()
        runner.start(self.place, '54-55')
        while not self.world.calls('write'):
            time.sleep(0.02)
        runner.stop(self.place, '54-55', now=True)
        end = time.time() + 25
        while runner.running(self.place, '54-55') and time.time() < end:
            time.sleep(0.02)
        self.assertEqual(runner.standing(self.place, '54-55')[1], 'interrupted')
        self.assertTrue((self.world.root / 'corner/scripts/part54.md').exists())
        self.world.fake()
        runner.start(self.place, '54-55')
        self.finish()
        self.assertEqual(len([c for c in self.world.calls('write') if c['part'] == 54]), 1)

    def test_asking_to_go_on_takes_a_stop_back(self):
        self.world.fake(seconds=0.5)
        self.ready()
        runner.start(self.place, '54-55')
        with self.assertRaises(Problem):
            runner.drop(self.place, '54-55')
        runner.stop(self.place, '54-55')
        self.assertTrue(runner.start(self.place, '54-55')[1])
        self.assertEqual(self.finish()['state'], 'finished')
        self.assertEqual(runner.drop(self.place, '54-55'), {})
        self.assertEqual(records.load(self.place, 54)['intended']['lane'], 'proven')

    def test_stopping_reaches_programs_that_moved_away(self):
        def alive(pid):
            try:
                return Path(f'/proc/{pid}/stat').read_text().rpartition(')')[2].split()[0] != 'Z'
            except OSError:
                return False
        work = subprocess.Popen(['bash', '-c', 'setsid sleep 60 & sleep 60'], start_new_session=True)
        end = time.time() + 5
        while len(found := runner.family(work.pid)) < 3 and time.time() < end:
            time.sleep(0.02)
        runner.end(dict(work=work))
        while any(alive(p) for p in found) and time.time() < end:
            time.sleep(0.02)
        self.assertEqual((len(found), [p for p in found if alive(p)]), (3, []))

    def test_a_film_that_somebody_revises_afterwards_is_left_alone(self):
        self.ready()
        runner.start(self.place, '54-55')
        self.finish()
        sidecar = self.world.root / 'corner/episodes/part54/candidate.sha256'
        sidecar.write_text('b' * 64 + '  candidate.mp4\n')
        runner.start(self.place, '54-55')
        self.assertEqual(len(self.world.calls('make')), 2)
        text = summary.build(self.place, '54-55')
        self.assertIn('It was changed after this batch finished it.', text)
        self.assertIn('b' * 64, text)
        self.assertEqual(records.refresh(self.place)['undescribed'], [54])


class Describing(Case):
    def test_a_wrong_form_gets_one_chance_to_be_corrected(self):
        self.world.fake(sloppy=True)
        self.ready()
        runner.start(self.place, '54-55')
        self.finish()
        calls = [c for c in self.world.calls('describe') if c['part'] == 54]
        self.assertEqual(len(calls), 2)
        self.assertIn('"family" is "something new"', calls[1]['text'])
        self.assertEqual(calls[0]['clean'], '1')
        self.assertEqual(records.state(records.load(self.place, 54)), 'current')
        self.assertFalse(calls[0]['text'].startswith('Make'))

    def test_a_chat_that_leaves_nothing_is_reported(self):
        self.ready()
        runner.start(self.place, '54-55')
        self.finish()
        record = records.load(self.place, 55)
        record['described'] = None
        records.save(self.place, record)
        self.world.fake(fail={'describe 55': 99})
        done, failed = describe.several(self.place, [54, 55])
        self.assertEqual(done, [54])
        self.assertIn('left nothing usable', failed[55])


class Commands(Case):
    def test_the_words_an_agent_needs_come_out_of_every_step(self):
        first = self.cli('prepare', '54', 'to', '55')
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn('# Brief for the next batch', first.stdout)
        self.assertIn('NEXT: fill in', first.stdout)
        self.assertIn('5 Men argue (called out, agency)', self.cli('stories').stdout)
        refused = self.cli('check', '54-55')
        self.assertEqual(refused.returncode, 1)
        self.assertIn('the direction has 0 words', refused.stderr)
        lanes = plans.load(self.place, '54-55')['lanes']
        text = GOOD.replace('lane = "variation"', f'lane = "{[x for x in lanes if x != "proven"][0] if set(lanes) != {"proven"} else "proven"}"')
        (plans.home(self.place, '54-55') / plans.PLAN).write_text(text)
        self.assertIn(f'NEXT: {TOOL}/showrunner run 54-55', self.cli('check', '54-55').stdout)
        self.assertIn('works in the background', self.cli('run', '54-55').stdout)
        while (seen := self.cli('watch', '54-55', '--minutes', '0.1')).returncode == 5:
            self.assertIn(f'NEXT: {TOOL}/showrunner watch 54-55', seen.stdout)
        self.assertEqual(seen.returncode, 0, seen.stdout)
        self.assertIn(f'NEXT: {TOOL}/showrunner report 54-55', seen.stdout)
        self.assertIn('2 of 2 review movies are ready', self.cli('report', '54-55').stdout)
        self.assertIn('54-55: finished', self.cli('status').stdout)
        self.assertIn('has nothing left to do', self.cli('run', '54-55').stdout)

    def test_old_numbers_lead_to_a_request_and_never_to_the_desktop(self):
        for path in (self.world.root / 'realkevbase_analytics/snapshots').rglob('status.json'):
            path.write_text(path.read_text().replace(f'{self.world.now:%Y-%m-%d}', '2027-01-02'))
        shown = self.cli('refresh')
        self.assertEqual(shown.returncode, 5)
        self.assertIn('Please run reel-analytics', shown.stdout)
        self.assertEqual(self.cli('refresh', '--collect').returncode, 1)

    def test_the_documents_name_commands_that_exist(self):
        sys.path.insert(0, str(TOOL))
        import cli
        names = set(cli.parser()._subparsers._group_actions[0].choices)
        for path in (TOOL / 'README.md', TOOL / 'DESCRIBE.md', REPO / 'corner/PRODUCING.md'):
            text = path.read_text()
            used = re.findall(r'(?<![\w/.-])(?:/workspace/archive/python-corner/tools/showrunner/)?showrunner ([a-z]+)\b', '\n'.join(re.findall(r'`([^`\n]+)`|^```sh\n(.*?)^```', text, re.M | re.S) and [a or b for a, b in re.findall(r'`([^`\n]+)`|^```sh\n(.*?)^```', text, re.M | re.S)]))
            self.assertLessEqual(set(used), names, path.name)
        with self.subTest('the real guides exist'):
            for name in plans.GUIDES:
                self.assertTrue((REPO / name).is_file(), name)
        self.assertTrue(json.dumps(sorted(names)))

    def test_the_real_word_lists_and_questions_fit_together(self):
        _, words = records.vocabulary()
        self.assertEqual(records.problems(told(), 55), [])
        import learn
        import pages
        with (TOOL / 'settings.toml').open('rb') as f:
            self.assertEqual(sum(tomllib.load(f)['mix'].values()), 100)
        for key, q in learn.questions(self.place).items():
            for side in ('yes', 'no'):
                for piece in q[side].split(' and '):
                    field, _, value = learn.CONDITION.match(piece).groups()
                    if field in words:
                        self.assertLessEqual({v.strip() for v in value.split(',')}, set(words[field]['values']), key)
        self.assertLessEqual(set(words), set(pages.FIELDS))
        self.assertIsNone(read_json(self.place.learning / 'nothing.json'))


if __name__ == '__main__':
    unittest.main()
