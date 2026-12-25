"""Planning: the owner's number, one protected brief per number and shared text nobody retypes."""

from concurrent.futures import ThreadPoolExecutor
import os
import unittest

from common import CornerTestCase, TOOLS, contracts, prior, stamped
from cornerctl import briefs, card, series

TEMPLATE = '''# The Corner • Part {{N}} • {{title}}

## This film

### Story

{{Two sentences.}}

### Unresolved

{{What is still open.}}

## How to work

Claim it with `corner fork {{N}}` and work only in `episodes/part{{N}}/`.
'''
FILM = '''## This film

### Story

Marv waits for a bus. It never stops.

### Unresolved

None
'''


class PlanningTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        (self.project/'PROMPT_TEMPLATE.md').write_text(TEMPLATE)
        self.film = self.tmp/'film.md'
        self.film.write_text(FILM)
        self.brief = self.project/'episodes/part26/PROMPT.md'

    def prompt(self, code, *args):
        proc, data = self.run_json('prompt', *args)
        self.assertEqual(proc.returncode, code, data)
        return data

    def save(self, code=0, *args, n=26):
        return self.prompt(code, 'save', n, self.film, *args)

    def test_a_new_brief_is_built_around_the_film_section(self):
        self.assertEqual(self.prompt(0, 'check', 26)['state'], 'free')
        preview = self.save(0, '--title', 'Late Bus', '--dry-run')
        self.assertFalse(self.brief.parent.exists())
        data = self.save(0, '--title', 'Late Bus')
        text = self.brief.read_text()
        self.assertEqual((preview['sha256'], data['state']), (data['sha256'], 'new plan'))
        self.assertEqual(data['sha256'], contracts.sha(self.brief.read_bytes()))
        self.assertTrue(text.startswith('# The Corner • Part 26 • Late Bus\n\n## This film\n\n### Story\n\nMarv waits'))
        self.assertIn('Claim it with `corner fork 26` and work only in `episodes/part26/`.', text)
        self.assertNotIn('{{', text)
        self.assertEqual(self.prompt(0, 'check', 26)['state'], 'planned')
        self.assertEqual(self.prompt(0, 'produce', 26)['brief_sha256'], data['sha256'])
        self.assertEqual(self.run_cli('fork', 26).returncode, 0)
        self.assertEqual((self.project/'episodes/part26/EPISODE.md').read_text(), card.starter(26, 'Late Bus'))
        self.assertEqual(self.prompt(0, 'check', 26)['state'], 'production')
        self.assertEqual(self.brief.read_text(), text)

    def test_unfinished_or_misaddressed_briefs_are_refused(self):
        cases = {
            'the film has no name': (FILM, 2, 'name the film with --title'),
            'placeholder': (FILM.replace('It never stops.', '{{the ending}}'), 3, 'unfinished placeholders {{the ending}}'),
            'half a placeholder': (FILM + '{{later', 3, 'unfinished placeholders {{'),
            'another slot': (FILM + 'See episodes/part25/props.py', 3, 'paths of another episode, episodes/part25'),
            'no number': (FILM + 'See episodes/partN/props.py', 3, 'an episode path without its number'),
            'retired layout': (FILM + 'See next/SCRIPT.md', 3, 'the retired layout'),
            'empty section': (FILM.replace('None', ''), 3, 'nothing is written under "### Unresolved"'),
        }
        for name, (text, code, reason) in cases.items():
            with self.subTest(name):
                self.film.write_text(text)
                data = self.save(code, *([] if code == 2 else ['--title', 'Late Bus']))
                self.assertIn(reason, data['errors'][0])
                self.assertFalse(self.brief.parent.exists())

    def test_shared_text_cannot_drift_unnoticed(self):
        data = self.save(0, '--title', 'Late Bus')
        for text, reason in ((self.brief.read_text().replace('work only in', 'work anywhere near'), 'was changed'),
                             (FILM, 'needs one "## This film" section'),
                             (self.brief.read_text().split('\n<!--')[0], 'not written by corner prompt save')):
            with self.subTest(reason):
                kept = self.brief.read_text()
                self.brief.write_text(text)
                self.assertIn(reason, ' '.join(self.prompt(1, 'check', 26)['problems']))
                self.prompt(3, 'produce', 26)
                self.brief.write_text(kept)
        self.brief.write_text(self.brief.read_text().replace('It never stops.', 'It stops.')
                              .replace('Late Bus', 'Last Bus'))
        self.assertEqual(self.prompt(0, 'check', 26)['problems'], [])
        (self.project/'PROMPT_TEMPLATE.md').write_text(TEMPLATE + '\nStop at the review movie.\n')
        self.assertIn('older than PROMPT_TEMPLATE.md', ' '.join(self.prompt(0, 'check', 26)['cautions']))
        self.prompt(0, 'produce', 26)
        digest = contracts.sha(self.brief.read_bytes())
        self.film.write_text(self.brief.read_text())
        self.assertNotEqual(data['sha256'], digest)
        self.assertEqual(self.save(0, '--replace', digest)['cautions'], [])
        text = self.brief.read_text()
        self.assertIn('Stop at the review movie.', text)
        self.assertIn('Part 26 • Last Bus', text)
        self.assertEqual(text.count('It stops.'), 1)

    def test_a_preview_is_refused_where_the_save_would_be(self):
        self.assertIn('has no brief to replace', self.save(3, '--title', 'Late Bus', '--replace', '0'*64, '--dry-run')['errors'][0])
        first = self.save(0, '--title', 'Late Bus')['sha256']
        before = self.brief.read_bytes()
        for options, reason in (((), 'already has a brief'), (('--replace', '0'*64), 'the brief changed since you read it')):
            for preview in ((), ('--dry-run',)):
                self.assertIn(reason, self.save(3, *options, *preview)['errors'][0])
        self.assertFalse(self.save(0, '--replace', first, '--dry-run')['written'])
        self.assertEqual(self.brief.read_bytes(), before)

    def test_a_film_in_production_revises_its_own_half(self):
        first = self.save(0, '--title', 'Late Bus')['sha256']
        self.assertEqual(self.run_cli('fork', 26).returncode, 0)
        old = self.brief.read_text()
        (self.project/'PROMPT_TEMPLATE.md').write_text(TEMPLATE.replace('work only in', 'stay inside'))
        self.film.write_text(FILM.replace('It never stops', 'It stops for Gus'))
        self.assertIn('--replace', self.save(3)['errors'][0])
        self.assertFalse(self.save(0, '--replace', first, '--dry-run')['written'])
        self.assertEqual(self.brief.read_text(), old)
        data = self.save(0, '--replace', first)
        self.assertEqual((data['state'], data['next']), ('revision', ['corner status 26 --resume']))
        new = self.brief.read_text()
        self.assertEqual(briefs.MARK.sub('', new), briefs.MARK.sub('', old).replace('It never stops', 'It stops for Gus'))
        self.assertEqual((self.brief.parent/f'checks/briefs/{first[:12]}.md').read_text(), old)
        self.assertEqual(self.prompt(0, 'check', 26)['problems'], [])
        approval = self.brief.parent/'checks/release/approval.json'
        approval.parent.mkdir(parents=True)
        approval.write_text('{}')
        self.assertIn('release already started', self.save(3, '--replace', data['sha256'])['errors'][0])

    def test_a_revision_names_the_brief_it_replaces(self):
        first = self.save(0, '--title', 'Late Bus')
        self.film.write_text(FILM.replace('never stops', 'finally stops'))
        refused = self.save(3, '--title', 'Late Bus')
        self.assertIn(first['sha256'], refused['errors'][0])
        self.assertIn('since you read it', self.save(3, '--replace', '0'*64)['errors'][0])
        self.assertIn('never stops', self.brief.read_text())
        plan = self.prompt(0, 'plan', 26)
        self.assertEqual(plan['state'], 'planned')
        self.assertIn(f'--replace {first["sha256"]}', ' '.join(plan['summary']))
        second = self.save(0, '--replace', first['sha256'])
        self.assertEqual(second['state'], 'revision')
        self.assertIn('Part 26 • Late Bus', self.brief.read_text())
        self.assertIn('since you read it', self.save(3, '--replace', first['sha256'])['errors'][0])
        self.assertIn('no brief to replace', self.save(3, '--replace', first['sha256'], n=27)['errors'][0])

    def test_a_picked_script_leads_into_planning(self):
        self.assertEqual(self.prompt(0, 'write')['prompt'],
                         f'Write new Corner episodes with me, following {self.project}/WRITING.md.')
        self.assertNotIn('scripts', self.prompt(0, 'plan', 26)['prompt'])
        script = self.project/'scripts/part26.md'
        script.parent.mkdir()
        script.write_text('# Late Bus\n\nGus: We live here now.\n')
        self.assertIn(f'draft script is saved in {script}.', self.prompt(0, 'plan', 26)['prompt'])
        self.assertIn(f'waits for planning in {script}', ' '.join(self.prompt(0, 'check', 26)['summary']))
        self.assertNotIn('scripts', self.prompt(0, 'plan', 27)['prompt'])
        self.save(0, '--title', 'Late Bus')
        for command in ('plan', 'check'):
            data = self.prompt(0, command, 26)
            self.assertNotIn(str(script), data.get('prompt', '') + ' '.join(data['summary']))

    def test_two_planners_of_one_number(self):
        films = []
        for name in ('Marv', 'Gus'):
            films.append(self.tmp/f'{name}.md')
            films[-1].write_text(FILM.replace('Marv', name))
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda p: self.run_cli('prompt', 'save', 26, p, '--title', p.stem), films))
        self.assertEqual(sorted(p.returncode for p in results), [0, 3])
        winner = films[[p.returncode for p in results].index(0)].stem
        self.assertIn(f'Part 26 • {winner}', self.brief.read_text())
        self.assertIn(f'{winner} waits', self.brief.read_text())
        self.assertEqual([p.name for p in self.brief.parent.iterdir()], ['PROMPT.md'])

    def test_planning_never_touches_a_number_in_use(self):
        prior(self.project, 25)
        stamped(self.project, 26)
        (self.project/'episodes/part27').mkdir()
        (self.project/'episodes/part27/idea.txt').write_text('mine')
        (self.project/'episodes/part28').mkdir()
        self.assertEqual([series.state(self.project, n)[0] for n in range(25, 30)],
                         ['released', 'production', 'taken', 'free', 'free'])
        for n, hint in ((25, 'corner status 25'), (26, 'corner status 26 --resume'), (27, 'corner status 27')):
            with self.subTest(n):
                self.assertEqual(self.save(3, '--title', 'Late Bus', n=n)['next'], [hint])
                self.assertEqual(self.prompt(3, 'plan', n)['next'], [hint])
        self.assertFalse((self.project/'episodes/part26/PROMPT.md').exists())
        self.save(0, '--title', 'Late Bus', n=28)
        self.assertEqual((self.project/'episodes/part27/idea.txt').read_text(), 'mine')

    def test_missing_references_are_pointed_out_not_blocked(self):
        prior(self.project, 25)
        self.film.write_text(FILM + 'Listen to films/part25.mp4, films/part9.mp4 and /workspace/no-such-song.wav.\n')
        data = self.save(0, '--title', 'Late Bus')
        self.assertEqual(data['cautions'], ['not found on this machine films/part9.mp4, /workspace/no-such-song.wav'])

    def test_status_and_help_leave_the_number_to_the_owner(self):
        prior(self.project, 25)
        text = self.run_cli('status').stdout + self.run_cli('status', '--brief').stdout
        self.assertIn('The owner names the next part', text)
        self.assertNotIn('26', text)
        self.save(0, '--title', 'Late Bus')
        self.assertIn('in progress: corner status 26', self.run_cli('status', 25).stdout)
        self.assertIn('planned', self.run_cli('status').stdout.splitlines()[0])
        stamped(self.project, 31)
        proc = self.run_cli('status')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('26, 31', proc.stdout)

    @unittest.skipUnless(os.geteuid() == 0, 'ownership needs root')
    def test_a_brief_belongs_to_the_project_owner(self):
        (self.project/'episodes').mkdir()
        os.chown(self.project/'episodes', 1234, 1234)
        self.save(0, '--title', 'Late Bus')
        for path in (self.brief, self.brief.parent):
            info = path.stat()
            self.assertEqual((info.st_uid, info.st_gid), (1234, 1234))
        self.assertEqual(self.brief.stat().st_mode & 0o777, 0o644)

    def test_the_live_template_can_be_filled_in(self):
        root = TOOLS.parents[1]/'corner'
        intro, film, shared = briefs.template(root)
        self.assertIn('{{title}}', intro)
        self.assertEqual(set(briefs.re.findall(r'\{\{.*?\}\}', shared)), {'{{N}}'})
        names = list(briefs.sections(film))
        self.assertTrue(names)
        body = briefs.FILM + ''.join(f'\n\n### {name}\n\nSomething decided.' for name in names)
        text = briefs.compose(root, 26, 'Late Bus', body)
        self.assertEqual((briefs.problems(text, 26), briefs.cautions(root, 26, text)), ([], []))
        self.assertLessEqual(len(text.encode()), 10240)


if __name__ == '__main__':
    unittest.main()
