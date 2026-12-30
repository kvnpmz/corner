"""corner fork N: starter files and identifiers only, never a story, a guess at the number or a needed predecessor."""

import os
import tomllib
import unittest

from common import CornerTestCase, TOOLS, VENV_PY
import episode

WRAPPER = '''#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
o=out/part13
run(){ sh part13/run "$@"; }
run -c 'import roster,registry;assert set(registry._registered)==set("YQ")'
case ${1:-candidate} in
candidate) run part13/cut.py; run part13/play.py "$o/candidate.mp4";;
*) echo "Part 13 wrapper: unknown mode";;
esac
'''

RUN = '''#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/engine:$PWD/part13"
exec /workspace/venv/bin/python3 -B "$@"
'''

RELEASE = '''[episode]
title = "Some Title"

[verify]
checker_shared = ""
video_check = ["sh", "part13/run", "{checker}", "part13", "--root", "{root}", "--force"]
frames = [12, 240]
engine_check = ["sh", "part13/run", "-c", """
assert True
""", "{master}"]

[[verify.reviews]]
name = "gates"
script = "part13/gates.py"
required = true
command = ["sh", "part13/run", "-c", "import json; assert json.load(open('x'))['takes'] == 25"]

[[verify.reviews]]
name = "opening"
script = "part13/opening.py"
required = true
command = ["sh", "part13/run", "part13/opening.py", "{master}"]

[pack]
extra_sources = ["out/part13/clip-0-180.mp4", "out/part13/compare.json"]
iterations = ["01", "02"]

[rebuild]
commands = [["bash", "build_part13.sh"], ["bash", "build_part13.sh", "deep"]]

[notes]
mood = "late"
'''

CONTENT = {
    'part13/SCRIPT.md': '# Corner\n## An episode\n',
    'part13/storyboard/STORYBOARD.md': 'board\n',
    'part13/blocking.json': '{}\n',
    'part13/cameras.json': '{}\n',
    'part13/choreography.py': 'MOVES = []\n',
    'part13/characters/cast.json': '{}\n',
    'part13/test_preflight.py': "print('PASS preflight')\n",
    'part13/gates.py': "print('gates')\n",
}


from common import prior, stamped, contracts
from concurrent.futures import ThreadPoolExecutor
import json
import shutil
import subprocess


class ForkTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.archive=prior(self.project,17)
        self.slot=self.project/'episodes/part18'
        shutil.copytree(TOOLS.parents[1]/'corner/engine',self.project/'engine')

    def fork(self,*args,code=0):
        result,data=self.run_json('fork',18,'--from',17,*args)
        self.assertEqual(result.returncode,code,data)
        return data

    def test_dry_run_writes_nothing(self):
        preview=self.fork('--dry-run')
        self.assertFalse(self.slot.exists())
        self.assertFalse((self.tmp/'locks').exists())
        self.assertEqual(preview['files'],self.fork()['files'])

    def test_fork_copies_wiring_and_renumbers(self):
        self.fork()
        identity=contracts.validate(self.project,18)
        self.assertEqual(identity['contract'],'directed-v1')
        for name,_,ex in contracts.template_rows():
            path=self.slot/name
            self.assertEqual(path.read_bytes(),contracts.install(name,18))
            self.assertEqual(bool(path.stat().st_mode&0o111),ex)

    def test_a_new_film_hears_of_the_ready_made_stage_and_of_earlier_films(self):
        text=self.run_cli('fork',18).stdout
        self.assertIn('corner help "Drawing the scene". Choose the place, the colors and the light to fit this story.',text)
        self.assertIn('corner reference find WORDS',text)

    def test_starting_a_film_leaves_the_shared_map_alone(self):
        shutil.copy(TOOLS.parents[1]/'corner/repo_map.py',self.project/'repo_map.py')
        shutil.copytree(TOOLS/'cornerctl',self.tmp/'tools/corner/cornerctl')
        shutil.copytree(TOOLS/'templates',self.tmp/'tools/corner/templates')
        def run_map(*args):
            return subprocess.run([VENV_PY,'-B','repo_map.py',*args],cwd=self.project,capture_output=True,text=True)
        self.assertEqual(run_map().returncode,0)
        before=(self.project/'REPO_MAP.txt').stat()
        self.fork()
        self.assertEqual((self.project/'REPO_MAP.txt').stat().st_mtime_ns,before.st_mtime_ns)
        self.assertEqual(run_map('--check').returncode,0)
        film=run_map('18').stdout
        self.assertIn('episodes/part18/',film.split('\n\n')[0])
        self.assertNotIn('\nepisodes/part18/',film)
        self.assertIn('unchanged from ../tools/corner/templates/directed-v1/',film)

    def test_the_number_is_always_the_owners(self):
        for command in ('new','fork'):
            proc=self.run_cli(command)
            self.assertEqual(proc.returncode,2)
            self.assertIn('the owner assigned',proc.stdout)
        self.assertFalse(self.slot.parent.exists())
        proc,data=self.run_json('new',40)
        self.assertEqual((proc.returncode,data['episode'],data['source']),(0,40,None),data)
        contracts.validate(self.project,40)

    def test_starter_files_need_no_released_film(self):
        shutil.rmtree(self.archive)
        for path in (self.project/'films').iterdir():
            path.unlink()
        proc,data=self.run_json('fork',18)
        self.assertEqual(proc.returncode,0,data)
        contracts.validate(self.project,18)
        proc,data=self.run_json('fork',3)
        self.assertEqual(proc.returncode,0,data)

    def test_interrupted_installation_is_named_and_finished(self):
        self.fork()
        (self.slot/'run').unlink()
        bundle=json.dumps(dict(files={}),sort_keys=True)
        (self.slot/'.fork.json').write_text(bundle)
        proc,data=self.run_json('prompt','check',18)
        self.assertEqual((data['state'],data['next']),('interrupted',['corner fork 18']))
        self.assertEqual(self.run_cli('build',18,'voices').returncode,3)
        self.fork(code=3)
        from cornerctl.commands.fork import plan
        manifest=dict(files={k:contracts.sha(v[0]) for k,v in plan(18).items()})
        (self.slot/'.fork.json').write_text(json.dumps(manifest,sort_keys=True))
        data=self.fork()
        self.assertEqual((data['resumed'],data['files']),(True,['episodes/part18/run']))
        self.assertFalse((self.slot/'.fork.json').exists())

    def test_direct_runner_matches_preview_without_archived_runner(self):
        (self.archive/'run').unlink()
        self.assertEqual(self.fork('--dry-run')['files'],self.fork()['files'])
        self.assertIn('cornerctl.slot_guard',(self.slot/'run').read_text())

    def test_missing_wiring_writes_nothing(self):
        (self.archive/'contract.toml').write_text('contract="retired"')
        self.fork(code=3)
        self.assertFalse(self.slot.exists())

    def test_never_copies_content(self):
        for name,payload in CONTENT.items():
            episode.write_script(self.archive/name,payload)
        self.fork()
        self.assertFalse(any((self.slot/name).exists() for name in CONTENT))
        self.assertFalse((self.slot/'SCRIPT.md').exists())
        self.assertFalse((self.slot/'approved.json').exists())
        self.assertEqual(json.loads((self.slot/'cues.json').read_text())['shots'],[])

    def test_release_toml_keeps_wiring_drops_assertions(self):
        (self.archive/'release.toml').write_text(RELEASE)
        self.assertEqual(set(self.fork('--dry-run')['reviews']),{'gates','opening'})
        data=self.fork()
        self.assertIn('Extra checks in Part 17, not copied: gates, opening',data['summary'])
        self.assertEqual((self.slot/'release.toml').read_bytes(),contracts.install('release.toml',18))

    def test_existing_files_are_kept(self):
        self.slot.mkdir(parents=True)
        prompt=self.slot/'PROMPT.md'
        prompt.write_bytes(b'one\r\ntwo\n')
        self.fork()
        self.assertEqual(prompt.read_bytes(),b'one\r\ntwo\n')
        (self.slot/'staging.py').write_bytes(b'# keep this\n')
        before={p:p.read_bytes() for p in self.slot.iterdir()}
        self.fork(code=3)
        self.assertEqual(before,{p:p.read_bytes() for p in self.slot.iterdir()})
        self.assertFalse((self.project/'episodes/part19').exists())

    def test_forked_episode_has_a_verify_plan(self):
        self.fork()
        proc,data=self.run_json('verify',18,'--dry-run')
        self.assertEqual(proc.returncode,0,data)
        self.assertEqual(len([s for s in data['plan'] if s['name'].startswith('review-')]),6)

    def test_refuses_story_paths_in_config(self):
        self.fork()
        (self.slot/'release.toml').write_text(RELEASE)
        self.assertEqual(self.run_cli('verify',18,'--dry-run').returncode,3)

    def test_usage_and_guards(self):
        self.assertEqual(self.run_cli('fork').returncode,2)
        for args in [(17,'--from',17),(18,'--from',18),(18,'--from',99)]:
            self.assertEqual(self.run_cli('fork',*args).returncode,3)
        self.assertFalse(self.slot.exists())

    def test_two_claims_and_unavailable_numbers(self):
        old=self.project/'next/EPISODE.md'
        old.parent.mkdir()
        old.write_text('# Part 18\n')
        (self.project/'films/part19.md').touch()
        (self.archive.parent/'part20').mkdir()
        for n,reason in ((17,'already released'),(18,'retired layout'),(19,'part19.md'),(20,'archive/corner/part20')):
            proc,data=self.run_json('new',n)
            self.assertEqual(proc.returncode,3,data)
            self.assertIn(reason,data['errors'][0])
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(lambda n:self.run_json('new',n),(31,24)))
        self.assertEqual([p.returncode for p,d in results],[0,0],results)
        for n in (24,31):
            contracts.validate(self.project,n)
        self.assertEqual(old.read_text(),'# Part 18\n')
        self.fork(code=3)

    def test_lost_managed_file_is_restored_and_nothing_else_changes(self):
        self.fork()
        (self.slot/'mix.py').write_text('GAIN = 1.0\n')
        (self.slot/'cues.json').unlink()
        (self.slot/'run').unlink()
        self.assertEqual(self.run_cli('build',18,'voices').returncode,3)
        before={p:p.read_bytes() for p in self.slot.iterdir()}
        self.assertEqual(self.fork('--dry-run')['files'],['episodes/part18/run'])
        self.assertEqual(before,{p:p.read_bytes() for p in self.slot.iterdir()})
        self.assertEqual(self.fork()['files'],['episodes/part18/run'])
        self.assertEqual(before,{p:p.read_bytes() for p in self.slot.iterdir() if p.name!='run'})
        self.assertTrue((self.slot/'run').stat().st_mode&0o111)
        self.fork(code=3)
        (self.slot/'run').unlink()
        (self.slot/'play.py').write_text('changed = 1\n')
        self.fork(code=3)
        self.assertEqual((self.slot/'play.py').read_text(),'changed = 1\n')

    def test_concurrent_explicit_claim(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(lambda _:self.run_cli('fork',18,'--from',17),range(2)))
        self.assertEqual(sorted(p.returncode for p in results),[0,3])
        contracts.validate(self.project,18)
        self.assertFalse((self.slot.parent/'part19').exists())

    def test_identity_types_and_downgrade(self):
        for number in [1,812]:
            base=stamped(self.project,number)
            stamp=base/'contract.toml'
            original=stamp.read_text()
            for text in [original.replace('schema = 1','schema = true'),original+'new_key = 1\n',
                         original+'schema = 1\n',original.replace('directed-v1','directed-unstamped'),
                         original.split('templates_sha256')[0],original.replace('style-1','style-2')]:
                stamp.write_text(text)
                self.assertEqual(self.run_cli('build',number,'prep','--dry-run').returncode,3)
            stamp.write_text(original)
            self.assertEqual(self.run_cli('build',number,'prep','--dry-run').returncode,0)
        self.assertFalse(contracts.slot(self.project,19).is_relative_to(contracts.slot(self.project,1)))

    def test_linked_destinations_and_marker(self):
        self.slot.parent.mkdir()
        self.slot.symlink_to(self.archive)
        self.fork(code=3)
        self.slot.unlink()
        marker=self.tmp/'archive/lock-in/INCOMPLETE'
        marker.parent.mkdir()
        marker.write_text('interrupted')
        self.fork(code=3)
        self.assertFalse(self.slot.exists())
