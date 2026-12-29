"""Production invariants without rendering a film or touching a live project."""

import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

from common import CornerTestCase, TOOLS

ENGINE = TOOLS.parents[1] / "corner/engine"
sys.path.insert(0, str(ENGINE))
from common import engine_context, prior
with engine_context():
    import check
    import pose_checks
    import production
    import render_cut
    import screening
    import sound
    import soundstage
    import voicebank


class FilmLength(unittest.TestCase):
    def test_production_checks_length_and_cut_count_separately(self):
        with patch.dict(sys.modules, craft=types.ModuleType('craft')), patch.object(voicebank, 'conform', return_value=[]):
            for n in (1499, 1801):
                with self.subTest(frames=n), self.assertRaisesRegex(ValueError, f'{n}.*1500.*1800'):
                    production.gates(types.SimpleNamespace(events=[], N=n, cut=range(n)))
            with self.assertRaisesRegex(ValueError, 'cut count'):
                production.gates(types.SimpleNamespace(events=[], N=1500, cut=range(1499)))

    def test_movie_check_requires_a_full_length_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'animation.json').write_text('{"actors": {}, "columns": []}')
            (folder / 'articulation.json').write_text('{}')
            for n in (1499, 1500, 1800, 1801):
                with self.subTest(frames=n):
                    shot = dict(id='wide', start=0, end=n, visible=[], lines=[], speakers=[])
                    board = dict(shots=[shot], frames=n, fps=30)
                    movie = types.SimpleNamespace(episode=folder, out=folder, board=board, events=[], count=n)
                    cameras = [['wide', 0, 1, 4, 0, 1, 0, 34]] * n
                    (folder / 'cameras.json').write_text(json.dumps(dict(frames=cameras)))
                    if n in (1500, 1800):
                        self.assertEqual(check.editorial(movie)['camera_frames'], n)
                    else:
                        with self.assertRaisesRegex(ValueError, f'{n}.*1500.*1800'):
                            check.editorial(movie)


class Wiring(CornerTestCase):
    def setUp(self):
        super().setUp()
        prior(self.project,17)
        shutil.copytree(ENGINE, self.project / "engine")
        self.ep = self.project / "episodes/part917"
        self.assertEqual(self.run_cli("fork", 917, "--from", 17).returncode, 0)

    def test_command_guard_still_rejects_normalized_copies(self):
        from cornerctl.fitness import static
        source = self.project/"engine/example.py"
        source.write_text("def example():\n    return 'a long example value'\n")
        copy = self.ep/"extra.py"
        copy.write_text("# reformatted\ndef example(): return 'a long example value'\n")
        result = self.run_cli("build", 917, "workprint", "--dry-run")
        self.assertIn("F2 extra.py resembles engine/example.py", result.stdout)
        self.assertEqual(result.returncode, 3)
        copy.write_text(source.read_text().replace("value", "value2"))
        with patch("difflib.SequenceMatcher", side_effect=AssertionError("expensive lint")):
            findings, _ = static(self.project, 917, warnings=False)
            self.assertFalse(any(f[0] == "F2" for f in findings))
        findings, _ = static(self.project, 917)
        self.assertTrue(any(f[:2] == ("F2", "warning") and "extra.py" in f[2] for f in findings))

    def test_production_checks_precede_long_trials_on_the_standard_build(self):
        proc, plan = self.run_json("verify", 917, "--only", "standard,episode", "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual([s["name"] for s in plan["plan"]], [
            "direction-ready", "review-direction-verify", "review-production-gates",
            "review-production-models", "video-normal", "video-deep"])

    def test_forced_reviews_and_probes(self):
        proc, plan = self.run_json("verify", 917, "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        steps = {s["name"]: s for s in plan["plan"]}
        for name in (
            "review-production-gates",
            "review-production-models",
            "review-production-screen",
            "review-direction-verify",
            "review-direction-candidate",
            "review-delivery-encode",
        ):
            self.assertIn(name, steps)
        for name in ("video-normal", "video-deep"):
            self.assertIn("--force", steps[name]["argv"])
        self.assertIn("--deep", steps["video-deep"]["argv"])
        self.assertFalse((self.ep / "checks").exists())
        path = self.ep / "release.toml"
        original = path.read_text()
        for edit in (
            "--force",
            "production-screen",
            "production-models",
            "production-gates",
            "direction-verify",
            "delivery-encode",
            "required = true",
        ):
            path.write_text(
                original.replace(edit, "disabled" if edit != "required = true" else "required = false")
            )
            proc = self.run_cli("build", 917, "candidate", "--dry-run")
            self.assertEqual(proc.returncode, 3, proc.stdout)
            self.assertIn("release.toml", proc.stdout)

    def test_additional_review_is_required_even_if_a_previous_movie_exists(self):
        (self.ep / "candidate.mp4").touch()
        path = self.ep / "release.toml"
        with path.open("a") as out:
            out.write("""
[[verify.reviews]]
name = "clearance"
required = true
script = "episodes/part917/clearance.py"
command = ["sh", "episodes/part917/run", "episodes/part917/clearance.py", "{master}"]
""")
        def plan(*args):
            proc, data = self.run_json("verify", 917, *args, "--dry-run")
            self.assertEqual(proc.returncode, 0, proc.stdout)
            return {row["name"]: row for row in data["plan"]}

        self.assertEqual(plan("--changed")["review-clearance"]["blocked"]["key"], "review-missing")
        (self.ep / "clearance.py").touch()
        self.assertNotIn("review-clearance", plan("--only", "standard,episode"))
        self.assertIn("review-clearance", plan())
        self.assertIn("review-production-screen", plan())

    def test_iteration_kickoff_carries_the_owners_notes(self):
        result = self.run_cli("prompt", "iterate", 917, "--notes", "change the {timing}")
        self.assertEqual(result.returncode, 0, result.stdout)
        for expected in ("change the {timing}", "Part 917", "episodes/part917"):
            self.assertIn(expected, result.stdout)
        refused = self.run_cli("prompt", "produce", 917)
        self.assertEqual(refused.returncode, 3, refused.stdout)
        self.assertIn("restore episodes/part917/PROMPT.md", refused.stdout)

    def test_unstamped_16_is_historical_only(self):
        src = self.tmp / "archive/corner/part16/part16"
        src.mkdir(parents=True)
        for name in ("storage.py", "release.toml"):
            shutil.copy2(TOOLS.parents[1]/"archive/corner/part16/part16"/name,src/name)
        self.ep.rename(self.project/"previous")
        result = self.run_cli("fork", 916, "--from", 16)
        self.assertEqual(result.returncode, 3, result.stdout)
        self.assertFalse((self.project/"episodes/part916").exists())
        self.assertEqual(self.run_cli("fork",916,"--from",17).returncode,0)
        proc, data = self.run_json("verify", 916, "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        reviews = [r["name"] for r in data["plan"] if r["name"].startswith("review-")]
        self.assertIn("review-production-models",reviews)
        self.assertIn("review-production-screen",reviews)
        self.assertNotIn("review-eyes",reviews)
        self.assertEqual(len(reviews),6)
        self.assertFalse((self.ep/"SCRIPT.md").exists())

    def test_preserve_and_refuse(self):
        for name in ("roster.py", "readings.py", "build.sh"):
            path = self.ep / name
            original = path.read_bytes()
            path.write_text("exit 0\n")
            self.assertEqual(self.run_cli("fork", 917, "--from", 17).returncode, 3)
            self.assertEqual(path.read_text(), "exit 0\n")
            self.assertEqual(self.run_cli("verify", 917, "--dry-run").returncode, 3)
            path.write_bytes(original)

    def test_no_approval_from_sidecar_and_no_release_writes(self):
        path = self.ep / "candidate.mp4"
        path.write_bytes(b"fake")
        sha = sound.digest(path)
        (self.ep / "candidate.sha256").write_text(f"{sha}  episodes/part917/candidate.mp4\n")
        self.assertEqual(self.run_cli("gate", 917, "--sha", sha).returncode, 3)
        self.assertEqual(self.run_cli("prompt", "release", 917, "--sha", sha).returncode, 3)
        self.assertFalse((self.ep / "checks").exists())
        lock = self.ep / "checks/release/approval.json"
        lock.parent.mkdir(parents=True)
        lock.write_text("{}")
        for mode in ("voices", "approve", "prep", "workprint", "candidate", "models"):
            self.assertEqual(self.run_cli("build", 917, mode).returncode, 3)
        self.assertEqual(sound.digest(path), sha)
        self.assertEqual([f.name for f in (self.tmp/"locks").iterdir()],["new.lock"])

    def test_status_is_read_only(self):
        self.assertIn("SCRIPT.md", self.run_cli("status", 917, "--brief").stdout)
        (self.ep / "SCRIPT.md").write_text("**G / line** Hello!")
        self.assertIn("build 917 voices", self.run_cli("status", 917, "--brief").stdout)
        self.assertFalse((self.ep / "checks").exists())


class Cast(unittest.TestCase):
    def test_printed_shirt_preserves_packed_geometry_and_adjusts_the_print(self):
        from ensemble import shirts

        with contextlib.chdir(ENGINE.parent):
            self.assertEqual(shirts.artwork('M').shape, (384, 768, 3))
            self.assertFalse(np.array_equal(shirts.artwork('G'), shirts.artwork('G', 'SUNDAY')))
        pose = dict(S=np.zeros(3), C=np.eye(3))
        front = np.zeros((2, 12))
        front[:, :3] = [.148, -.074, .1]
        front[:, 11] = [17, 18]
        packed = dict(Mfront=front.copy(), sleeves=object())
        dress = shirts.printed('M', pose, packed)
        self.assertEqual(set(dress), {'jerseyM', 'sleeves'})
        self.assertIs(dress['sleeves'], packed['sleeves'])
        np.testing.assert_allclose(dress['jerseyM'][:, 6:9], [[1., .91, .026], [1., .91, -.08]])
        small = shirts.printed('M', pose, packed, width=.230, offset=1.05)
        self.assertGreater(small['jerseyM'][0, 6], 1.)
        np.testing.assert_array_equal(front, packed['Mfront'])

    def test_series_shirts_are_worn_from_part_32_unless_the_film_dresses_the_man(self):
        import ensemble
        import registry
        from ensemble import men, perform, shirts, tux
        from model import Mesh

        def register(number, custom):
            with patch.object(ensemble, "current", return_value=Path(f"episodes/part{number}")):
                registry._registered.clear()
                ensemble.register(dict.fromkeys("MG"), custom)
            return {k: registry.lookup(k) for k in "MG"}

        def shirted(people):
            return {k for k, man in people.items() if isinstance(man.module, shirts.Shirted)}

        with contextlib.chdir(ENGINE.parent), patch.dict(registry._registered), \
                patch.dict(men.LIBRARY, clear=True), patch.dict(men.PLAIN, clear=True):
            self.assertEqual(shirted(register(31, {})), set())
            self.assertEqual(shirted(register(32, {"M": tux})), {"G"})
            people = register(32, {})
            self.assertEqual(shirted(people), {"M", "G"})
            for k, material in (("M", shirts.BLACK), ("G", shirts.WHITE)):
                man = people[k].cast(k, people[k].paint(k))
                self.assertIsNone(man.design["tie"])
                np.testing.assert_array_equal(men.PLAIN[k + "front"], shirts.artwork(k))
                pose, mesh = people[k].pose(perform.row(y=.94, seat=0), 0), Mesh()
                people[k].build(mesh, man, pose)
                people[k].dress(mesh, man, pose)
                self.assertEqual({float(v) for part in mesh.batches[k + "front"] for v in part[:, 11]}, {material})
                if k == "M":
                    wired = len(mesh.pack()["metal"])
                    tux.earpiece(mesh, pose)
                    self.assertEqual(len(mesh.pack()["metal"]), wired)

    def test_all_default_dressed_rigs(self):
        check = """
import sys
sys.path.insert(0, 'engine')
import ensemble, model, registry, numpy as np
from ensemble import perform
keys = "MGCF"
assert ensemble.register(dict.fromkeys(keys), {}) == list(keys)
for k in keys:
    a = registry.lookup(k)
    c = a.cast(k, a.paint(k))
    row = perform.row(y=.45, lx=.25, ly=.7, lz=.35, rx=-.25, ry=.7, rz=.35)
    m = model.Mesh()
    p = a.pose(row, 0)
    a.build(m, c, p)
    a.dress(m, c, p)
    triangles = [v for batch in m.batches.values() for v in batch]
    assert triangles and all(np.isfinite(v).all() for v in triangles)
    assert sum(v.size for v in triangles) // 36 > 7000
"""
        import os
        with engine_context():
            shutil.copytree(ENGINE, "engine")
            Path("kit").mkdir()
            shutil.copy2(ENGINE.parent/"kit/glb.py","kit/glb.py")
            shutil.copytree(ENGINE.parent/"library/cast","library/cast")
            subprocess.run([sys.executable, "-B", "-P", "-c", check],
                env=dict(os.environ,PYTHONPATH=str(TOOLS)), check=True)


class Studio(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        stack.enter_context(contextlib.chdir(stack.enter_context(tempfile.TemporaryDirectory())))
        self.craft = types.SimpleNamespace()
        stack.enter_context(patch.dict(sys.modules, craft=self.craft))
        Path("episodes/part18").mkdir(parents=True)
        self.script = Path("episodes/part18/SCRIPT.md")
        self.script.write_text("**G / hello** Hello!\n")
        Path("episodes/part18/cues.json").write_text('{"actors":{"G":{},"X":{}}}')
        self.row = dict(direction="bright", pick=1, why="soft tail", sample=31, reads=["Hello.", "Hello!"])
        self.spec()
        self.tones = []
        for i, text in enumerate(self.row["reads"]):
            p = sound.takepath("javert", text, f"hello-{i}")
            p.parent.mkdir(parents=True, exist_ok=True)
            wavfile.write(p, 48000, (np.sin(np.arange(8000) * 0.03) * 0.3).astype("f"))
            self.tones.append(p)

    def spec(self):
        voicebank.SPEC.write_text(json.dumps(dict(lines=dict(hello=self.row))))

    def test_interrupted_candidate_review_reuses_only_an_intact_encode(self):
        root = self.script.parent
        path, dest = root/"candidate.mp4", root/"checks"
        dest.mkdir()
        path.write_bytes(b"encoded")
        source = dict(direction="cut", mix="mix")
        engine = {"renderer":"ok"}
        pipeline = dict(renderer="engine/movie.py@1", meshWorkers=1, readbacks=1,
                        encoderThread=True, workerFallback=None, encodedFrames=1)
        report = dict(pipeline=pipeline, mode="candidate", frames=1, direction="cut", audio="mix",
                      engine=engine, preset=render_cut.presets.preset("candidate"), movie=sound.digest(path))
        sound.dump(dest/"render.json", report)
        sound.dump(dest/"candidate-engine.json", engine)
        def reusable():
            return render_cut.current_render(dest, path, "candidate", source, engine, 1)
        self.assertTrue(reusable())
        with patch("cornerctl.production.proof") as proof, patch.object(subprocess, "run") as run:
            render_cut.verification()
            proof.assert_called_once_with(Path.cwd(), False)
            run.assert_not_called()
        source["mix"] = "new"
        self.assertFalse(reusable())
        source["mix"] = "mix"
        engine["renderer"] = "new"
        self.assertFalse(reusable())
        engine["renderer"] = "ok"
        render_cut.preserve(path)
        render_cut.preserve(path)
        path.write_bytes(b"changed")
        self.assertFalse(reusable())
        self.assertEqual([p.read_bytes() for p in (root/"versions").iterdir()], [b"encoded"])

    def test_sound_only_reuse_requires_checked_video_and_exact_caption(self):
        root = self.script.parent
        path, dest = root / "candidate.mp4", root / "checks"
        dest.mkdir()
        path.write_bytes(b"movie")
        (root / "candidate.srt").write_bytes(b"text")
        engine = {"renderer": "ok"}
        pipeline = dict(renderer="engine/movie.py@1", meshWorkers=1, readbacks=1, encoderThread=True,
                        encodedFrames=1)
        report = dict(pipeline=pipeline, mode="candidate", frames=1, direction="cut", audio="mix",
                      engine=engine, preset="fast", movie=sound.digest(path), pictureKey="picture",
                      subtitles=sound.digest(root / "candidate.srt"))
        sound.dump(dest / "render.json", report)
        sound.dump(dest / "candidate-engine.json", engine)
        def reusable(key="picture"):
            return render_cut.reusable_picture(dest, path, "candidate", key, engine, 1)
        self.assertIsNone(reusable())
        sound.dump(dest / "checks.json", dict(status="pass", full_decode="pass", sha256=report["movie"]))
        evidence = {str(dest / name): sound.digest(dest / name) for name in ("render.json", "checks.json")}
        sound.dump(dest / "evidence-index.json", dict(sha256=sound.digest(path), passed=["engine-check"],
                                                    evidence=evidence))
        self.assertEqual(reusable(), report)
        self.assertIsNone(reusable("new shot"))
        (dest / "checks.json").rename(dest / "missing.json")
        self.assertIsNone(reusable())
        (dest / "missing.json").rename(dest / "checks.json")
        with patch.dict("os.environ", CORNER_FRESH="1"):
            self.assertIsNone(reusable())
        (root / "candidate.srt").write_bytes(b"new text")
        self.assertIsNone(reusable())
        (root / "candidate.srt").write_bytes(b"text")
        path.write_bytes(b"different movie")
        self.assertIsNone(reusable())

    def test_measure_reuse_and_hash_lock(self):
        with patch.object(sound, "hear", return_value=[("yellow", []), ("hello", [["Hello", .14]])]) as hear:
            voicebank.audition()
            voicebank.audition()
            hear.assert_called_once()
        lost, heard = json.loads(voicebank.OPTIONS.read_text())["hello"]
        self.assertEqual((lost["heard"], heard["heard"], "words" in lost, heard["words"]), ("yellow", "hello", False, [0.0]))
        self.assertFalse(voicebank.LOCK.exists())
        (e,) = voicebank.conform(True)
        self.assertEqual(e.pop("words"), [0.0])
        self.assertEqual(e["startSample"], 31)
        self.assertEqual(e["endSample"], 8031)
        self.assertEqual(e["end"], 6)
        self.row["sample"] = 4000
        self.spec()
        self.assertEqual(voicebank.conform()[0]["startSample"], 4000)
        self.row["pick"] = 0
        self.spec()
        with self.assertRaisesRegex(ValueError, "stale lock"):
            voicebank.conform()
        self.tones[0].write_bytes(self.tones[0].read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, r"run corner build \d+ voices"):
            voicebank.conform(True)
        with patch.object(sound, "hear", return_value=[("hello", [])]) as hear:
            voicebank.audition()
            self.assertEqual(len(hear.call_args.args), 1)

    def test_bad_voice_script_and_silent_take(self):
        self.script.write_text("**X / hello** Hello!\n")
        with self.assertRaisesRegex(ValueError, "Phonon"):
            voicebank.lines()
        self.script.write_text("**G / hello** Hello!\n**G / hello** Bye!\n")
        with self.assertRaisesRegex(ValueError, "unique"):
            voicebank.lines()
        self.script.write_text("**G / hello** Hello!\n")
        voicebank.SPEC.write_text('{"voices":{"G":"jean"},"lines":{"hello":{}}}')
        with self.assertRaisesRegex(ValueError, "other cast"):
            voicebank.lines()
        self.spec()
        wavfile.write(self.tones[0], 48000, np.zeros(8000, "f"))
        with self.assertRaisesRegex(ValueError, "silent recording"):
            voicebank.audition()

    def test_marv_and_gus_default_voices(self):
        self.script.write_text("**M / hello** Hello!\n**G / reply** Hello!\n")
        (self.script.parent / "cues.json").write_text('{"actors":{"M":{},"G":{}}}')
        voicebank.SPEC.write_text(json.dumps(dict(lines=dict(hello=self.row, reply=self.row))))
        lines = voicebank.lines()
        for key, voice in (("hello", "marv"), ("reply", "javert")):
            self.assertEqual([r["voice"] for r in lines[key][1]], [voice, voice])
            self.assertEqual(sound.speaker(voice), "pocket")
        old = sound.takepath("jean", "Hello.", "hello-0")
        self.assertTrue(old.name.startswith("pocket-jean-"))
        current = sound.takepath("marv", "Hello.", "hello-0")
        self.assertEqual(current.name, "pocket-marv-atlanta-clear-v1-73d1e5ae33a2fabb1b8c75f4.wav")
        previous = current.with_name("pocket-marv-deadpan-tone-v1-994a2f4a7e83a5eb349b0773.wav")
        self.assertEqual(sound.takepath("javert", "Hello.", "hello-0").name,
                         "pocket-javert-2ba669487584efaa344c8c00.wav")
        earlier = current.with_name("pocket-marv-eb2f051dacbebd3a01de1e01.wav")
        for path in (current, previous, earlier, old):
            shutil.copyfile(self.tones[0], path)
        for path in (current, previous):
            finished = sound.wav(path)
            np.testing.assert_array_equal(sound.speech(finished), finished)
        for path in (earlier, old, self.tones[0]):
            take = sound.wav(path)
            self.assertFalse(np.allclose(sound.speech(take), take))

    def test_speaker_routing_and_custom_alternate(self):
        self.script.write_text("**X / hello** Hello!\n")
        self.row["reads"][1] = dict(voice="Zoey")
        voicebank.SPEC.write_text(json.dumps(dict(voices=dict(X="Harper"), lines=dict(hello=self.row))))
        with patch.object(voicebank.subprocess, "check_output", return_value="Harper\ten\nZoey\ten"):
            self.assertEqual([r["voice"] for r in voicebank.lines()["hello"][1]], ["Harper", "Zoey"])

    def test_session_clock_stems_and_guard(self):
        with patch.object(sound, "hear", return_value=[("hello", [])] * 2):
            voicebank.audition()
        events = voicebank.conform(True)
        s = soundstage.Session(events, 30)
        s.render(types.SimpleNamespace(design=lambda session: None))
        self.assertEqual(s.stems["dialogue"][:31].max(), 0)
        self.assertTrue(s.stems["dialogue"][32:8030].any())
        self.craft.SILENCE = [("dialogue", 0, 8000)]
        with self.assertRaisesRegex(ValueError, "silence"):
            soundstage.verify(events, s.samples)
        self.craft.SILENCE = []
        s.stems["music"][0, 0] = 0.001
        wavfile.write("episodes/part18/audio/music.wav", 48000, s.stems["music"])
        with self.assertRaisesRegex(ValueError, "sum differs"):
            soundstage.verify(events, s.samples)
        wavfile.write("episodes/part18/audio/music.wav", 44100, s.stems["music"])
        with self.assertRaisesRegex(ValueError, "invalid rate"):
            soundstage.verify(events, s.samples)

    def test_shortening_an_audition_keeps_the_original(self):
        tone = np.sin(np.arange(9600)*.03)*.3
        raw = np.r_[np.zeros(4800), tone, np.zeros(24000), tone, np.zeros(4800)].astype("f")
        wavfile.write(self.tones[1], sound.rate, raw)
        original = sound.digest(self.tones[1])
        self.row["reads"][1] = dict(shorten=[8, 17])
        self.spec()
        with patch.object(sound, "hear", return_value=[("hello", [])] * 2):
            voicebank.audition()
        event, = voicebank.conform(True)
        self.assertEqual(event["samples"], len(sound.wav(self.tones[1]))-9*sound.spf)
        self.assertEqual(voicebank.conform(), [event])
        self.assertNotEqual(event["path"], str(self.tones[1]))
        self.assertIn(self.tones[1], voicebank.inputs())
        self.assertEqual(sound.digest(self.tones[1]), original)
        for changes in (dict(shorten=[8, 8]), dict(shorten=[1, 10]), dict(shorten=[8, 12], repair="trim")):
            self.row["reads"][1] = changes
            self.spec()
            with self.assertRaisesRegex(ValueError, "shorten"):
                voicebank.conform()

    def test_named_effects_and_custom_samples_share_the_clock(self):
        import directions
        import motion
        plan = dict(frames=120, shots=[], moments={"hit": 15}), {}, []
        def design():
            session = soundstage.Session([], 120)
            for name, (_, stem, _, _) in sound.EFFECTS.items():
                session.fx(name, "moment.hit-1", seconds=.3, db=-35, pan=.15)
                samples = session.stems[stem]
                self.assertTrue(np.isfinite(samples).all())
                self.assertFalse(samples[:14*sound.spf].any() or samples[23*sound.spf:].any())
                self.assertTrue(samples[14*sound.spf:23*sound.spf].any())
            session.add("foley", np.ones(1600), frame="moment.hit+30", offset=7, db=-32)
            self.assertEqual(np.flatnonzero(session.stems["foley"][24*1600:, 0])[-1], 22*1600+5)
            self.assertFalse(session.stems["dialogue"].any() or session.stems["music"].any())
            self.assertEqual(motion.ease(16, "moment.hit", "moment.hit+2"), motion.ease(.5))
            with self.assertRaisesRegex(ValueError, "choose"):
                session.fx("missing", db=-30)
            return session.stems
        first, second = (directions.showing(plan, design) for _ in range(2))
        for stem in first:
            np.testing.assert_array_equal(first[stem], second[stem])

    def mixed(self, design):
        """One late line of dialogue in a second of sound, rendered through the real session."""
        with patch.object(sound, "hear", return_value=[("hello", [])] * 2):
            voicebank.audition()
        self.row["sample"] = 9000
        self.spec()
        events = voicebank.conform(True)
        session = soundstage.Session(events, 30)
        session.render(types.SimpleNamespace(design=design))
        return events, soundstage.verify(events, session.samples)

    def test_encoded_audio_fails_before_drawing(self):
        self.assertEqual(check.level_issues(-16.5, -1), [])
        self.assertEqual(check.level_issues(-13.8, -1), [])
        self.assertEqual(len(check.level_issues(-13.7, -0.9)), 2)
        events = [dict(startSample=4000, endSample=24000)]
        data = dict(performance=events, shots=dict(frames=30))
        soundstage.AUDIO.mkdir()
        (soundstage.AUDIO / 'mix.wav').write_bytes(b'changed')
        inputs = screening.EARLY / 'inputs'
        inputs.mkdir(parents=True)
        (inputs / 'engine.json').touch()
        with (patch.object(soundstage, 'encoded_levels', return_value=[-13, -.7, -10, -20]) as measure,
              patch.object(render_cut, 'ENGINE', ENGINE), patch.object(render_cut, 'writable'),
              patch.object(render_cut.directed, 'main', return_value=data),
              patch.object(render_cut, 'checked_preview', return_value=True), patch.object(render_cut, 'committed'),
              patch.object(subprocess, 'run'), patch.object(subprocess, 'check_output', return_value='ffmpeg'),
              patch.object(render_cut, 'verification') as verify, patch.object(render_cut, 'render') as draw,
              patch.object(sound, 'hear') as hear):
            for mode in ('workprint', 'look', 'candidate'):
                with self.assertRaisesRegex(ValueError, 'LUFS.*-0.7 dBTP.*10.000 dB'):
                    render_cut.main(mode)
            self.assertEqual(measure.call_count, 1)
            verify.assert_not_called()
            draw.assert_not_called()
            hear.assert_not_called()

    def test_current_preparation_checks_levels_and_beats_remain_available(self):
        data = dict(performance=[], shots=dict(frames=30))
        (production.HERE / 'candidate.srt').write_bytes(b'')
        with (patch.dict(sys.modules, play=types.SimpleNamespace(), mix=types.SimpleNamespace()),
              patch.object(render_cut, 'ENGINE', ENGINE), patch.object(render_cut, 'writable'),
              patch.object(render_cut.directed, 'prepared', return_value=data),
              patch.object(render_cut.directed, 'read', return_value={'sha256': sound.digest(production.HERE / 'candidate.srt')}),
              patch.object(soundstage, 'precheck', side_effect=ValueError('bad levels')) as probe):
            with self.assertRaisesRegex(ValueError, 'bad levels'):
                production.main('prep')
            production.main('preview-prep')
            with (patch.object(render_cut.directed, 'main', return_value=data) as enter,
                  patch.object(subprocess, 'run', return_value=types.SimpleNamespace(returncode=1)) as run):
                render_cut.main('beat', 'test')
                self.assertEqual(run.call_args.args[0][-1], 'preview-prep')
                enter.assert_called_with('preview', 'test')
            probe.assert_called_once_with([], 30)

    def test_encoded_audio_padding_overlap_and_film_override(self):
        x = np.zeros((48000, 2), 'f')
        x[17:23999] = .125
        events = [dict(startSample=17, endSample=20000), dict(startSample=19900, endSample=23999)]
        spoken, pauses = soundstage.levels(x, events)
        self.assertEqual((spoken, pauses), (soundstage.db(x[17:23999]), -160))
        self.assertIsNone(soundstage.levels(x, [dict(startSample=0, endSample=len(x))])[1])
        self.assertIsNone(soundstage.levels(x, [])[0])
        for extra in (-1, 0, 1024, 1025):
            with patch.object(subprocess, 'check_output', return_value=np.zeros((48000 + extra, 2), 'f').tobytes()):
                if extra in (0, 1024):
                    self.assertEqual(len(soundstage.decode('cut', len(x))), len(x))
                else:
                    with self.assertRaisesRegex(ValueError, 'padding'):
                        soundstage.decode('cut', len(x))
        soundstage.AUDIO.mkdir()
        mix = soundstage.AUDIO / 'mix.wav'
        mix.write_bytes(b'first')
        with patch.object(soundstage, 'encoded_levels', return_value=[-14.8, -2, -17, -19.703]) as measure:
            with self.assertRaisesRegex(ValueError, '2.703 dB'):
                soundstage.precheck(events, 30)
            self.craft.MIN_SEPARATION_DB = -3
            soundstage.precheck(events, 30)
            measure.assert_called_once()
            mix.write_bytes(b'second')
            soundstage.precheck(events, 30)
            soundstage.precheck([], 30)
            self.assertEqual(measure.call_count, 3)

    def test_real_aac_probe_and_final_review_are_independent(self):
        soundstage.AUDIO.mkdir()
        y = np.sin(np.arange(48000) * .03) * .02
        wavfile.write(soundstage.AUDIO / 'mix.wav', 48000, (np.column_stack([y, y]) * 32767).astype('<i2'))
        with patch.object(sound, "hear") as hear, self.assertRaisesRegex(ValueError, 'LUFS.*speech versus pause'):
            soundstage.precheck([dict(startSample=0, endSample=24000)], 30)
        hear.assert_not_called()
        with (patch.object(soundstage, 'encoded_levels', return_value=[-15, -2, None, -10]),
              patch.object(soundstage, 'decode', side_effect=ValueError('bad movie')) as decode):
            soundstage.precheck([], 30)
            with self.assertRaisesRegex(ValueError, 'bad movie'):
                soundstage.listen(Path('cut.mp4'), [], 48000, Path('checks'))
            decode.assert_called_once()

    def test_films_open_however_they_like(self):
        rumble = 0.01 * np.sin(np.arange(48000) / 40).astype("f")
        events, stems = self.mixed(lambda s: s.add("music", rumble, db=-45))
        decoded = stems["mix"].astype(float) / 2**31
        self.assertIsNone(soundstage.isolated(events, stems, decoded))
        movie = Path("movie.mp4")
        movie.write_bytes(b"movie")
        with (patch.object(soundstage, "decode", return_value=decoded),
              patch.object(sound, "hear", return_value=[("hello", [])] * 2)):
            report, _ = soundstage.listen(movie, events, 48000, Path("checks"))
            self.assertNotIn("isolated", report)
            self.craft.ISOLATED_UNTIL = 30000
            with self.assertRaisesRegex(ValueError, "music: starts at sample .*voices alone until 30000"):
                soundstage.listen(movie, events, 48000, Path("checks"))
        del self.craft.ISOLATED_UNTIL
        with patch.object(soundstage, "decode", return_value=decoded):
            report, _ = soundstage.listen(movie, [], 48000, Path("checks"))
        self.assertEqual((report["lines"], report["spoken"], report["inspect"]), ([], None, []))

    def test_another_spelling_or_a_right_second_try_clears_a_line(self):
        rumble = 0.01 * np.sin(np.arange(48000) / 40).astype("f")
        events, stems = self.mixed(lambda s: s.add("music", rumble, db=-45))
        Path("movie.mp4").write_bytes(b"movie")
        for text, *said, reasons in (("Hello!", "hello", None), ("At 2:00, 1 guy.", "at two o'clock, one guy", None),
                                     ("Hello!", "yellow", "Hello.", None), ("Hello!", "yellow", "Yellow.", ["transcript differs"])):
            answers = [[("", []), (said[0], [])], [(again, []) for again in said[1:]]]
            with (self.subTest(text, said=said), patch.dict("os.environ", CORNER_FRESH="1"),
                  patch.object(soundstage, "decode", return_value=stems["mix"].astype(float) / 2**31),
                  patch.object(sound, "hear", side_effect=answers) as hear):
                report, _ = soundstage.listen(Path("movie.mp4"), [dict(events[0], text=text)], 48000, Path("checks"))
                self.assertEqual(hear.call_count, len(said))
                self.assertEqual(report["inspect"], ["hello"] if reasons else [])
                self.assertEqual([row["reasons"] for row in soundstage.flagged(report, 30)], [reasons] if reasons else [])

    def test_an_isolated_opening_is_checked_when_asked(self):
        events, stems = self.mixed(lambda s: s.add("music", np.full(12000, 0.01, "f"), frame=20, db=-30))
        decoded = stems["mix"].astype(float) / 2**31
        self.craft.ISOLATED_UNTIL = 32000
        result = soundstage.isolated(events, stems, decoded)
        self.assertEqual((result["lines"], result["until"]), (["hello"], 32000))
        self.assertGreater(result["silentSamples"], 15000)
        self.assertIsNone(result["aac"]["later"])
        dirty = decoded.copy()
        dirty[25000] = 0.01
        with self.assertRaisesRegex(ValueError, "aac: something besides the voices"):
            soundstage.isolated(events, stems, dirty)
        for until, message in ((40000, "music: starts at sample 3200"), (5000, "no line starts"),
                               (2.5, "sample number"), (99999, "sample number")):
            self.craft.ISOLATED_UNTIL = until
            with self.subTest(until=until), self.assertRaisesRegex(ValueError, message):
                soundstage.isolated(events, stems)

    def test_seek_requires_exact_repeat_and_input_stability(self):
        a = np.zeros((2, 3, 3), "u1")
        b = a.copy()
        b[0,0,1] = 1
        def seek(images, layers):
            scene = types.SimpleNamespace(N=20, cut=[{}], lenses=[{}],
                   render=lambda f: next(images) if not f else None, prepare=lambda f: next(layers))
            return pose_checks.random_access(scene)
        self.assertEqual(seek(iter([a,b,b]),iter([1,1,1]))["retryPixels"],[1])
        with self.assertRaisesRegex(ValueError,"never repeated"):
            seek(iter([a,b]*4),iter([1]*8))
        with self.assertRaisesRegex(ValueError,"changed the geometry"):
            seek(iter([a,a]),iter([1,2]))
        with self.assertRaisesRegex(ValueError,"changed the image"):
            seek(iter([a,b*2]),iter([1,1]))
        with self.assertRaisesRegex(ValueError,"changed the image"):
            seek(iter([a,a+1]),iter([1,1]))

    def test_early_sights_and_projections_fail_but_sampled_colour_warns(self):
        from PIL import Image
        shot = dict(id="rail", start=0, end=12, visible=["G"])
        play = types.SimpleNamespace(shots=[shot], N=12, lenses=[None]*12, events=[],
                                     pose=lambda k, f: {}, render=lambda f: Image.new("RGB", (720,1280)))
        self.craft.landmarks = lambda k, f, p: dict(centre=np.zeros(3), ray=np.array([0,0,1]),
                                                    eyes=[0,1], blink=0)
        def early():
            return screening.early(play, self.craft, screening.subtitles.Track([], []),
                                   lambda frames: ((f, play.render(f)) for f in frames))
        self.craft.SIGHTS = [("G", [1,0,0], [1], 13)]
        with self.assertRaisesRegex(ValueError, "sightline error 90.00"):
            early()
        self.craft.SIGHTS = [("G", [0,0,1], [1], 13)]
        with patch.object(screening, "project", side_effect=ValueError("face outside view")):
            with self.assertRaisesRegex(ValueError, "rail: G's eyes outside the picture on frames 0 to 11"):
                early()
        with patch.object(screening, "project", return_value=(200,300)):
            warning, = early()
            self.assertRegex(warning, r"^G's eyes in rail: encoded risk, .+\. See corner direct \d+ rehearse 0,5,11$")

    def test_sample_only_encodes_flagged_shots_and_respects_subtitles_and_custom_checks(self):
        from PIL import Image
        frames = list(range(8, 20))
        owner = {f: ('close' if f < 14 else 'away', 'M') for f in frames}
        play = types.SimpleNamespace(lenses=[None]*20)
        draws, burned, measured = [], [], []

        def draw(selected):
            draws.extend(selected)
            for f in selected:
                yield f, Image.new('RGB', (720, 1280), '#ef2050' if f < 14 else 'black')

        def check(key, rows):
            measured.append((key, len(rows)))
            if rows[:, 0].min() < 1:
                raise ValueError('custom colour')

        track = types.SimpleNamespace(burn=lambda im, f: burned.append(f) or Image.new('RGB', im.size, '#ef2050'),
                                      covers=lambda f, box: f == 16)
        self.craft.check_eyes = check
        with patch.object(screening, 'faces', return_value=lambda k, f: dict(blink=0)), \
             patch.object(screening, 'sockets', return_value=[(0, 0, 80, 44)]*2):
            row, = screening.eye_samples(play, self.craft, track, owner, draw, flagged_only=True)
        self.assertEqual(draws, frames)
        self.assertEqual(burned, frames[6:])
        self.assertEqual(measured, [('close', 6), ('away', 6), ('away', 5)])
        self.assertEqual(row['covered'], [16])
        self.assertEqual(row['frames'], [14, 15, 17, 18, 19])
        self.assertEqual(row['raw'], 'custom colour')
        self.assertIn('six sampled frames', row['warning'])

    def test_eye_and_pose_coverage(self):
        good = [[f, 0, 110, 10, 24, 20, 20] for f in range(8)]
        self.assertEqual(screening.eye_stats({"close": good}, self.craft)["close"]["openFrames"], 8)
        with self.assertRaisesRegex(ValueError, "each eye"):
            screening.eye_stats({"close": [row[:-1] + [0] for row in good]}, self.craft)
        scene = types.SimpleNamespace(
            curves={"X": [], "Y": []},
            N=10,
            beats={"a": dict(actor="X", peak=4)},
            shots=[dict(start=0, end=10, visible=["X"])],
        )
        self.assertEqual(pose_checks.samples(scene, {"X": [3]}), {"X": {0, 3, 4, 9}, "Y": {0}})
        with self.assertRaisesRegex(ValueError, "out of range"):
            pose_checks.samples(scene, {"X": [10]})
