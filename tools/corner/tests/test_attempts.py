"""Every round of checks leaves one line, so a fixed problem can still be traced to the round that found it."""
import json
from pathlib import Path
import tempfile
import unittest

from common import TOOLS, stamped  # noqa: F401
from cornerctl import attempts, contracts
from cornerctl.config import Layout

GATES, SCREEN = attempts.GATES, 'review-production-screen'


def case(first='G hand', second='mug', value=.0042, allow=0.0, kind='crossing'):
    return dict(kind=kind, first=first, second=second, on=[[12, 40]], worst=27, value=value, allow=allow,
                text=f'frames 12-40: {first} and {second} overlap 4.2 mm, 9 edge crossings, '
                     'deepest at (0.100, 1.020, -0.300), worst at 27')


def step(name, status='pass', **facts):
    return dict(dict(name=name, status=status, argv=['sh'], log=name + '.log'), **facts)


def index(*passed, warnings=()):
    return dict(passed=list(passed), warnings=list(warnings))


class RoundTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        contracts.select(root, 26)
        self.addCleanup(contracts.select, root, None)
        stamped(root, 26)
        self.layout = Layout(root)
        self.layout.checks.mkdir()
        (self.layout.next/'direction.json').write_text('{}')

    def sweep(self, *cases, pairs=(('G hand', 'mug', 0.0),), skipped=None):
        """Write the clipping report as a run would, and return it."""
        report = dict(direction=attempts.sha256_file(self.layout.next/'direction.json'), cases=list(cases),
                      figures={'G': dict(frames=60, on=[[0, 59]])}, visible={'G': [[0, 59]]}, skipped=skipped or {},
                      floor=0.0, declared=[dict(first=a, second=b, on=[[0, 59]], allow=[c, c]) for a, b, c in pairs])
        (self.layout.checks/'clearance.json').write_text(json.dumps(report))
        return report

    def run_of(self, *steps, groups=('standard', 'episode')):
        failed = next((s for s in steps if s['status'] == 'fail'), None)
        return attempts.record(self.layout, dict(
            steps=list(steps), groups=list(groups), ended='2026-12-24T09:00:00Z', failed=failed,
            result='fail' if failed else 'ok', reused=sum(bool(s.get('reused')) for s in steps)))

    def test_a_clipping_case_outlives_the_report_that_showed_it(self):
        self.sweep(case())
        failed = self.run_of(step(GATES, 'fail', excerpt=['FAIL clearance frames 12-40: G hand and mug overlap']))
        self.assertEqual(failed['clearance']['pairs'], [['G hand', 'mug', 0.0]])
        self.assertNotIn('edge crossings', failed['clearance']['cases'][0]['text'])
        now = self.sweep()
        self.run_of(step(GATES))
        rows = attempts.rounds(self.layout)
        self.assertEqual([(r['round'], r['result']) for r in rows], [(1, 'fail'), (2, 'ok')])
        row, = attempts.settled(rows, index(GATES), now)
        self.assertEqual((row['first'], row['last'], row['cut']), (1, 1, failed['cut']))
        self.assertEqual(row['what'], 'frames 12-40: G hand and mug overlap 4.2 mm, worst at 27')
        self.assertEqual(row['how'], 'The pair is still checked and clear now.')

    def test_a_problem_that_only_left_the_check_is_not_called_fixed(self):
        self.sweep(case(), case('cat', 'rug'), case('G', '', .004, kind='sole'))
        self.run_of(step(GATES, 'fail', excerpt=['FAIL clearance']))
        now = self.sweep(pairs=[('mug', 'G hand', .01)], skipped={'G': 'see test_shoes.py'})
        ends = {row['what'].split(': ')[1].split(' overlap')[0]: row['how']
                for row in attempts.settled(attempts.rounds(self.layout), index(GATES), now)}
        self.assertEqual(ends, {'G hand and mug': 'Up to 10 mm is allowed there now.',
                                'cat and rug': 'That pair is not checked any more.',
                                'G and ': 'G is left out of that check now, see test_shoes.py.'})

    def test_an_open_case_or_warning_is_not_settled(self):
        now = self.sweep(case())
        said = dict(check=SCREEN, message='home stands still for 2.1 s, frames 100 to 163')
        self.run_of(step(GATES, 'fail', excerpt=['FAIL clearance']))
        self.run_of(step(SCREEN, findings=[dict(level='warn', message=said['message'])]))
        moved = dict(said, message='home stands still for 1.9 s, frames 104 to 161')
        self.assertEqual(attempts.settled(attempts.rounds(self.layout), index(SCREEN, warnings=[moved]), now), [])
        gone, = attempts.settled(attempts.rounds(self.layout), index(SCREEN), now)
        self.assertEqual((gone['last'], gone['how']), (2, 'Not reported any more.'))

    def test_a_failed_check_is_traced_to_its_movie_and_must_still_run(self):
        self.layout.candidate.write_bytes(b'first cut')
        sha = attempts.sha256_file(self.layout.candidate)
        lines = ['FAIL production: frame 120: the movie does not show the subtitle']
        self.run_of(step(SCREEN, 'fail', excerpt=lines), groups=('standard', 'episode', 'release'))
        self.run_of(step('test_move', 'fail', excerpt=['AssertionError: rail']))
        now = self.sweep()
        screen, move = attempts.settled(attempts.rounds(self.layout), index(SCREEN), now)
        self.assertEqual((screen['movie'], screen['how']), (sha, 'That check passes now.'))
        self.assertEqual(screen['what'], SCREEN + ': production: frame 120: the movie does not show the subtitle')
        self.assertEqual((move['movie'], move['how']), (None, 'That check is not part of the run any more.'))

    def test_only_rounds_that_checked_something_are_kept(self):
        ready, preflight = step('direction-ready'), step('preflight', log=None)
        self.assertIsNone(self.run_of(ready, step(GATES, reused=True), preflight))
        self.assertIsNone(self.run_of(step('direction-ready', 'fail', log=None, findings=[dict(level='fail', message='x')])))
        self.assertEqual(self.run_of(ready, step(SCREEN), preflight)['round'], 1)
        refused = self.run_of(ready, step('preflight', 'fail', log=None, findings=[
            dict(level='warn', message='bytecode'), dict(level='fail', message='the engine changed')]))
        self.assertEqual(refused['failed'], dict(check='preflight', lines=['the engine changed']))
        self.assertIn('failed at preflight: the engine changed', attempts.describe(refused))
        unfinished = self.run_of(ready, step(SCREEN), dict(name='evidence', status='fail', reason='inputs changed'))
        self.assertEqual((unfinished['ran'], unfinished['failed']['lines']),
                         (['direction-ready', SCREEN], ['inputs changed']))

    def test_a_line_cut_short_by_a_crash_costs_only_itself(self):
        self.run_of(step(SCREEN))
        path = self.layout.checks/attempts.NAME
        path.write_text(path.read_text() + '{"round": 2, "resu')
        self.assertEqual(self.run_of(step(SCREEN))['round'], 2)
        self.assertEqual([row['round'] for row in attempts.rounds(self.layout)], [1, 2])


if __name__ == '__main__':
    unittest.main()
