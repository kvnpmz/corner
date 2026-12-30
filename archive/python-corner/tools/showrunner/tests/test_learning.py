"""From captures to advice: measuring films, matching posts, judging questions and writing the pages."""
import os
import re
import shutil
import subprocess
import sys
import unittest
from datetime import timedelta

from world import TOOL, World, told

import films
import fresh
import learn
import links
import pages
import posts
import records
import results
from store import Problem, read_json, when, write


class Case(unittest.TestCase):
    def setUp(self):
        self.world = World()
        self.addCleanup(self.world.close)
        self.place = self.world.place()

    def study(self, place=None):
        place = place or self.place
        records.refresh(place)
        data = results.load(place)
        found, saved = learn.update(place, data)
        text = pages.publish(place, found, saved, fresh.state(place, data['captures'])['text'])
        return data, found, saved, text


class Films(Case):
    def test_the_finished_film_is_measured_by_the_word(self):
        self.world.film(5, 'Late', seconds=57.0, goon=7.0, mix='s.add(sound.raw(marv_pistol.SOUND))  neon_drive_bed.wav')
        m = records.load(self.place, 5)['measured']
        self.assertEqual((m['seconds'], m['first_word_at'], m['goon_count']), (57.0, 0.5, 2))
        self.assertAlmostEqual(m['goon_first'], 7.4, places=1)
        self.assertEqual((m['closing_line']['speaker'], m['marv_speaks_last'], m['gunshot']), ('Marv', True, True))
        self.assertEqual(films.songs(films.sources(self.place, 5)), ['Neon Drive'])
        self.assertTrue(records.traits(records.load(self.place, 5))['rhyme_is_last'])

    def test_a_changed_movie_makes_its_description_out_of_date(self):
        self.world.film(5)
        self.assertEqual(records.refresh(self.place)['undescribed'], [])
        checks = self.world.root / 'corner/films/part5.checks.json'
        checks.write_text(checks.read_text().replace(f'{5:064x}', 'f' * 64))
        self.assertEqual(records.refresh(self.place)['undescribed'], [5])
        self.assertNotIn('family', records.traits(records.load(self.place, 5)))

    def test_a_missing_measurement_is_left_out_and_not_guessed(self):
        self.world.film(5, described=False)
        (self.world.root / 'archive/corner/part5/performance.json').unlink()
        records.refresh(self.place)
        self.assertNotIn('goon_first', records.load(self.place, 5)['measured'])

    def test_a_sloppy_description_is_refused_with_reasons(self):
        self.world.film(5, described=False)
        records.refresh(self.place)
        with self.assertRaises(Problem) as got:
            records.describe(self.place, 5, dict(told(family='a new kind'), premise_clear_at=300), 'test')
        self.assertIn('"family" is "a new kind"', str(got.exception))
        self.assertIn('premise_clear_at', str(got.exception))


class Ages(Case):
    def test_readings_land_at_24_hours_72_hours_and_7_days(self):
        self.world.film(5, 'Late', 'A late train.')
        at = self.world.now - timedelta(days=9)
        self.world.post(5, at, 'A late train')
        for hours, views in ((25, 100), (80, 300), (170, 700)):
            self.world.capture(at + timedelta(hours=hours), part5=dict(views=views))
        row = results.load(self.place)['table'][5]['tiktok']
        self.assertEqual([row['at'][k]['views'] for k in ('24 h', '72 h', '7 days')], [100, 300, 700])
        self.assertEqual([row['at'][k]['approximate'] for k in ('24 h', '72 h', '7 days')], [False, True, False])

    def test_a_reading_that_was_never_taken_stays_missing(self):
        self.world.film(5, 'Late', 'A late train.')
        at = self.world.now - timedelta(days=11)
        self.world.post(5, at, 'A late train')
        self.world.capture(at + timedelta(hours=25))
        shown = lambda: subprocess.run([sys.executable, '-B', str(TOOL / 'cli.py'), 'film', '5'], capture_output=True, text=True, env=dict(os.environ)).stdout
        self.assertIn('after 7 days: not that old when it was last read', shown())
        self.world.capture(at + timedelta(hours=230))
        row = results.load(self.place)['table'][5]['tiktok']
        self.assertEqual((row['at']['72 h'], row['at']['7 days']), (None, None))
        self.assertIn('after 7 days: missing, nobody collected numbers around that time', shown())

    def test_an_unfinished_collection_is_ignored(self):
        self.world.film(5, 'Late', 'A late train.')
        at = self.world.now - timedelta(days=2)
        self.world.post(5, at, 'A late train')
        self.world.capture(at + timedelta(hours=24))
        self.world.capture(at + timedelta(hours=40), status=dict(tiktok='incomplete', youtube='running'))
        data = results.load(self.place)
        self.assertEqual(sum(c['platform'] == 'tiktok' for c in data['captures']), 1)
        self.assertEqual(len(data['table'][5]['instagram']['seen']), 2)
        self.assertEqual(fresh.last_attempt(self.place), dict(tiktok='the page did not load', youtube='the page did not load'))

    def test_old_and_missing_numbers_are_said_out_loud(self):
        self.world.capture(self.world.now - timedelta(days=3), sites=('youtube', 'instagram'))
        now = fresh.state(self.place, posts.captures(self.place))
        self.assertFalse(now['fresh'])
        self.assertEqual((now['stale'], now['missing']), (['youtube', 'instagram'], ['tiktok']))
        self.assertIn('3 days ago', now['text'])
        self.assertIn('no numbers from TikTok', now['text'])

    def test_waiting_ends_when_new_numbers_arrive(self):
        self.assertFalse(fresh.wait(self.place, 0.002)['fresh'])
        self.world.capture(self.world.now - timedelta(hours=1))
        self.assertTrue(fresh.wait(self.place, 1)['fresh'])


class Matching(Case):
    def test_different_captions_and_days_still_find_the_film(self):
        at = self.world.now - timedelta(days=4)
        self.world.film(5, 'Reply All', 'Marv writes an email to the whole government.', 57.3, at - timedelta(hours=9))
        self.world.film(6, 'Shrimp', 'A cartel party with shrimp.', 52.1, at - timedelta(hours=8))
        self.world.post(5, at, dict(youtube='Man sends email to whole government', tiktok='man emails the whole government #fyp', instagram='email to the government'), 57.3)
        self.world.post(6, at + timedelta(hours=1), 'Two men at a cartel party', 52.1)
        self.world.capture(at + timedelta(hours=30))
        row = results.load(self.place)['matches'][5]
        self.assertEqual({s: (p['id'], p['state']) for s, p in row.items()},
                         dict(youtube=('yt0005', 'matched'), tiktok=('770005', 'matched'), instagram=('ig0005', 'matched')))

    def twins(self):
        for n in (5, 6):
            self.world.film(n, 'Untitled', 'Two men argue.', 55.0, self.world.now - timedelta(days=4, hours=9))
            self.world.post(n, self.world.now - timedelta(days=4), 'Funny video', 55.0)
        self.world.capture(self.world.now - timedelta(days=2))

    def test_an_unsure_match_never_counts(self):
        self.twins()
        data = results.load(self.place)
        states = {p['state'] for row in data['matches'].values() for p in row.values()}
        self.assertEqual(states, {'uncertain'})
        self.assertIsNone(results.value(data['table'][5], 'youtube', 'stayed', 100))
        self.assertTrue(any('Only guessed' in line for line in fresh.coverage(self.place, data['table'], records.everything(self.place))))

    def test_the_owner_settles_a_match_for_good(self):
        self.twins()
        seen = posts.collect(self.place)
        for site, ident in (('youtube', 'yt0006'), ('tiktok', '770006')):
            links.decide(self.place, seen, 5, site, ident, 'the owner said so')
        with self.assertRaises(Problem):
            links.decide(self.place, seen, 6, 'youtube', 'yt0006', 'an agent thinks otherwise', kind='judged')
        links.reject(self.place, 6, 'instagram', 'ig0006')
        self.world.capture(self.world.now - timedelta(hours=3))
        row = results.load(self.place)['matches']
        self.assertEqual((row[5]['youtube']['id'], row[5]['youtube']['state']), ('yt0006', 'confirmed'))
        self.assertNotEqual(row[6].get('instagram', {}).get('id'), 'ig0006')
        self.assertEqual(results.value(results.load(self.place)['table'][5], 'youtube', 'stayed', 100)['value'], 55.0)

    def test_ids_and_posting_times_stay_with_the_episode_and_changes_are_said(self):
        at = self.world.now - timedelta(days=4)
        self.world.film(5, 'Reply All', 'Marv writes an email to the whole government.', 57.3, at - timedelta(hours=9))
        self.world.post(5, at, 'Man emails the whole government', 57.3)
        self.world.post(6, at + timedelta(hours=1), 'Something else', 40.0)
        self.world.capture(at + timedelta(hours=30))
        _, found, _, _ = self.study()
        kept = records.load(self.place, 5)['posts']['tiktok']
        self.assertEqual((kept['id'], when(kept['published']), kept['state'], found['moved']), ('770005', at, 'matched', []))
        links.decide(self.place, posts.collect(self.place), 5, 'tiktok', '770006', 'the owner said so')
        _, found, _, _ = self.study()
        self.assertIn('belonged to post 770005 so far, and now to 770006', fresh.moved(found)[0])
        shutil.rmtree(self.world.root / 'realkevbase_analytics/snapshots')
        _, found, _, _ = self.study()
        self.assertEqual((records.load(self.place, 5)['posts']['tiktok']['id'], found['moved']), ('770006', []))

    def test_another_edit_keeps_its_views_but_not_its_watch_numbers(self):
        self.world.film(5, 'Reply All', 'An email to everybody.', 57.3)
        self.world.post(5, self.world.now - timedelta(days=4), 'Something else', 17.0)
        self.world.capture(self.world.now - timedelta(days=2))
        links.decide(self.place, posts.collect(self.place), 5, 'tiktok', '770005', 'a short cut of it', kind='judged', other_edit=True)
        row = results.load(self.place)['table'][5]
        self.assertIsNone(results.value(row, 'tiktok', 'completion', 100))
        self.assertEqual(results.value(row, 'tiktok', 'views', 50)['value'], 1000)


class Learning(Case):
    """Thirty films on five days. Half of them say goon early."""

    def history(self, early=(70.0, 45.0), days=5, start=0, viral=None, viewed=(60.0, 60.0), **traits):
        """Six films a day, every other day. Every second one says goon early."""
        first = self.world.now - timedelta(days=60)
        for day in range(start, start + days):
            for slot in range(6):
                n = day * 6 + slot + 1
                quick = slot % 2 == 0
                at = first + timedelta(days=day * 2, minutes=slot * 10)
                self.world.film(n, f'Film {n}', f'word{n:03d} story', 52.0 + slot, at - timedelta(hours=8), 3.0 if quick else 25.0,
                                hook_by='words' if n % 3 else 'picture', **{k: v[0 if quick else 1] for k, v in traits.items()})
                wobble = n * 7 % 5 - 2
                self.world.post(n, at, f'word{n:03d} video', 52.0 + slot, stayed=99.0 if n == viral else early[0 if quick else 1] + wobble,
                                viewed=viewed[0 if quick else 1] + wobble, views=200000 if n == viral else 1000 + n)
        self.world.capture(first + timedelta(days=(start + days) * 2 + 4))

    def test_a_steady_advantage_becomes_advice(self):
        self.history()
        _, found, saved, text = self.study()
        entry = found['questions']['early-goon']
        self.assertEqual((entry['strength'], entry['side']), ('fair', 'yes'))
        self.assertIn('Let the word goon fall in the first 10 seconds', text)
        self.assertEqual(set(entry['platforms'][0]['yes']), {n for n in range(1, 31) if (n - 1) % 6 % 2 == 0})

    def test_changed_numbers_change_the_advice_and_the_old_verdict_stays_on_record(self):
        self.history()
        _, _, _, before = self.study()
        self.history(early=(45.0, 70.0), days=6, start=5)
        halfway = self.world.place(self.world.now + timedelta(days=1))
        _, weaker, _, _ = self.study(halfway)
        self.history(early=(45.0, 70.0), days=12, start=11)
        later = self.world.place(self.world.now + timedelta(days=2))
        _, found, _, after = self.study(later)
        entry = found['questions']['early-goon']
        self.assertNotIn(weaker['questions']['early-goon']['strength'], ('strong', 'fair', 'hint'))
        self.assertEqual([h['side'] for h in entry['history']], ['yes', None, 'no'])
        self.assertIn('Let the word goon fall in the first 10 seconds', before)
        self.assertNotIn('Let the word goon fall in the first 10 seconds', after)
        self.assertIn('Let the situation come first', after)
        self.assertIn('Verdicts so far', (later.learning / pages.LEARNINGS).read_text())

    def test_a_film_that_was_built_on_twice_makes_room_for_others(self):
        self.history()
        _, _, _, before = self.study()
        best = re.search(r'## Repeat.*?\((\d+)\)', before, re.S)[1]
        for n in (31, 32):
            records.plan(self.place, n, dict(lane='proven', builds_on=[int(best)], direction='Somewhere new.'))
        _, _, _, after = self.study()
        repeat = after[after.index('## Repeat'):after.index('## Vary')]
        self.assertRegex(repeat, rf'Left out this time.*\({best}\)')
        self.assertNotIn(f'({best}). ', repeat)

    def test_one_viral_film_proves_nothing(self):
        self.history(early=(55.0, 55.0), viral=1)
        _, found, _, _ = self.study()
        self.assertNotIn(found['questions']['early-goon']['strength'], ('strong', 'fair', 'hint'))

    def test_too_few_films_say_so(self):
        self.history(days=1)
        for n in (3, 4, 5, 6):
            (self.place.learning / f'episodes/part{n}.json').unlink()
            for path in (self.world.root / 'corner/films').glob(f'part{n}.*'):
                path.unlink()
        _, found, _, text = self.study()
        self.assertEqual(found['questions']['early-goon']['strength'], 'too little data')
        self.assertIn('Nothing is certain enough yet', text)

    def test_learning_twice_changes_nothing(self):
        self.history()
        _, one, _, first = self.study()
        _, two, _, second = self.study()
        self.assertEqual(first, second)
        self.assertEqual(one['questions'], two['questions'])
        self.assertEqual(len(two['questions']['early-goon']['history']), 1)

    def test_evidence_against_a_rule_goes_to_the_owner_only(self):
        self.history(viewed=(80.0, 50.0), premise_clear_at=(20, 5))
        rules = (self.world.root / 'corner/WRITING.md').read_text()
        _, found, _, text = self.study()
        entry = found['questions']['clear-early']
        self.assertEqual(entry['side'], 'no')
        self.assertIn('clear-early', [k for k, _ in pages.for_the_owner(found)])
        self.assertNotIn(entry['if_no'], text)
        self.assertIn('only you change that', (self.place.learning / pages.LEARNINGS).read_text())
        self.assertEqual((self.world.root / 'corner/WRITING.md').read_text(), rules)

    def test_a_test_counts_only_if_the_film_really_did_it(self):
        self.history()
        for n, side in ((25, 'yes'), (26, 'yes')):
            records.plan(self.place, n, dict(lane='proven', test=dict(question='early-goon', side=side)))
        _, found, _, _ = self.study()
        self.assertEqual({t['part']: t['delivered'] for t in found['questions']['early-goon']['tests']}, {25: True, 26: False})

    def test_films_made_for_a_test_turn_fair_into_strong(self):
        self.history()
        for n in (25, 27, 29):
            records.plan(self.place, n, dict(lane='proven', test=dict(question='early-goon', side='yes')))
        _, found, _, _ = self.study()
        self.assertEqual(found['questions']['early-goon']['strength'], 'strong')

    def test_a_new_question_is_kept_and_a_broken_one_refused(self):
        self.history()
        entry = dict(ask='Do short scripts hold people?', yes='words <= 12', no='words > 12', yes_is='short ones', no_is='long ones', measure='finish', if_yes='a', if_no='b', try_yes='c', try_no='d')
        with self.assertRaises(Problem):
            learn.add_question(self.place, 'short-words', dict(entry, yes='wordiness <= 12'))
        learn.add_question(self.place, 'short-words', entry)
        _, found, _, _ = self.study()
        self.assertIn('short-words', found['questions'])


class Long(Case):
    def test_pages_stay_short_after_hundreds_of_films(self):
        _, words = records.vocabulary()
        fields = {f: list(a['values']) for f, a in words.items()}
        first = self.world.now - timedelta(days=80)
        for n in range(1, 401):
            at = first + timedelta(days=(n // 6), minutes=n % 6 * 10)
            record = dict(part=n, title=f'Film number {n}', film=dict(path='x', sha256=f'{n:064x}', state='released', finished=at.isoformat()),
                          measured=dict(seconds=52.0 + n % 8, first_word_at=0.5, words=130, goon_first=float(n % 30), gunshot=n % 4 == 0), draft=None, intended=None, updated='',
                          described=dict(told(**{f: v[(n * 7 + i) % len(v)] for i, (f, v) in enumerate(fields.items())}), premise='A long story about ' + 'many things ' * 12,
                                         film_sha256=f'{n:064x}', vocabulary=1, by='t', date=''))
            records.save(self.place, record)
        saved = records.everything(self.place)
        table = {n: {s: dict(id=f'{s}{n}', state='matched', other_edit=False, exact_time=True, published=(first + timedelta(days=n // 6, minutes=n % 6 * 10)).isoformat(), url='', caption='', why=[],
                             at={}, seen=[dict(age=168.0, rates_age=168.0, views=500 + n * 13 % 900, counted_views=500 + n * 13 % 900, stayed=40 + n * 11 % 40, viewed=50 + n * 17 % 40, completion=10 + n % 20,
                                               watch=30.0, share_rate=float(n % 9), save_rate=1.0, follow_rate=float(n % 3))]) for s in posts.PLATFORMS} for n in saved}
        found, saved = learn.update(self.place, dict(table=table, captures=[], posts={}))
        self.assertEqual(len(found['films']), 400)
        brief, record = pages.brief(self.place, found, saved, 'Read today.'), pages.learnings(self.place, found, saved)
        self.assertLess(len(brief.split()), 900)
        self.assertLess(len(record.split()), 4500)
        self.assertIn('## Worth testing next', brief)


class Store(Case):
    def test_nothing_is_written_outside_the_private_folder(self):
        for path in ('../outside.md', self.world.root / 'corner/WRITING.md'):
            with self.assertRaises(Problem):
                write(self.place, path, 'x')
        self.assertEqual((self.world.root / 'corner/WRITING.md').read_text(), '# WRITING\n')

    def test_the_private_folder_ignores_itself_in_git_and_is_closed_to_others(self):
        path = write(self.place, 'episodes/x.json', '{}')
        self.assertEqual((self.place.learning / '.gitignore').read_text(), '*\n')
        self.assertEqual((path.stat().st_mode & 0o777, path.parent.stat().st_mode & 0o777), (0o600, 0o700))

    def test_a_damaged_file_is_reported_and_left_alone(self):
        path = write(self.place, 'links.json', '{"confirmed": ')
        with self.assertRaises(Problem):
            read_json(path)
        self.assertEqual(path.read_text(), '{"confirmed": ')


class Replay(Case):
    def test_an_earlier_day_is_shown_without_touching_the_records(self):
        for n, days in ((5, 6), (6, 2)):
            self.world.film(n, f'Film {n}', f'word{n:03d} story', 52.0 + n, self.world.now - timedelta(days=days))
            self.world.post(n, self.world.now - timedelta(days=days, hours=-3), f'word{n:03d} video', 52.0 + n)
        self.world.capture(self.world.now - timedelta(days=3))
        self.world.capture(self.world.now - timedelta(hours=2))
        into = self.world.root / 'then'
        before = {p: p.read_bytes() for p in self.place.learning.rglob('*') if p.is_file()}
        done = subprocess.run([sys.executable, '-B', str(TOOL / 'cli.py'), 'replay', '--as-of', when((self.world.now - timedelta(days=3)).isoformat()).isoformat(), '--into', str(into)],
                              capture_output=True, text=True, env=dict(os.environ))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(re.search(r'1 films compared', done.stdout), done.stdout)
        self.assertEqual([p.name for p in (into / 'episodes').iterdir()], ['part5.json'])
        self.assertEqual(before, {p: p.read_bytes() for p in self.place.learning.rglob('*') if p.is_file()})


if __name__ == '__main__':
    unittest.main()
