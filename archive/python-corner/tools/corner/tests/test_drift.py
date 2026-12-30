"""Instructions that no longer match the code: commands, paths, links, repairs, the sample film and the code map.

Everything here reads. Nothing is forked, rendered, recorded or sent.
"""
import argparse
import ast
from functools import cache
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import unittest

from common import TOOLS, VENV_PY, CornerTestCase, stamped
sys.path.insert(0, str(TOOLS/'release'))
from cornerctl import briefs, contracts, recovery, repairs
from cornerctl.cli import _extract_globals, make_parser
from cornerctl.commands import SPECS, get, prompt, release
from cornerctl.errors import CornerError, UsageError
from cornerctl.saves import STEPS
from cornerrelease.cli import parser as release_parser

ROOT = TOOLS.parents[1]
CORNER = ROOT/'corner'
GUIDES = [p for p in (ROOT/'README.md', *sorted(CORNER.glob('*.md')), *sorted((CORNER/'history').glob('*.md')),
                      TOOLS/'README.md', ROOT/'tools/video_check.md', ROOT/'archive/README.md') if p.is_file()]
SOURCES = [p for folder in (TOOLS/'cornerctl', TOOLS/'release/cornerrelease', CORNER/'engine', TOOLS/'templates/directed-v1')
           for p in sorted(folder.rglob('*.py'))] + [ROOT/'tools/video_check.py', CORNER/'repo_map.py']
SHA = 'a'*64
WORDS = dict(N='26', SHA=SHA, ID='hook', STEP='prep', FILE='film.md', MOVIE='old.mp4', KEY='engine-stale', COMMAND='verify')
ARGUMENT = re.compile(r'--?[a-z][\w-]*(=\S+)?|\d[\w.,:+-]*|[0-9a-f]{64}|@?[\w./-]*[./][\w./@-]+|-')


def modes():
    """What each command takes besides numbers, files and flags."""
    build = re.findall(r'^  ([a-z|-]+)\)', contracts.install('build.sh', 26).decode(), re.M)
    parser = make_parser('prompt')._subparsers._group_actions[0].choices['prompt']
    kinds = next(a for a in parser._actions if a.dest == 'kind').choices
    reference = make_parser('reference')._subparsers._group_actions[0].choices['reference']
    actions = next(a for a in reference._actions if a.dest == 'action').choices
    direct = re.findall(r"'([a-z]+)'", re.search(r'choices=\(([^)]*)\)', (TOOLS/'cornerctl/commands/direct.py').read_text())[1])
    return dict(build={m for group in build for m in group.split('|')}, prompt=set(kinds), direct=set(direct),
                save=set(STEPS), reference=set(actions), help=set(SPECS), explain=set(repairs.BY_KEY))


def valued(name):
    """The flags of a command that take a value."""
    if name == 'release':
        return {'--sha', '--from', '--until', '--scratch', '--project'}
    found, parsers = set(), [make_parser(name)._subparsers._group_actions[0].choices[name]]
    for one in parsers:
        for action in one._actions:
            if isinstance(action, argparse._SubParsersAction):
                parsers += action.choices.values()
            elif action.option_strings and action.nargs != 0:
                found.update(action.option_strings)
    return found


MODES = modes()
VALUES = {name: valued(name) for name in SPECS}


def parse(command):
    """One full command line through the parser that reads it in real use. Raises what the user would see."""
    words = shlex.split(command)
    assert words[0] == 'corner' and words[1] in SPECS, command
    name, rest = words[1], words[2:]
    known = MODES.get(name)
    if name in ('build', 'direct', 'prompt', 'save', 'reference') and rest:
        chosen = [w for w in rest if not w.startswith('-') and not w[:1].isdigit()][:1]
        if chosen and chosen[0] not in known:
            raise UsageError(f'corner {name} has no {chosen[0]}')
    if name == 'release':
        if '--preflight' in rest:
            return release._preflight_args([w for w in rest if w != '--json'])
        stderr, sys.stderr = sys.stderr, open(os.devnull, 'w')
        try:
            return release_parser().parse_args(rest)
        except SystemExit:
            raise UsageError(f'corner-release refuses {command}') from None
        finally:
            sys.stderr.close()
            sys.stderr = stderr
    return make_parser(name).parse_args(_extract_globals(words[1:])[0])


def mentions(text):
    """The Corner commands inside a sentence, as far as their words are commands. A bare name is not one."""
    text = re.sub(r'<[^<>\n]*sha[^<>\n]*>', SHA, text, flags=re.I)
    for found in re.finditer(r'\bcorner ([a-z]+)\b(?![-/])(?=((?: +(?:"[^"\n]*"|\S+))*))', text):
        name, words = found[1], []
        if name not in SPECS:
            continue
        value = False
        for word in re.findall(r'"[^"\n]*"|\S+', found[2]):
            bare = word if word.startswith(('"', "'")) else word.strip('[]').rstrip('.,;:)\'"`')
            bare = WORDS.get(bare, bare)
            if not (value or word.startswith('"') or ARGUMENT.fullmatch(bare) or bare in MODES.get(name, ())
                    or bare in WORDS.values()):
                break
            value = bare in VALUES[name]
            words.append(bare)
            if bare != word.strip('[]') and word.strip('[]') not in WORDS:
                break
        if words:
            yield ' '.join(['corner', name, *words])


PLAUSIBLE = (
    (r'--[a-z-]+$', '', ''),
    (r'corner (build|save) \S+ $', '', 'prep'),
    (r'corner direct \S+ $', '', 'takes'),
    (r'corner explain $', '', 'engine-stale'),
    ('', r'\bkey|\[.key.\]', 'engine-stale'),
    (r'part$|Part $|corner \w+ $|ep=$', '', '26'),
    ('', r'\[:12\]', SHA[:12]),
    ('', r'\bNOTES\b', 'review-notes.txt'),
    ('', r'\bPAGE\b', 'review-packet.md'),
    ('', r'master_rel', 'films/part26.mp4'),
    ('', r'relative|part_rel|out_rel', 'episodes/part26'),
    ('', r'\b(n|part|episode|ep_num|k)\b', '26'),
    ('', r'\bsha|recorded|actual|approved|digest', SHA),
    ('', r'name|path|rel|target|listed|item|wrapper|script', 'episodes/part26/run'),
    ('', '', '26'),
)


def shown(node):
    """A string or f-string as somebody would see it, with plausible values."""
    if isinstance(node, ast.Constant):
        text = node.value
        for name, value in dict(n='26', slot='episodes/part26', root='/w', ep='26').items():
            text = text.replace('{%s}' % name, value)
        return text
    out = []
    for part in node.values:
        if isinstance(part, ast.Constant):
            out.append(part.value)
            continue
        code = ast.unparse(part.value)
        out.append(next(value for before, inside, value in PLAUSIBLE
                        if re.search(before, ''.join(out)) and re.search(inside, code)))
    return ''.join(out)


@cache
def strings():
    """(file, line, text) for every string in the live code, f-strings with plausible values filled in."""
    rows = []
    for path in SOURCES:
        text = path.read_text().replace('@N@', '26')
        tree = ast.parse(text)
        inner = {id(c) for n in ast.walk(tree) if isinstance(n, ast.JoinedStr) for c in ast.walk(n) if c is not n}
        for node in ast.walk(tree):
            if id(node) not in inner and (isinstance(node, ast.JoinedStr)
                                          or isinstance(node, ast.Constant) and isinstance(node.value, str)):
                rows.append((path.relative_to(ROOT).as_posix(), node.lineno, shown(node)))
    return rows


class Commands(unittest.TestCase):
    def check(self, command, where):
        with self.subTest(command, where=where):
            try:
                parse(command)
            except CornerError as exc:
                words = command.split()
                if not (len(words) == 3 and words[2] in MODES.get(words[1], ()) and 'are required' in str(exc)):
                    self.fail(f'{where}: {command}: {exc}')

    def test_a_wrong_command_is_noticed(self):
        for command in ('corner build 26 candidat', 'corner review 26 --shets', 'corner reference seed', 'corner build 26',
                        'corner release 26 --from nowhere', 'corner release 26 --preflight --detach', 'corner save 26 all',
                        'corner prompt release 26', 'corner verify', 'corner direct 26 record'):
            with self.subTest(command), self.assertRaises(UsageError):
                parse(command)
        self.assertEqual(list(mentions('then run corner build N prep, or corner explain engine-stale --episode 26.')),
                         ['corner build 26 prep', 'corner explain engine-stale --episode 26'])
        self.assertEqual(list(mentions('ask with corner review 26 --line song --ask "Is it <sha>?", corner status')),
                         ['corner review 26 --line song --ask "Is it ' + SHA + '?"'])
        self.assertEqual(list(mentions('corner build N nonsense')), ['corner build 26'])

    def test_every_help_example_runs_through_its_real_parser(self):
        count = 0
        for name in SPECS:
            for example, _ in get(name).EXAMPLES:
                for command in example.replace('<sha>', SHA).split(' | '):
                    self.check(command, f'corner help {name}')
                    count += 1
        self.assertGreater(count, 100)

    def test_every_command_in_a_message_exists(self):
        found = [(command, f'{path}:{line}') for path, line, text in strings() for command in mentions(text)]
        self.assertGreater(len(found), 200)
        for command, where in found:
            self.check(command, where)

    def test_every_command_in_a_guide_exists(self):
        found = []
        for guide in GUIDES:
            text = guide.read_text().replace('{{N}}', 'N')
            for block, span in re.findall(r'^```sh\n(.*?)^```|`([^`\n]+)`', text, re.M | re.S):
                for line in (block or span).splitlines():
                    line = re.sub(r'\s+#.*', '', line).replace('/workspace/archive/python-corner/tools/corner/corner ', 'corner ')
                    if line.startswith('corner '):
                        found.append((' '.join(WORDS.get(w.strip('[]').rstrip('.'), w.strip('[]').replace('...', 'x'))
                                               for w in re.findall(r'"[^"]*"|\S+', line)), guide.relative_to(ROOT).as_posix()))
        self.assertGreater(len(found), 80)
        for command, where in found:
            if command.split()[1] in SPECS and len(command.split()) > 2:
                self.check(command, where)

    def test_retired_commands_are_gone(self):
        old = re.compile(r'corner build \S+ candidate, then|corner reference (seed|compare)|rerun (prep|voices)|next/build\.sh'
                         r'|build\.sh (voices|prep|candidate)|guide-draft|--guides')
        for path, line, text in strings():
            if path != 'tools/corner/cornerctl/briefs.py':
                self.assertNotRegex(text, old, f'{path}:{line}')
        for guide in GUIDES:
            if 'history' not in guide.parts and guide.parent.name != 'archive':
                self.assertNotRegex(guide.read_text(), old, guide)


class Repairs(unittest.TestCase):
    OUTSIDE = {'egl', 'disk', 'module-missing', 'traceback'}
    FROM_THE_SYSTEM = {r"can't open file \S*/run", r'cannot open \S*/run'}
    ELSEWHERE = {r'^FAIL (?:next|SLOT|episodes/part\d+)\b.* time=': ('tools/video_check.py', "'FAIL'} {args.episode} {result} time="),
                 r'state=running': ('tools/corner/cornerctl/runner.py', "('state', 'running')"),
                 r'^(?:ERROR:? )?F[12] ': ('tools/corner/cornerctl/fitness.py', "raise RefusedError(f'{key} {message}')"),
                 r'SLOT/(?:(?:contract|release|verify-inputs)\.toml|EPISODE\.md) is missing':
                     ('tools/corner/cornerctl/contracts.py', "f'{shown(path)} is missing or is not a plain file'")}

    def test_every_pattern_still_matches_something_corner_says(self):
        corpus = '\n'.join(re.sub(r'(?:episodes/part\d+|\bnext)/', 'SLOT/', text) for _, _, text in strings()
                           if not text.startswith('^'))
        for entry in repairs.CATALOGUE:
            if entry.key in self.OUTSIDE:
                continue
            for pattern in entry.patterns:
                if pattern in self.ELSEWHERE:
                    path, text = self.ELSEWHERE[pattern]
                    self.assertIn(text, (ROOT/path).read_text())
                elif pattern not in self.FROM_THE_SYSTEM and not re.search(pattern, corpus, re.I | re.M):
                    with self.subTest(entry.key, pattern=pattern):
                        self.fail('nothing in the live code says this')

    def test_repairs_are_public_commands_and_protect_the_film(self):
        harmful = re.compile(r'\brm\b|\bunlink|git (reset|checkout|restore|stash|clean|revert|commit)|chmod|--force|state\.json'
                             r'|approval\.json|\bmv\b|find .*-delete', re.I)
        for entry in repairs.CATALOGUE:
            commands, note, stop = recovery.advise(entry)
            for text in (*commands, note, stop, entry.cause):
                self.assertNotRegex(text, harmful, entry.key)
            for command in commands:
                with self.subTest(entry.key, command=command):
                    if command.startswith('git '):
                        self.assertRegex(command, r'^git -C \S+ (status --short|diff) -- ')
                    else:
                        parse(command.replace(' N', ' 26'))
            for command in mentions(' '.join([note, stop])):
                parse(command)
        for path, line, text in strings():
            if '/cornerctl/' in path or '/cornerrelease/' in path:
                self.assertNotRegex(text, r'\brm -|git (reset --hard|checkout --|clean|stash)', f'{path}:{line}')

    def test_only_the_release_tool_names_a_probe_that_exists(self):
        from cornerctl.preflight import PROBES
        self.assertEqual({e.probe for e in repairs.CATALOGUE if e.probe} - set(PROBES), set())


class Paths(unittest.TestCase):
    def test_the_installed_starter_files_are_the_templates(self):
        names = {name for name, _, _ in contracts.template_rows()}
        folder = TOOLS/'templates/directed-v1'
        self.assertEqual(names, {p.relative_to(folder).as_posix() for p in folder.rglob('*')
                                 if p.is_file() and '__pycache__' not in p.parts})
        for name in names:
            text = contracts.install(name, 26).decode(errors='replace')
            self.assertNotIn('@N@', text, name)
            for part in re.findall(r'episodes/part(\d+)', text):
                self.assertEqual(part, '26', name)

    def test_full_paths_in_messages_and_guides_exist(self):
        rows = [(f'{path}:{line}', text) for path, line, text in strings()]
        rows += [(g.relative_to(ROOT).as_posix(), g.read_text()) for g in GUIDES]
        checked = 0
        for where, text in rows:
            for name in re.findall(r'(?<![\w./:-])/workspace/[\w./+-]*\w', text):
                if re.search(r'part(N|26)\b|/venv\b|/episodes\b', name):
                    continue
                checked += 1
                self.assertTrue(Path(name).exists(), f'{where} names {name}')
        self.assertGreater(checked, 20)

    def test_links_between_guides_lead_somewhere(self):
        def anchors(path):
            heads = re.findall(r'^#+ +(.+?)\s*$', re.sub(r'^```.*?^```', '', path.read_text(), flags=re.M | re.S), re.M)
            return {re.sub(r'[^\w\- ]', '', h.lower()).replace(' ', '-') for h in heads}
        checked = 0
        for guide in GUIDES:
            text = re.sub(r'^```.*?^```', '', guide.read_text(), flags=re.M | re.S)
            for target in re.findall(r'\]\(([^)\s]+)\)', text):
                if re.match(r'[a-z]+:', target):
                    continue
                name, _, anchor = target.partition('#')
                path = (guide.parent/name).resolve() if name else guide
                checked += 1
                with self.subTest(guide.name, target=target):
                    self.assertTrue(path.exists(), path)
                    if anchor:
                        self.assertIn(anchor, anchors(path))
        self.assertGreater(checked, 40)

    def test_words_quoted_from_the_tools_are_still_what_they_say(self):
        said = '\n'.join(text for _, _, text in strings())
        guide = (CORNER/'DIRECTING.md').read_text()
        for words in ('no audible difference', 'inconclusive', 'cannot tell', 'identical samples', 'Listening unavailable',
                      'What the listener said'):
            self.assertIn(words, guide)
            self.assertIn(words, said)


class Prompts(CornerTestCase):
    def test_kickoffs_name_files_and_commands_that_exist(self):
        for name in ('audit', 'write', 'plan', 'produce', 'iterate', 'release'):
            text = prompt._fill(name, N=26, PARTS='Parts 26 to 28', ROOT=CORNER, SHA=SHA, NOTES='shorter')
            self.assertNotRegex(text, r'\{[A-Z]+\}')
            for path in re.findall(r'/workspace/[\w./-]*\w', text):
                if 'episodes/part26/' not in path:
                    self.assertTrue(Path(path).is_file(), path)
            for command in mentions(text):
                parse(command)
        self.assertIn(SHA, text)

    def test_the_shared_half_of_a_brief_is_complete_and_current(self):
        film = '## This film\n### Story\nTwo men wait for a bus.\n'
        text = briefs.compose(CORNER, 26, 'Late Bus', film)
        self.assertEqual(briefs.problems(text, 26), [])
        found = [command for span in re.findall(r'`([^`\n]+)`', text) for command in mentions(span)]
        self.assertTrue(found)
        for command in found:
            self.assertIn(' 26', command)
            parse(command)


class RunningTime(unittest.TestCase):
    def test_both_guides_give_the_full_range(self):
        for guide in ('CONTRACT.md', 'FILMMAKING.md'):
            with self.subTest(guide=guide):
                text = (CORNER / guide).read_text()
                self.assertIn('50–60 seconds', text)
                self.assertIn('1,500–1,800 frames', text)


class Sample(unittest.TestCase):
    """The small film in DIRECTING.md is there to be copied, so it has to compile as written."""

    @staticmethod
    def blocks():
        text = (CORNER/'DIRECTING.md').read_text()
        files = {}
        for kind, body in re.findall(r'^```(\w+)\n(.*?)^```', text, re.M | re.S):
            if kind == 'python' and (named := re.match(r'"""(\w+\.py)"""', body)):
                files[named[1]] = body
            elif kind == 'python' and 'CAST = {' in body:
                files['craft.py'] = body
            elif kind == 'json':
                files['cues.json' if '"cameras"' in body else 'voices.json'] = body
            elif kind == 'markdown' and body.startswith('**M / '):
                files['SCRIPT.md'] = body
            elif kind == 'markdown' and body.startswith('# Part'):
                files['EPISODE.md'] = body
        return files

    CODE = '''
import json
import numpy as np
import voicebank, directions, registry, soundstage
import blocking, craft, mix, roster, staging
script = voicebank.lines()
scene = directions.read(voicebank.HERE/"cues.json")
events, at = [], 0
for key, (row, reads) in script.items():
    start = row.get("at", at + row.get("gap", 0))
    at = start + 45
    events.append(dict(id=key, speaker=reads[0]["speaker"], text=reads[0]["text"], start=start, end=at,
                       startSample=start*1600, endSample=at*1600, samples=45*1600))
plan = directions.resolve(scene, events)
board = plan[0]
cameras = directions.camera_frames(scene, board)
art = {k: np.zeros((board["frames"], 4)) for k in scene["actors"]}
moves = directions.animate(scene, events, plan, art, directions.COLUMNS, blocking.base)
session = soundstage.Session(events, board["frames"])
mix.design(session)
assert all(session.stems[k].std() > 0 for k in ("atmosphere", "foley"))
assert set(scene["actors"]) == set(registry._registered) == set(roster.order), roster.order
assert len(staging.stop().pack())
assert all(callable(getattr(staging, k)) for k in ("stage", "prepare", "draw"))
print(json.dumps(dict(frames=board["frames"], shots=[s["id"] for s in board["shots"]], cameras=len(cameras),
                      rows=len(moves["actors"]["M"]), lines=[e["text"] for e in events])))
'''

    def test_the_sample_film_compiles_as_written(self):
        import shutil
        import tempfile
        from cornerctl import card, worth
        files = self.blocks()
        self.assertEqual(set(files), {'SCRIPT.md', 'voices.json', 'cues.json', 'blocking.py', 'staging.py', 'mix.py',
                                      'craft.py', 'EPISODE.md'})
        with tempfile.TemporaryDirectory(prefix='corner-test-') as tmp:
            root = Path(tmp)/'corner'
            slot = stamped(root, 26)
            for name, body in files.items():
                (slot/name).write_text(body)
            shutil.copytree(CORNER/'engine', root/'engine', ignore=shutil.ignore_patterns('__pycache__'))
            (root/'library').symlink_to(CORNER/'library')
            env = dict(os.environ, CORNER_SLOT='episodes/part26', CORNER_ENGINE=str(root/'engine'), PYTHONPATH=os.pathsep.join(
                map(str, (TOOLS, root/'engine', slot, root))))
            done = subprocess.run([VENV_PY, '-B', '-P', '-c', self.CODE], cwd=root, env=env, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr[-2000:])
            said = json.loads(done.stdout.splitlines()[-1])
            self.assertTrue(1500 <= said['frames'] <= 1800, said)
            self.assertEqual(said['shots'], ['wait', 'reply', 'home'])
            self.assertEqual({said['cameras'], said['rows']}, {said['frames']})
            self.assertEqual(said['lines'], ['It said four minutes.', 'We live here now.', "Stop's moved, gentlemen."])
            card.final(files['EPISODE.md'], 26, dict.fromkeys(card.GENERATED, 'a fact'))
            self.assertEqual([], worth.missing(card.read(files['EPISODE.md'], 26)[1][worth.LABEL], slot, 26))


class Map(unittest.TestCase):
    def test_the_shared_map_is_current(self):
        done = subprocess.run([VENV_PY, '-B', 'repo_map.py', '--check'], cwd=CORNER, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == '__main__':
    unittest.main()
