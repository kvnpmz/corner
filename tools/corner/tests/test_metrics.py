"""Metrics and discovery tests on a synthetic rollout and Goose database."""

import datetime
import json
import shutil
import unittest
from pathlib import Path

from common import CornerTestCase, FIXTURES, TOOLS

SESSION_ID = '11111111-1111-1111-1111-111111111111'
ROLLOUT_NAME = 'rollout-2026-12-14T00-00-00-11111111-1111-1111-1111-111111111111.jsonl'


class MetricsTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        codex_day = self.tmp / 'codex' / '2026' / '12' / '14'
        codex_day.mkdir(parents=True)
        shutil.copy(FIXTURES / 'synthetic_rollout.jsonl', codex_day / ROLLOUT_NAME)
        (self.tmp / 'codex_index.jsonl').write_text(json.dumps({
            'id': SESSION_ID,
            'thread_name': 'Make The Corner Part 12',
            'updated_at': '2026-12-14T00:00:00Z',
        }) + '\n')

        base = int(datetime.datetime(2026, 12, 14, 0, 0,
                                     tzinfo=datetime.timezone.utc).timestamp())

        def user(text):
            return json.dumps([{'type': 'text', 'text': text}])

        def assistant(text):
            return json.dumps([{'type': 'text', 'text': text}])

        tool_only = json.dumps([{'type': 'toolResponse', 'id': 'x', 'result': 'y'}])
        messages = [
            ('S_PLAN', 'user', user('<turn-context>noise</turn-context>\nhello'), base + 10),
            ('S_PLAN', 'assistant', assistant('working'), base + 20),
            ('S_PLAN', 'user', user('Conversation context from goose\nold'), base + 230),
            ('S_PLAN', 'user', tool_only, base + 231),
            ('S_PROD', 'user', user('update?'), base + 400),
            ('S_PROD', 'assistant', assistant('ok'), base + 410),
        ]
        self.make_goose_db([
            ('S_PLAN', 'Plan The Corner Part 12', '2026-12-14 00:00:00', '2026-12-14 00:00:20'),
            ('S_PROD', 'Make The Corner Part 12', '2026-12-14 00:00:10', '2026-12-14 00:00:15'),
        ], messages)

        (self.tmp / 'sessions.toml').write_text('''[windows]
P12 = "2026-12-14 00:00"

[episodes.P12.sessions.codex]
prod = "11111111-1111-1111-1111-111111111111"

[episodes.P12.sessions.goose]
plan = ["S_PLAN"]
prod = ["S_PROD"]
''')
        (self.tmp / 'baseline.json').write_text(json.dumps({
            'episodes': {'P12': {
                'prod_calls': 4, 'prod_input_M': 0.01, 'prod_active_min': 10,
                'busy_h': 0.06, 'human_msgs': 2,
            }},
            'token_attribution_input_by_trigger': {
                'P12': {'poll_wait': {'share': 0.6}}
            },
        }))

    def test_metrics_reproduces_expected_values_json(self):
        proc, data = self.run_json('metrics', '--episodes', '12-12')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue(data['ok'])
        ep = data['episodes']['12']['computed']
        self.assertEqual(ep['prod_calls'], 4)
        self.assertAlmostEqual(ep['prod_input_M'], 0.01, places=3)
        self.assertEqual(ep['prod_active_min'], 10)
        self.assertEqual(ep['prod_turns'], 1)
        self.assertEqual(ep['compactions'], 1)
        self.assertEqual(ep['busy_h'], 0.06)
        self.assertEqual(ep['human_msgs'], 2)
        self.assertAlmostEqual(ep['poll_share'], 0.6, places=3)
        self.assertEqual(ep['poll_calls'], 2)
        self.assertAlmostEqual(ep['poll_input_M'], 0.01, places=3)
        self.assertEqual(ep['prod_cached_M'], 0.01)
        deltas = data['episodes']['12']['deltas_pct']
        self.assertEqual(deltas['prod_calls'], 0.0)
        self.assertEqual(deltas['poll_share'], 0.0)

    def test_metrics_default_output_and_write(self):
        proc = self.run_cli('metrics', '--episodes', '12-12')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 25)
        self.assertIn('P12 calls 4', proc.stdout)
        self.assertIn('poll 0.600', proc.stdout)
        self.assertTrue(lines[-1].startswith('RESULT ok cmd=metrics'))

        proc = self.run_cli('metrics', '--episodes', '12-12', '--write')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        out = self.tmp / 'episodes.jsonl'
        self.assertTrue(out.is_file())
        self.assertEqual(len(out.read_text().splitlines()), 1)
        proc = self.run_cli('metrics', '--episodes', '12-12', '--write')
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(len(out.read_text().splitlines()), 2)
        payload = json.loads(out.read_text().splitlines()[0])
        self.assertEqual(payload['episode'], 12)
        self.assertEqual(payload['computed']['prod_calls'], 4)

    def test_discover_lists_goose_and_codex_candidates(self):
        proc = self.run_cli('metrics', '--discover', '12')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertLessEqual(len(proc.stdout.strip().splitlines()), 25)
        self.assertIn('[episodes.P12.sessions.codex]', proc.stdout)
        self.assertIn(f'prod = "{SESSION_ID}"', proc.stdout)
        self.assertIn('[episodes.P12.sessions.goose]', proc.stdout)
        self.assertIn('"S_PLAN"', proc.stdout)
        self.assertIn('"S_PROD"', proc.stdout)
        self.assertIn('RESULT ok cmd=metrics ep=12', proc.stdout)

    def test_discover_matches_actual_kickoff_forms(self):
        import sys
        sys.path.insert(0, str(TOOLS))
        from cornerctl.commands.metrics import _discover_match
        self.assertTrue(_discover_match('Plan The Corner Part 12', 12))
        self.assertTrue(_discover_match(
            'Read /workspace/corner/part12/PROMPT.md and implement Part 12', 12))
        self.assertTrue(_discover_match(
            'Read the PLAN_NEXT.md file before the planning session for Part 12', 12))
        self.assertFalse(_discover_match('Make Another Show Part 12', 12))

    def test_status_finds_agent_from_synthetic_rollout(self):
        (self.project / 'next').mkdir()
        (self.project / 'next/EPISODE.md').write_text('# Part 12')
        (self.project / 'next' / 'x.py').write_text('print(1)\n')
        proc, data = self.run_json('status', '12')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(data['stage'], 'in-production')
        agent = data.get('agent')
        self.assertIsNotNone(agent)
        self.assertEqual(agent['session'], SESSION_ID)
        self.assertEqual(agent['calls'], 4)
        self.assertTrue(agent['waiting'])
        self.assertEqual(agent['compactions'], 1)
        self.assertIn('Agent 11111111', proc.stdout)


if __name__ == '__main__':
    unittest.main()
