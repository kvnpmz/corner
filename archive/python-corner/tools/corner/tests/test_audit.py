"""Batch audits on synthetic records: what counts, where time goes, what a report carries on and what is never touched."""

import datetime
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as Row

from common import TOOLS, CornerTestCase, prior
sys.path.insert(0, str(TOOLS))
from cornerctl import audit, auditreport
from cornerctl.sources import claude

START = datetime.datetime(2026, 12, 14, 12, 0, tzinfo=datetime.timezone.utc).timestamp()
SID = '{}-1111-1111-1111-111111111111'
MAKE = 'Make The Corner Part {} from the brief in /workspace/archive/python-corner/corner/episodes/part{}/PROMPT.md.'
POSE = '''def pose(who, f):
    lean = f / 30
    turn = lean * 2
    nod = turn - lean
    rest = 0
    return lean, turn, nod, rest
'''


def iso(t):
    return datetime.datetime.fromtimestamp(START + t, datetime.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def stamp(t):
    return datetime.datetime.fromtimestamp(START + t, datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')


class Thread:
    """A Codex session, written down event by event. Times are seconds after START."""

    def __init__(self, sid):
        self.sid, self.rows = sid, []

    def add(self, t, kind, **payload):
        self.rows.append(dict(timestamp=iso(t), type='event_msg', payload=dict(type=kind, **payload)))

    def use(self, t, given, kept, made):
        self.add(t, 'token_usage_record', usage=dict(input_tokens=given, cached_input_tokens=kept, output_tokens=made))

    def call(self, a, b, cmd, out='', usage=(0, 0, 0), name='exec', images=0, patch=None):
        """One tool call with the shell command inside it, or a wait without one."""
        ref = f'call{len(self.rows)}'
        self.add(a, 'custom_tool_call', call_id=ref, name=name, input=cmd)
        self.use(a, *usage)
        if name == 'exec' and not patch:
            self.add(b, 'item_completed', item=dict(type='CommandExecution', command=['sh', '-lc', cmd], exit_code=0, aggregated_output=out),
                     started_at_ms=(START + a) * 1000, completed_at_ms=(START + b) * 1000)
        if patch:
            self.add(b, 'item_completed', item=dict(type='FileChange', changes={patch: {}}, status='completed'),
                     started_at_ms=(START + a) * 1000, completed_at_ms=(START + b) * 1000)
        body = [dict(type='input_text', text=out)] + [dict(type='input_image')] * images
        self.add(b, 'custom_tool_call_output', call_id=ref, output=body)

    def round(self, a, b, text, *calls, usage=(0, 0, 0), reply='Done.'):
        self.add(a, 'task_started')
        self.add(a, 'item_completed', item=dict(type='UserMessage', content=[dict(type='text', text=text)]))
        for call in calls:
            self.call(*call[:3], **call[3])
        self.use(b - 1, *usage)
        self.add(b, 'task_complete', duration_ms=(b - a) * 1000, last_agent_message=reply)

    def save(self, folder):
        folder.mkdir(parents=True, exist_ok=True)
        (folder/f'rollout-2026-12-14T12-00-00-{self.sid}.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in self.rows))


class Records(CornerTestCase):
    """Part 25 in two chats, then Part 26 while Part 27 was being built."""

    def setUp(self):
        super().setUp()
        (self.project/'benchmarks').mkdir()
        sha = {n: json.loads((prior(self.project, n)/'checks/render.json').read_text())['movie'] for n in (25, 26)}
        for n, title in ((25, 'Early Bus'), (26, 'Late Bus')):
            (self.project/f'films/part{n}.md').write_text(f'# The Corner • Part {n} • {title}\n\nDuration • 0:52.5\nSHA-256 • {sha[n]}\n')
        self.film, self.other = self.tmp/'archive/corner/part26', self.tmp/'archive/corner/part25'
        (self.other/'staging.py').write_text('import math\n\n\n' + POSE)
        self.log(26, 60, 240, 'build', 'voices', ['[{0}] queued for a voice slot behind Part 27', '[{1}] slot acquired'], 60,
                 extra='hook 0 1 4.0 Hello\naudition: 0 cached, 1 generated\nhook 0 2 2.0 Hello\naudition: 0 cached, 1 generated\n')
        self.log(26, 260, 240, 'prepare', '--candidate', stages=dict(scene=10, drawing=60, movie=200))
        self.log(27, 200, 400, 'prepare', '--candidate', ['[{0}] queued for a render slot behind Part 26', '[{1}] slot acquired'], 200)
        self.direct()

        first, second = Thread(SID.format('25aaaaaa')), Thread(SID.format('25bbbbbb'))
        first.round(-9000, -8700, MAKE.format(25, 25), usage=(5000, 0, 100))
        second.round(-8000, -7900, f'I approve The Corner Part 25 for release, SHA-256 {sha[25]}.',
                     (-7960, -7940, 'corner release 25', dict(out='RESULT ok cmd=corner-release ep=25 secs=15.0')), usage=(900, 0, 50))
        film = Thread(SID.format('26cccccc'))
        film.round(
            0, 600, MAKE.format(26, 26),
            (60, 61, 'corner build 26 voices --wait 0', dict(out='RESULT ok cmd=build ep=26 secs=0.5 state=running', usage=(10_000, 0, 500))),
            (100, 200, '{"cell_id":"3"}', dict(name='wait', out='Script running with cell ID 3', usage=(12_000, 10_000, 50))),
            (260, 500, 'corner prepare 26 --candidate', dict(out='RESULT ok cmd=prepare ep=26 secs=240.0', usage=(15_000, 12_000, 100))),
            (520, 530, 'ffmpeg -i episodes/part26/candidate.mp4 work/sheet.jpg', dict(images=2, usage=(16_000, 15_000, 200))),
            (540, 541, 'apply', dict(patch='/workspace/archive/python-corner/corner/episodes/part26/staging.py', usage=(18_000, 16_000, 1000))),
            usage=(20_000, 18_000, 300))
        film.round(1000, 1100, 'Marv should wait | a little longer.', usage=(21_000, 1000, 100))
        film.round(2000, 2060, 'I approve ' + sha[26],
                   (2010, 2030, 'corner release 26', dict(out='RESULT ok cmd=corner-release ep=26 secs=18.0', usage=(22_000, 21_000, 60))),
                   usage=(23_000, 22_000, 40))
        film.round(5000, 5100, 'Which of my films is the funniest?', usage=(24_000, 23_000, 400))
        for thread in (first, second, film):
            thread.save(self.tmp/'codex/2026/12/14')
        said = lambda text: json.dumps([dict(type='text', text=text)])
        chats = (('MADE25', -9000, MAKE.format(25, 25), first), ('SENT25', -8000, 'I approve The Corner Part 25 for release, SHA-256 x', second),
                 ('PLAN26', -900, 'Plan The Corner Part 26, following PLAN_NEXT.md.', None), ('MADE26', 0, MAKE.format(26, 26), film),
                 ('HELP26', 700, 'Look at the lamp in The Corner Part 26.', None),
                 ('LOOK26', 9000, 'Audit The Corner Part 26, following /workspace/archive/python-corner/corner/AUDITING.md.', None))
        messages = [m for sid, t, text, thread in chats for m in (
            (sid, 'user', said(text), START + t + 1), (sid, 'assistant', said('ok'), START + t + 9, *([thread.sid] if thread else [])))]
        messages += [('MADE26', 'user', said(text), START + t + 1) for t, text in ((1000, 'Wait longer.'), (2000, 'I approve'), (5000, 'Which?'))]
        self.make_goose_db([(sid, 'chat', '2026-12-14 12:00:00', '') for sid, *_ in chats], messages)

    def log(self, n, a, secs, cmd, mode, turns=(), wait=0, stages=None, extra=''):
        """One line of a film's event log, and the output that the job left beside it."""
        folder = self.tmp/f'archive/corner/part{n}/checks/cli'
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder/'events.jsonl', 'a') as out:
            out.write(json.dumps(dict(ts=iso(a + secs), cmd=cmd, ep=n, mode=mode, secs=secs, result='ok', stages=stages or {})) + '\n')
        lines = ''.join(line.format(iso(a)[:19] + 'Z', iso(a + wait)[:19] + 'Z') + '\n' for line in turns)
        (folder/f'{cmd}-{stamp(a)}.log').write_text(f'\n[{iso(a)[:19]}Z] $ sh build.sh\n{lines}{extra}')

    def direct(self):
        (self.film/'staging.py').write_text(f'"""Own scene."""\nimport numpy as np\n# a remark\n\n\n{POSE}\n\n'
                                            'def lamp(n, rate):\n    return np.arange(n) / rate\n')
        (self.film/'cues.json').write_text(json.dumps(dict(
            shots=[dict(id='hook', at=0, camera='a'), dict(id='reply', at='line.hook.end', camera='b'), dict(id='end', at=90, camera='c')],
            cameras=dict(a=[0]*7, b=dict(to=[1]*7), c='own'), moments=dict(turn='line.hook.end'),
            actors=dict(M=dict(stand=[0, 0], idle='calm'), G=dict(sit=[1, 0])),
            actions=[['a', 'M', 'look', 'line.hook.start', dict(to='G')], ['b', 'G', 'nod', 30, dict(pitch=6)]])))
        (self.film/'voices.json').write_text(json.dumps(dict(lines=dict(hook={}, reply={}))))
        (self.film/'checks/night').mkdir(parents=True)
        (self.film/'checks/night/options.json').write_text(json.dumps(dict(hook=[1, 2], reply=[1, 2, 3])))

    def snapshot(self):
        return {p.relative_to(self.tmp).as_posix(): (p.stat().st_mtime_ns, p.read_bytes()) for p in self.tmp.rglob('*')
                if p.is_file() and 'cache' not in p.relative_to(self.tmp).parts}


class Measuring(Records):
    def setUp(self):
        super().setUp()
        proc, self.data = self.run_json('metrics', '--audit', '26', '--against', '25')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.facts = self.data['films']['26']

    def check(self, **expected):
        for name, value in expected.items():
            with self.subTest(name):
                if isinstance(value, (str, type(None))):
                    self.assertEqual(self.facts[name], value)
                else:
                    self.assertAlmostEqual(self.facts[name], value, places=3)

    def test_rounds_run_from_the_kickoff_to_the_release(self):
        self.check(title='Late Bus', goose='`MADE26`', rounds=3, messages=3, notes=1, active=760/60, first_round=10, notes_min=100/60,
                   release_min=1, waiting=(400 + 900)/60, asleep=0)

    def test_a_wait_belongs_to_the_job_that_ran_and_a_queue_is_no_work(self):
        self.check(blocked=372/60, thinking=388/60, queued=1, voice_secs=180, speech=6, run_min=7, copies=1, copies_failed=0,
                   to_copy=260/60, handover=100/60, alone='—', shared='240', together=100/60)
        text = (self.tmp/'cache/audit-26/report.md').read_text()
        for row in ('| Waiting on full copies that passed | 4.0 |', '| Waiting on voices, take lock and prep | 1.3 |',
                    '| Waiting on the queue for a free slot | 0.3 |', '| Waiting on the release | 0.3 |', '| 180 | 6.0 | 30.0 |',
                    'pass, handed over 1.7 min later | 240 | 60 / 140 / 40 | 100 / 0 | 27 copy |'):
            self.assertIn(row, text)

    def test_tokens_looks_and_images_are_counted_from_the_steps(self):
        self.check(steps=9, calls=6, waits=1, input=157_000, cached=115_000, uncached=42_000, output=2350, peak=23_000, cold=10_500, images=2,
                   looks=1, looks_running=1, carried_looks=0, look_input=15_000)

    def test_what_a_film_said_in_cues_and_what_it_programmed(self):
        self.check(shots=3, named_shots=1, fixed_cameras=1, moving_cameras=1, own_cameras=1, cues=2, named_cues=1, tuned_cues=1, placed_actors=2,
                   idle_actors=1, lines=2, takes=5, code=10, copied=6, new_code=4, programming_calls=1, programming_output=1000,
                   programming_share=1000/2350, programming_min=10/60)

    def test_a_film_made_in_several_chats_is_one_production(self):
        self.facts = self.data['against']['25']
        self.check(goose='`MADE25`, `SENT25`', rounds=2, active=400/60, release_min=100/60, notes=0, input=5900, code=7, copied=0)

    def test_other_chats_and_later_rounds_are_named_but_not_counted(self):
        text = (self.tmp/'cache/audit-26/report.md').read_text()
        for words in ('planning sessions: `PLAN26`', 'helper sessions: `HELP26`', '1 round after the release left out',
                      'not part of this batch: Part 27'):
            self.assertIn(words, text)
        self.assertNotIn('LOOK26', text)
        self.assertNotIn('funniest', (self.tmp/'cache/audit-26/part26.txt').read_text())
        self.assertIn('| 26 R2 · Marv should wait / a little longer. |', text)


class Reports(Records):
    def test_an_audit_writes_its_own_report_once_and_nothing_else(self):
        before = self.snapshot()
        proc = self.run_cli('metrics', '--audit', '26')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('not started, --draft writes it', proc.stdout)
        self.assertEqual(self.snapshot(), before)
        report = self.project/'benchmarks/AUDIT-26.md'
        proc, data = self.run_json('metrics', '--audit', '26', '--draft')
        self.assertEqual((data['report'], data['open']), ('started', report.read_text().count('WRITE')))
        after = self.snapshot()
        self.assertEqual(after.keys() - before.keys(), {'project/benchmarks/AUDIT-26.md'})
        self.assertEqual({k: after[k] for k in before}, before)
        self.assertNotRegex(report.read_text(), r'\{[A-Z]+\}|None|nan\b')

        report.write_text('Finished by hand.\n')
        proc, data = self.run_json('metrics', '--audit', '26', '--draft')
        self.assertEqual((data['report'], data['open']), ('kept', 0))
        self.assertEqual(report.read_text(), 'Finished by hand.\n')

    def test_older_rows_and_advice_travel_into_the_next_report(self):
        columns = auditreport.BASES['BASELINE']
        head = '| ' + ' | '.join(['Film', *columns]) + ' |\n|' + '---|'*(len(columns) + 1) + '\n'
        row = lambda n, value, bold='': '| ' + ' | '.join(f'{bold}{x}{bold}' for x in (f'Part {n}', *[value]*len(columns))) + ' |\n'
        folder = self.project/'benchmarks'
        (folder/'AUDIT-23.md').write_text(head + row(23, 'old'))
        (folder/'AUDIT-23-25.md').write_text(
            head + row(23, 'new') + row(25, 'x', '**') + '\n## Ranked savings\n\n| # | Change | Where | Evidence | Effort |\n|---|---|---|---|---|\n'
            '| 1 | One voice job at a time | Runner | 3 min per film | Small |\n')
        self.assertEqual(self.run_cli('metrics', '--audit', '26', '--against', '23-25').returncode, 0)
        text = (self.tmp/'cache/audit-26/report.md').read_text()
        table = text.partition(head.splitlines()[0])[2].splitlines()[2:5]
        self.assertEqual(table[:2], [row(23, 'new').strip(), row(25, 'x').strip()])
        self.assertTrue(table[2].startswith('| **Part 26** | **12.7** | **10.0** | **9** |'), table[2])
        self.assertIn('| 1 | One voice job at a time | 3 min per film | WRITE | WRITE |', text)
        self.assertIn('**Part 23 could not be measured:** not released yet.', text)

    def test_a_batch_without_any_record_is_an_error(self):
        proc = self.run_cli('metrics', '--audit', '30-31')
        self.assertEqual(proc.returncode, 1)
        self.assertIn('Part 30: not released yet', proc.stdout)
        self.assertEqual(self.run_cli('metrics', '--draft').returncode, 2)
        self.assertEqual(self.run_cli('metrics', '--audit', '26-').returncode, 2)

    def test_the_kickoff_takes_whole_released_batches(self):
        text = f'Audit The Corner Parts 25 to 26, following {self.project}/AUDITING.md.'
        (self.project/'benchmarks/AUDIT-24.md').write_text('Done.\n')
        proc, data = self.run_json('prompt', 'audit')
        self.assertEqual((data['prompt'], data['parts'], data['open']), (text, [25, 26], None))
        (self.project/'benchmarks/AUDIT-25-26.md').write_text('WRITE: why\n')
        self.assertIn('1 WRITE marks are open', self.run_cli('prompt', 'audit', '25-26').stdout)
        proc = self.run_cli('prompt', 'audit')
        self.assertEqual(proc.returncode, 3)
        self.assertIn('no film has been released since the last audit', proc.stdout)
        proc = self.run_cli('prompt', 'audit', '26-28')
        self.assertEqual(proc.returncode, 3)
        self.assertIn('Part 27, Part 28 not released yet\nNEXT corner prompt audit 26\n', proc.stdout)

    def test_a_helper_is_recognised_by_what_it_wraps(self):
        for n, name in ((26, 'axis'), (27, 'clock')):
            (self.tmp/f'archive/corner/part{n}/mix.py').write_text(
                f'import numpy as np\n\n\ndef {name}(n, rate):\n    return np.arange(n) / rate\n\n\ndef design(at):\n    return {name}(at, 2)\n')
        (self.project/'engine').mkdir()
        (self.project/'engine/sound.py').write_text('def axis(n):\n    return n\n')
        text = auditreport.recurring(self.project, Row(parts=[26, 27], films=[Row(n=26), Row(n=27)]))
        self.assertIn('| `axis`, `clock`, `lamp` | 26, 27 | 6 | `np.arange` | `sound.axis` | WRITE |', text)
        self.assertNotIn('design', text)


class Reading(unittest.TestCase):
    def test_every_call_gets_one_purpose(self):
        old = 'RESULT ok cmd=prepare ep=26 secs=200.0 log=/w/checks/cli/prepare-20261214T115000Z.log'
        cases = (
            ('read', 'cat engine/hands.py | head -80; rg -n "def touch" engine'), ('read', 'corner help hands.touching'),
            ('cli', 'corner build 26 prep; tail -5 work/x.log'), ('look', 'ps -eo pid,etimes,comm | head; date'),
            ('look', 'corner prepare 26 --candidate', old), ('probe', "episodes/part26/run -c 'import play; print(play.N)'"),
            ('probe', "python3 - <<'EOF'\nimport numpy as np\nprint(np.pi)\nEOF"), ('listen', 'corner listen a.wav --ask "Which one?"'),
            ('listen', 'corner review 26 --line hook --ask "Is it sad?"'), ('cli', 'corner review 26 --shot hook --sheet'),
            ('edit', 'mkdir -p work'))
        trace = Row(calls=[], shells=[], patches=[])
        for i, (_, cmd, *out) in enumerate(cases):
            trace.calls.append(Row(a=START + i*10, b=START + i*10 + 1, wait=1, round=1, name='exec', src=cmd, out='', images=0, step=None))
            trace.shells.append(Row(a=START + i*10 + .1, b=START + i*10 + 1, round=1, cmd=cmd, rc=0, out=''.join(out)))
        poll = "store('poll',`async id=>tools.write_stdin({session_id:id})`)"
        for src, images in ((poll, 0), ("await eval(load('poll'))(17785)", 0), ("await eval(load('see'))('work/a.jpg')", 1)):
            trace.calls.append(Row(a=START + 900, b=START + 901, wait=1, round=1, name='exec', src=src, out='', images=images, step=None))
        audit.label(trace, [])
        self.assertEqual([c.typ for c in trace.calls], [case[0] for case in cases] + ['edit', 'look', 'frames'])

    def test_work_beside_a_running_job_is_not_a_pure_look(self):
        call = Row(a=5, b=6, wait=1, round=1, name='exec', src='', out='', images=0, step=None)
        trace = Row(calls=[call], shells=[Row(a=5.1, b=6, round=1, cmd='cat engine/hands.py; date', rc=0, out='')], patches=[])
        audit.label(trace, [Row(a=0, b=60, secs=60)])
        self.assertEqual((call.typ, call.also), ('read', True))

    def test_a_claude_session_keeps_its_rounds_steps_and_sleep_apart(self):
        rows = []
        def add(t, role, content, **more):
            rows.append(dict(type=role, timestamp=iso(t), message=dict(role=role, content=content, **more)))
        def reply(t, mid, blocks, stop='tool_use'):
            add(t, 'assistant', blocks, id=mid, model='claude', stop_reason=stop, usage=dict(
                input_tokens=10, cache_read_input_tokens=100, cache_creation_input_tokens=5, output_tokens=7))
        bash = dict(type='tool_use', id='t1', name='Bash', input=dict(command='corner build 25 prep'))
        add(0, 'user', 'Make The Corner Part 25')
        reply(20, 'm1', [dict(type='text', text='Starting.')])
        reply(21, 'm1', [bash])
        add(51, 'user', [dict(type='tool_result', tool_use_id='t1', content='ok')])
        reply(60, 'm2', [dict(type='text', text='Waiting.')], 'end_turn')
        add(300, 'user', '<task-notification>done</task-notification>')
        reply(330, 'm3', [dict(type='text', text='Ready.')], 'end_turn')
        add(3000, 'user', 'I approve it')
        reply(3010, 'm4', [dict(type='text', text='Released.')], 'end_turn')
        path = Path(self.enterContext(tempfile.TemporaryDirectory()))/'x.jsonl'
        path.write_text(''.join(json.dumps(r) + '\n' for r in rows))
        out = claude.trace(path)
        self.assertEqual([round(r.secs) for r in out.rounds], [330, 10])
        self.assertEqual([(s.input, s.cached, s.output) for s in out.steps], [(115, 100, 7)]*4)
        self.assertEqual([(c.think, c.wait) for c in out.calls], [(21, 30)])
        self.assertEqual([a.text for a in out.asks], ['Make The Corner Part 25', 'I approve it'])


class ResourceTimings(unittest.TestCase):
    def test_nested_resource_waits_are_not_counted_twice(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        cli = folder / 'checks/cli'
        cli.mkdir(parents=True)
        run = 'a' * 32
        event = dict(ts=iso(30), cmd='direct', mode='trial', secs=20, result='fail',
                     resources=dict(version=1, id=run, synchronous=True, requested=START+10, completed=START+30,
                                    work_started=START+10, queue_seconds=0, total_seconds=20, execution_seconds=20,
                                    activity=[dict(stage='recognition', queue_seconds=14)]))
        legacy = dict(ts=iso(1), cmd='direct', mode='rehearse 2', secs=4, result='ok')
        interrupted = dict(event, resources=dict(version=1, id='interrupted', requested=START))
        (cli/'events.jsonl').write_text(''.join(json.dumps(e) + '\n' for e in [legacy, event, event, interrupted]) + '{')
        (cli/'verify-1.json').write_text('{"state":"running"}')
        self.assertEqual(audit.verified(folder), [])
        old, job = audit.logged(folder)
        self.assertEqual((old.a, old.b), (START+1, START+5))
        self.assertEqual((job.start, job.b, job.secs, job.queued, job.nested_wait), (START+10, START+30, 20, 0, 14))
        shell = Row(out=f'RESULT fail cmd=direct ep=1 secs=21.0 run={run}', b=job.b, cmd='corner direct 1 trial', round=1)
        self.assertFalse(audit.nested(shell, {job.run}))
        self.assertEqual(audit.nested(shell)[0].kind, 'trial')

    def test_measured_queue_wins_over_log_and_unstarted_job_has_no_work(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        cli = folder / 'checks/cli'
        cli.mkdir(parents=True)
        (cli/'job.log').write_text(f'[{iso(1)}] queued for a slot\n')
        data = dict(version=1, id='one', requested=START, completed=START+30, total_seconds=30,
                    work_started=START+12, execution_seconds=18, queue_seconds=11)
        event = dict(ts=iso(30), cmd='build', mode='look', log='job.log', result='ok', secs=30,
                     stages=dict(drawing=15), resources=data)
        queued = dict(data, id='two', execution_seconds=0, queue_seconds=29)
        del queued['work_started']
        (cli/'events.jsonl').write_text(json.dumps(event)+'\n'+json.dumps(dict(event, result='stopped', resources=queued)))
        done, stopped = audit.logged(folder)
        self.assertEqual((done.queued, done.secs, done.stages['drawing']), (11, 18, 3))
        self.assertEqual((stopped.secs, stopped.start, stopped.b), (0, START+30, START+30))


if __name__ == '__main__':
    unittest.main()
