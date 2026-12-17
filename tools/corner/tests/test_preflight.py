"""corner release N --preflight and corner explain: catch drift before the gate."""

import json
import subprocess
import unittest

from common import CornerTestCase
import episode


def fixes_in(text):
    return [line.split('fix: ', 1)[1] for line in text.splitlines() if 'fix: ' in line]


class PreflightTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project, 14)
        self.sha = episode.sha(self.project / 'out/part14/candidate.mp4')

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

    def test_engine_bytecode_is_a_warning_and_its_fix_works(self):
        episode.add_bytecode(self.project, record=True)
        proc = self.preflight()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('preflight part 14 ok: 0 problems, 1 warnings', proc.stdout)
        self.assertIn('WARN engine-cache: 2 bytecode files under engine/ (left out of the seal',
                      proc.stdout)
        self.assertNotIn('engine-record-bytecode', proc.stdout)
        self.assertIn(f'NEXT corner gate 14 --sha {self.sha}', proc.stdout)
        fixes = fixes_in(proc.stdout)
        self.assertEqual(len(fixes), 1, proc.stdout)
        done = subprocess.run(['sh', '-c', fixes[0]], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, fixes[0] + done.stderr)
        self.assertFalse((self.project / 'engine/__pycache__').exists())
        again = self.preflight()
        self.assertIn('preflight part 14 ok: 0 problems, 0 warnings', again.stdout)

    def test_release_tool_accepts_what_preflight_passes(self):
        episode.add_bytecode(self.project, record=True)
        lib = self.release_lib()
        project = lib.paths.Project(self.project, 14)
        record = json.loads((self.project / 'out/part14/verification/candidate-engine.json')
                            .read_text())
        sources = {k: v for k, v in record.items() if not lib.paths.is_cache(k)}
        self.assertEqual(lib.paths.tree_hashes(project.root / 'engine'), sources)

    def test_engine_source_edit_is_stale_not_bytecode(self):
        (self.project / 'engine/rig.py').write_text('SPINE = 4\n')
        proc = self.preflight()
        self.assertEqual(proc.returncode, 1)
        self.assertIn('FAIL engine-stale: 1 engine source files changed after the candidate: '
                      'engine/rig.py changed', proc.stdout)
        self.assertIn('git status --short -- engine', proc.stdout)
        self.assertIn('corner build 14 candidate', proc.stdout)
        self.assertNotIn('engine-record-bytecode', proc.stdout)

    def test_sidecar_format_is_caught(self):
        (self.project / 'out/part14/candidate.sha256').write_text(f'{self.sha} candidate.mp4\n')
        proc = self.preflight()
        self.assertEqual(proc.returncode, 1)
        self.assertIn('FAIL sidecar-format', proc.stdout)

    def test_source_hashes_before_promote(self):
        (self.project / 'out/part14/source_hashes.json').write_text('{}')
        proc = self.preflight()
        self.assertEqual(proc.returncode, 1)
        self.assertIn('FAIL sources-premature', proc.stdout)
        self.assertIn('part14/run now switches to the frozen engine', proc.stdout)

    def test_named_sha_must_match(self):
        proc = self.preflight('--sha', 'a' * 64)
        self.assertEqual(proc.returncode, 1)
        self.assertIn('FAIL sha-mismatch', proc.stdout)
        ok = self.preflight('--sha', self.sha)
        self.assertEqual(ok.returncode, 0, ok.stdout)

    def test_missing_guide_draft_is_a_warning(self):
        (self.project / 'out/part14/verification/guide-draft.md').unlink()
        proc = self.preflight()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('ok: 0 problems, 1 warnings', proc.stdout)
        self.assertIn('WARN guide-draft-missing', proc.stdout)

    def test_no_candidate_is_one_finding_and_notes_are_filled(self):
        (self.project / 'out/part14/candidate.mp4').unlink()
        (self.project / 'out/part14/candidate.sha256').unlink()
        (self.part / 'opening.py').unlink()
        proc, data = self.run_json('release', '14', '--preflight')
        self.assertEqual(proc.returncode, 1)
        keys = [f['key'] for f in data['preflight']['findings']]
        self.assertEqual(keys, ['candidate-missing', 'review-missing'])
        review = data['preflight']['findings'][1]
        self.assertNotIn('fixes', review)
        self.assertIn('part14/release.toml', review['note'])

    def test_released_episode(self):
        episode.mark_released(self.project, 14, self.sha)
        proc = self.preflight()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('preflight part 14: already released (all 7 steps recorded)', proc.stdout)
        self.assertIn('preflight=released', proc.stdout)

    def test_missing_episode(self):
        proc = self.run_cli('release', '15', '--preflight')
        self.assertEqual(proc.returncode, 1)
        self.assertIn('FAIL episode-missing: part15/ does not exist', proc.stdout)
        self.assertIn('corner fork 15 --from 14', proc.stdout)

    def test_preflight_rejects_release_flags(self):
        proc = self.run_cli('release', '14', '--preflight', '--from', 'rebuild')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('--preflight takes only N and an optional --sha', proc.stdout)

    def test_json_preflight(self):
        episode.add_bytecode(self.project, record=False)
        (self.project / 'engine/rig.py').write_text('SPINE = 4\n')
        proc, data = self.run_json('release', '14', '--preflight')
        self.assertEqual(proc.returncode, 1)
        self.assertFalse(data['ok'])
        found = [(f['key'], f['level']) for f in data['preflight']['findings']]
        self.assertEqual(found, [('engine-cache', 'warn'), ('engine-stale', 'fail')])
        self.assertTrue(all(f['fixes'] for f in data['preflight']['findings']))


class ExplainTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project, 14)

    def test_catalogue_when_empty(self):
        proc = self.run_cli('explain')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('known failures; corner explain KEY --episode N', proc.stdout)
        self.assertIn('engine-record-bytecode', proc.stdout)
        self.assertLessEqual(len(proc.stdout.strip().splitlines()), 15)
        self.assertIsNotNone(field(proc.stdout, 'known'))

    def test_key_without_episode_gives_templates(self):
        proc = self.run_cli('explain', 'engine-cache')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('engine-cache: bytecode under the live engine/', proc.stdout)
        self.assertIn('cause: ', proc.stdout)
        self.assertIn("fix: cd ", proc.stdout)
        self.assertIn('note: pass --episode N', proc.stdout)
        self.assertIn('match=engine-cache', proc.stdout)

    def test_error_text_with_episode_checks_live(self):
        (self.project / 'engine/rig.py').write_text('SPINE = 4\n')
        text = ('RESULT refused cmd=corner-release ep=14 step=promote '
                'ERROR the live engine changed after the candidate was reviewed')
        proc = self.run_cli('explain', text)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('engine-stale: ', proc.stdout)
        self.assertIn('live part 14: 1 problem(s)', proc.stdout)
        self.assertIn('FAIL engine-stale: 1 engine source files changed after the candidate: '
                      'engine/rig.py changed', proc.stdout)
        self.assertIn(f'fix: cd {self.project} && git status --short -- engine', proc.stdout)
        self.assertIn('live=1', proc.stdout)

    def test_old_part13_error_with_only_bytecode_is_a_warning_now(self):
        episode.add_bytecode(self.project, record=True)
        proc = self.run_cli('explain', 'ERROR the live engine changed after the candidate '
                            'was reviewed', '--episode', '14')
        self.assertIn('live part 14: 1 warning(s)', proc.stdout)
        self.assertIn('WARN engine-cache', proc.stdout)
        self.assertNotIn('FAIL', proc.stdout)

    def test_live_check_reports_clean_episode(self):
        proc = self.run_cli('explain', 'engine-cache', '--episode', '14')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('live: part 14: the engine checks pass now', proc.stdout)

    def test_stdin(self):
        proc = self.run_cli('explain', '-', input='Error: two different video_check copies\n')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('match=checker-copies', proc.stdout)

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
