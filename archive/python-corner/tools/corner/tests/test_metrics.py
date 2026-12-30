"""Metrics and discovery tests on a synthetic rollout and Goose database."""

import datetime
import json
import shutil
import unittest

from common import CornerTestCase, FIXTURES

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

    def test_backend_duration_survives_sleep_and_multiple_rollouts(self):
        path = next((self.tmp / 'codex').rglob(ROLLOUT_NAME))
        path.write_text(path.read_text().replace('"task_complete"', '"task_complete","duration_ms":90000'))
        second = SESSION_ID.replace('1', '2')
        shutil.copy(path, path.with_name(path.name.replace(SESSION_ID, second)))
        config = self.tmp / 'sessions.toml'
        config.write_text(config.read_text().replace(f'"{SESSION_ID}"', json.dumps([SESSION_ID, second])))
        _, data = self.run_json('metrics', '--episodes', '12')
        ep = data['episodes']['12']['computed']
        self.assertEqual(ep['prod_calls'], 8)
        self.assertEqual(ep['prod_active_min'], 3)
        self.assertEqual(ep['prod_turn_minutes'], [1.5, 1.5])
        self.assertEqual(ep['backend_timed_turns'], 2)

    def test_wall_clock_fallback_flags_gap_and_needs_no_goose_mapping(self):
        path = next((self.tmp / 'codex').rglob(ROLLOUT_NAME))
        path.write_text(path.read_text().replace('T00:10:00', 'T01:10:00'))
        config = self.tmp / 'sessions.toml'
        mapping = f'[episodes.P12.sessions]\ncodex.prod = "{SESSION_ID}"\n'
        config.write_text(mapping)
        _, data = self.run_json('metrics', '--episodes', '12')
        ep = data['episodes']['12']['computed']
        self.assertIsNone(ep['human_msgs'])
        self.assertEqual(len(ep['review_gaps']), 1)
        self.assertEqual(ep['prod_active_min'], 70)
        config.write_text('[episodes.P12]\nsleep = [["2026-12-14T00:06:00Z", "2026-12-14T01:06:00Z"]]\n'
                          + mapping)
        _, data = self.run_json('metrics', '--episodes', '12')
        ep = data['episodes']['12']['computed']
        self.assertEqual(ep['prod_active_min'], 10)
        self.assertFalse(ep['review_gaps'])

    def test_claude_restarts_blocks_cache_time_and_notification(self):
        folder = self.tmp / 'claude'
        folder.mkdir()
        def row(at, role, content, **fields):
            return dict(timestamp=at, type=role, message=dict(content=content, **fields))

        def response(at, mid, stop='end_turn', blocks=None):
            return row(at, 'assistant', blocks or [], model='opus', id=mid, stop_reason=stop,
                       usage=dict(input_tokens=2, cache_creation_input_tokens=20,
                                  cache_read_input_tokens=300, output_tokens=7,
                                  output_tokens_details=dict(thinking_tokens=4)))

        start = row(10, 'user', 'Make The Corner Part 12')
        read = response(50, 'a', 'tool_use', [dict(type='tool_use', id='r', name='Read')])
        result = row(2050, 'user', [dict(type='tool_result', tool_use_id='r', content='hello')])
        one = [start, read, read, result, dict(timestamp=2051, type='system', subtype='compact_boundary'),
               dict(row(2051, 'user', 'context'), isCompactSummary=True), response(2070, 'b')]
        task = row(4100, 'user', [dict(type='tool_result', tool_use_id='j')])
        task['toolUseResult'] = dict(backgroundTaskId='job')
        two = [dict(start, timestamp=4000), task, response(4110, 'c'),
               row(4300, 'user', '<task-notification><task-id>job</task-id>'), response(4306, 'd')]
        for sid, events in [('first', one), ('second', two)]:
            (folder / (sid + '.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in events))
        (self.tmp / 'sessions.toml').write_text(
            '[episodes.P12]\nsleep = [[50,2050]]\n[episodes.P12.sessions]\n'
            'claude.prod = ["first", "second"]\ngoose.prod = ["S_PROD"]\n')
        _, data = self.run_json('metrics', '--episodes', '12')
        ep = data['episodes']['12']['computed']
        self.assertEqual(ep['prod_calls'], 4)
        self.assertEqual(ep['prod_input_tokens'], 1288)
        self.assertEqual(ep['prod_cached_tokens'], 1200)
        self.assertEqual(ep['cache_write_tokens'], 80)
        self.assertEqual(ep['reasoning_tokens'], 16)
        self.assertEqual(ep['prod_output_tokens'], 28)
        self.assertEqual(ep['prod_turn_minutes'], [1, 5.1])
        self.assertEqual(ep['read_text_bytes'], 5)
        self.assertIsNone(ep['poll_share'])
        self.assertEqual(ep['compactions'], 1)
        self.assertEqual(ep['human_msgs'], 1)
        self.assertFalse(ep['review_gaps'])
        _, data = self.run_json('metrics', '--discover', '12')
        self.assertEqual(data['claude']['prod'], ['first', 'second'])

    def test_interrupted_claude_and_chronological_restart(self):
        folder = self.tmp/'claude'
        folder.mkdir()
        for sid, at, stop in [('z', 10, 'tool_use'), ('a', 9000, 'end_turn')]:
            events = [
                dict(type='user', timestamp=at, message=dict(content='Make The Corner Part 12')),
                dict(type='assistant', timestamp=at+60, message=dict(
                    id=sid, model='opus', content=[], stop_reason=stop, usage=dict(input_tokens=42))),
            ]
            (folder/(sid+'.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in events))
        _, found = self.run_json('metrics', '--discover', '12')
        self.assertEqual(found['claude']['prod'], ['z', 'a'])
        (self.tmp/'sessions.toml').write_text('[episodes.P12.sessions]\nclaude.prod = ["z", "a"]\n')
        _, data = self.run_json('metrics', '--episodes', '12')
        ep = data['episodes']['12']['computed']
        self.assertTrue(ep['incomplete'])
        self.assertEqual(ep['prod_turn_minutes'], [1, 1])
        self.assertEqual(ep['prod_input_tokens'], 84)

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
        from cornerctl.commands.metrics import kickoff
        for kind, text in (
                ('plan', 'Plan The Corner Part 12'), ('prod', 'Make The Corner Part 12'), ('prod', "Let's make The Corner Part 12 in one session"),
                ('prod', 'Read /workspace/archive/python-corner/corner/part12/PROMPT.md and implement Part 12'),
                ('plan', 'Read the PLAN_NEXT.md file before the planning session for Part 12'),
                ('prod', 'Continue Part 12 from `corner status 12 --resume --brief`. Make a new review copy and stop.'),
                ('prod', 'I approve Part 12 for release, SHA-256 aaaa'),
                ('helper', 'Continue the Part 12 look and cast prep in films/corner'), ('helper', 'Turn the car of The Corner Part 12 into a prop'),
                (None, 'Audit The Corner Part 12, following /workspace/archive/python-corner/corner/AUDITING.md.'), (None, 'Audit The Corner Parts 12 to 15'),
                (None, 'Make Another Show Part 12'), (None, 'Make The Corner Part 121')):
            with self.subTest(text):
                self.assertEqual(kickoff(text, 12), kind)

    def test_status_finds_agent_from_synthetic_rollout(self):
        from common import stamped
        (stamped(self.project,12) / 'x.py').write_text('print(1)\n')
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
