"""corner release N --preflight and corner explain: catch drift before the gate."""

import json
import subprocess
import unittest

from common import CornerTestCase
from cornerctl.repairs import CATALOGUE
import episode


def fixes_in(text):
    return [line.split('fix: ', 1)[1] for line in text.splitlines() if 'fix: ' in line]


class PreflightTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project, 14)
        self.sha = episode.sha(self.project / 'episodes/part14/candidate.mp4')

    def release_lib(self):
        import sys
        from common import TOOLS
        sys.path.insert(0, str(TOOLS))
        from cornerctl import releaselib
        return releaselib.load({'project': {'release_tool': str(TOOLS / 'release/corner-release')}})

    def preflight(self, *extra):
        return self.run_cli('release', '14', '--preflight', *extra)

    def test_clean_candidate_passes_and_points_to_gate(self):
        proc = self.preflight()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('preflight part 14 ok: 0 problems, 0 warnings', lines[0])
        self.assertIn(f'candidate {self.sha[:12]}', lines[0])
        self.assertIn(f'NEXT corner gate 14 --sha {self.sha}', proc.stdout)
        self.assertIn('RESULT ok cmd=release ep=14', lines[-1])
        self.assertIn('preflight=ok', lines[-1])

    def snapshot(self):
        return sorted((p.relative_to(self.project).as_posix(), p.stat().st_size,
                       p.stat().st_mtime_ns) for p in self.project.rglob('*'))

    def test_preflight_and_explain_are_read_only(self):
        episode.add_bytecode(self.project)
        (self.project / 'engine/rig.py').write_text('SPINE = 4\n')
        before = self.snapshot()
        self.assertEqual(self.preflight().returncode, 1)
        self.run_cli('explain', 'engine-stale', '--episode', '14')
        self.assertEqual(before, self.snapshot())

    def test_engine_bytecode_needs_no_repair(self):
        files = episode.add_bytecode(self.project, record=False)
        proc, data = self.run_json('release', '14', '--preflight')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(data['preflight']['findings'], [])
        self.assertIn('2 bytecode files under engine/, which no check or release counts', data['preflight']['notes'])
        self.assertEqual(data['next'], [f'corner gate 14 --sha {self.sha}'])
        self.assertTrue(all(path.is_file() for path in files))

    def test_release_tool_accepts_what_preflight_passes(self):
        episode.add_bytecode(self.project, record=True)
        lib = self.release_lib()
        project = lib.paths.Project(self.project, 14)
        record = json.loads((self.project / 'episodes/part14/checks/candidate-engine.json')
                            .read_text())
        sources = {k: v for k, v in record.items() if not lib.paths.is_cache(k)}
        self.assertEqual(lib.paths.tree_hashes(project.root / 'engine'), sources)

    def test_an_engine_edit_names_its_owner_first_and_then_the_rebuild(self):
        (self.project / 'engine/rig.py').write_text('SPINE = 4\n')
        proc = self.preflight()
        self.assertEqual(proc.returncode, 1)
        self.assertIn('FAIL engine-stale: 1 engine source files changed after the candidate: '
                      'engine/rig.py changed', proc.stdout)
        look = f'git -C {self.project} status --short -- engine kit library ../tools/corner'
        self.assertIn('FAIL uncommitted-shared: shared files have uncommitted changes: engine/rig.py', proc.stdout)
        self.assertIn('fix: corner prepare 14 --candidate', proc.stdout)
        self.assertIn(f'NEXT {look}, then corner release 14 --preflight', proc.stdout)
        shown = subprocess.run(look.split(), capture_output=True, text=True)
        self.assertEqual(shown.stdout.split(), ['M', 'engine/rig.py'], shown.stderr)
        self.assertIn('NEXT ' + look, self.gate().stdout)
        episode.commit(self.project, 'engine')
        proc, data = self.run_json('release', '14', '--preflight')
        found = {f['key']: f for f in data['preflight']['findings']}
        self.assertEqual(set(found), {'direction-stale', 'engine-stale', 'uncommitted-own', 'production-stale'})
        self.assertEqual(found['uncommitted-own']['message'],
                         'engine/rig.py changed since the last preparation, run corner prepare 14')
        self.assertEqual(data['next'], ['corner prepare 14 --candidate'])

    def test_sidecar_format_is_caught(self):
        (self.project / 'episodes/part14/candidate.sha256').write_text(f'{self.sha} candidate.mp4\n')
        proc = self.preflight()
        self.assertEqual(proc.returncode, 1)
        self.assertIn('FAIL sidecar-format', proc.stdout)

    def test_named_sha_must_match(self):
        proc = self.preflight('--sha', 'a' * 64)
        self.assertEqual(proc.returncode, 1)
        self.assertIn('FAIL sha-mismatch', proc.stdout)
        ok = self.preflight('--sha', self.sha)
        self.assertEqual(ok.returncode, 0, ok.stdout)

    def gate(self):
        return self.run_cli('gate', 14, '--sha', self.sha)

    def test_gate_names_the_movie_and_leaves_the_decision_to_the_owner(self):
        before = self.snapshot()
        proc = self.gate()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(f'PASS {self.sha}', proc.stdout)
        self.assertIn('Only their clear yes to this SHA-256 allows a release', proc.stdout)
        self.assertIn(f'End with the line they can send back: approve part14 {self.sha}', proc.stdout)
        self.assertEqual(before, self.snapshot())
        self.assertFalse((self.part/'checks/release').exists())

    def test_gate_names_study_folders_that_would_fill_the_archive(self):
        def gate():
            proc = self.run_cli('gate', '14', '--sha', self.sha)
            self.assertEqual(proc.returncode, 0, proc.stdout)
            return proc.stdout
        for name, size in (('checks/encore', 60), ('checks/voices', 40), ('work/trials', 90)):
            (self.part/name).mkdir(parents=True)
            with (self.part/name/'take.wav').open('wb') as take:
                take.truncate(size << 20)
        self.assertIn('The archive would keep checks/encore (60.0 MiB). Trials nobody needs later can move to '
                      'episodes/part14/work/ first', gate())
        (self.part/'checks/encore').rename(self.part/'work/encore')
        self.assertNotIn('The archive would keep', gate())

    def test_a_blocked_place_for_old_files_is_known_before_the_approval(self):
        (self.tmp/'discard').write_text('not a folder')
        proc, data = self.run_json('release', '14', '--preflight')
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertEqual([f['key'] for f in data['preflight']['findings']], ['no-place'])
        self.assertIn('discard/corner has to be a plain folder on the same disk as the film', proc.stdout)
        self.assertIn('NEXT stop, tell the owner which folder is a link, a file or on another disk',
                      self.preflight().stdout)

    def test_card_notes_and_packet_must_describe_this_movie(self):
        cases = [('EPISODE.md', 'Ending • a fact', 'Ending • TODO', 'card-unfinished', 'Ending is unfinished'),
                 ('checks/review-notes.txt', self.sha, 'b'*64, 'notes-missing', f'under "## Candidate {self.sha}"'),
                 ('checks/review-packet.md', '3 frames', '4 frames', 'packet-stale', 'corner evidence 14 --packet')]
        for name, old, new, key, says in cases:
            with self.subTest(name):
                path = self.part/name
                text = path.read_text()
                self.assertIn(old, text)
                path.write_text(text.replace(old, new))
                proc = self.preflight()
                self.assertEqual(proc.returncode, 1, proc.stdout)
                self.assertIn('FAIL ' + key, proc.stdout)
                self.assertIn(says, proc.stdout)
                refused = self.gate()
                self.assertEqual(refused.returncode, 3, refused.stdout)
                self.assertIn(key, refused.stdout)
                path.write_text(text)
        self.assertEqual(self.gate().returncode, 0)

    def test_packet_command_repairs_the_page_and_keeps_older_notes(self):
        notes = self.part/'checks/review-notes.txt'
        notes.write_text(f'## Candidate {"c"*64}\nThe old cut dragged.\n')
        (self.part/'checks/review-packet.md').unlink()
        proc, data = self.run_json('evidence', 14, '--packet')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(data['packet']['candidate']['sha256'], self.sha)
        self.assertIn('The old cut dragged.', notes.read_text())
        self.assertTrue(notes.read_text().endswith(f'\n## Candidate {self.sha}\n'))
        self.assertIn('notes-missing', self.gate().stdout)
        with notes.open('a') as out:
            out.write('Reads well now.\n')
        self.assertEqual(self.gate().returncode, 0)

    def test_a_line_with_only_a_long_pause_is_named_everywhere(self):
        for command in (('status', 14, '--resume'), ('evidence', 14), ('review', 14, '--speech', '--dry-run')):
            proc = self.run_cli(*command)
            self.assertEqual(proc.returncode, 0, proc.stdout)
            self.assertRegex(proc.stdout, r'quiet .*400 ms internal pause')
        page = (self.part/'checks/review-packet.md').read_text()
        self.assertIn('- quiet: "Well. No." (400 ms internal pause)', page)

    def test_edited_evidence_makes_the_packet_and_the_gate_stale(self):
        path = self.part/'checks/checks.json'
        path.write_text(path.read_text() + ' ')
        proc = self.gate()
        self.assertEqual(proc.returncode, 3)
        self.assertIn('production-stale', proc.stdout)

    def test_no_candidate_is_one_finding_and_notes_are_filled(self):
        (self.project / 'episodes/part14/candidate.mp4').unlink()
        (self.project / 'episodes/part14/candidate.sha256').unlink()
        (self.part / 'opening.py').unlink()
        proc, data = self.run_json('release', '14', '--preflight')
        self.assertEqual(proc.returncode, 1)
        keys = [f['key'] for f in data['preflight']['findings']]
        self.assertEqual(keys, ['candidate-missing', 'review-missing'])
        review = data['preflight']['findings'][1]
        self.assertNotIn('fixes', review)
        self.assertIn('episodes/part14/release.toml', review['note'])

    def test_released_episode(self):
        episode.mark_released(self.project, 14, self.sha)
        proc = self.preflight()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('preflight part 14: already released', proc.stdout)
        self.assertIn('preflight=released', proc.stdout)

    def test_a_number_without_a_film_has_nothing_to_release(self):
        for extra in (['--preflight'], ['--status'], ['--sha', self.sha]):
            proc = self.run_cli('release', '15', *extra)
            self.assertEqual(proc.returncode, 3)
            self.assertIn('Part 15 is free, so there is nothing to release', proc.stdout)
            self.assertIn('NEXT corner prompt plan 15', proc.stdout)

    def test_preflight_rejects_release_flags(self):
        proc = self.run_cli('release', '14', '--preflight', '--from', 'verify')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('--preflight takes only N and an optional --sha', proc.stdout)

    def test_json_preflight(self):
        episode.add_bytecode(self.project, record=False)
        (self.project / 'engine/rig.py').write_text('SPINE = 4\n')
        proc, data = self.run_json('release', '14', '--preflight')
        self.assertEqual(proc.returncode, 1)
        self.assertFalse(data['ok'])
        found = [(f['key'], f['level']) for f in data['preflight']['findings']]
        self.assertEqual(found, [('direction-stale','fail'),('engine-stale','fail'),
                                 ('uncommitted-shared','fail'),('production-stale','fail')])
        self.assertTrue(all(f['fixes'] for f in data['preflight']['findings']))


class ExplainTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project, 14)

    def test_catalogue_when_empty(self):
        proc = self.run_cli('explain')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('known failures; corner explain KEY --episode N', proc.stdout)
        for entry in CATALOGUE:
            self.assertIn(entry.key, proc.stdout)
        self.assertLessEqual(len(proc.stdout.strip().splitlines()), 15)
        self.assertEqual(field(proc.stdout, 'known'), str(len(CATALOGUE)))

    def test_key_without_episode_gives_templates(self):
        proc = self.run_cli('explain', 'engine-stale')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('engine-stale: the shared engine changed after this movie was made', proc.stdout)
        self.assertIn('cause: ', proc.stdout)
        self.assertIn('fix: corner prepare N --candidate', proc.stdout)
        self.assertIn('note: --episode N checks the film', proc.stdout)
        self.assertIn('match=engine-stale', proc.stdout)
        self.assertIsNone(field(proc.stdout, 'live'))

    def test_error_text_with_episode_checks_live(self):
        (self.project / 'engine/rig.py').write_text('SPINE = 4\n')
        text = ('RESULT refused cmd=corner-release ep=14 step=promote '
                'ERROR the live engine changed after the candidate was reviewed')
        proc = self.run_cli('explain', text)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('engine-stale: ', proc.stdout)
        self.assertIn('now: Part 14 is in production • rules directed-v1 • movie ', proc.stdout)
        self.assertIn('live: 1 engine source files changed after the candidate: engine/rig.py changed', proc.stdout)
        self.assertIn(f'fix: git -C {self.project} status --short -- engine', proc.stdout)
        self.assertIn('so never revert it', proc.stdout)
        self.assertIn('live=yes', proc.stdout)

    def test_nothing_is_repaired_when_the_live_check_passes(self):
        episode.add_bytecode(self.project, record=True)
        proc = self.run_cli('explain', 'ERROR the live engine changed after the candidate '
                            'was reviewed', '--episode', '14')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('live: not the case now, that check passes', proc.stdout)
        self.assertEqual(fixes_in(proc.stdout), ['corner status 14'])
        self.assertIn('note: Nothing to repair here. Run the command that failed again.', proc.stdout)
        self.assertIn('live=no', proc.stdout)

    def test_stdin(self):
        proc = self.run_cli('explain', '-', input='FAIL prepare: shared files have uncommitted changes: engine/a.py\n')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('match=uncommitted-shared', proc.stdout)

    def test_no_match(self):
        proc, data = self.run_json('explain', 'the quick brown fox')
        self.assertEqual(proc.returncode, 0)
        self.assertIsNone(data['match'])
        self.assertIn('no known cause matches this text', data['summary'][0])


def field(text, name):
    for token in text.strip().splitlines()[-1].split():
        if token.startswith(name + '='):
            return token[len(name) + 1:]
    return None


if __name__ == '__main__':
    unittest.main()
