"""What a prior certified scene can tell us about a different cut."""
import json
from pathlib import Path
import tempfile
import unittest

from common import stamped
from cornerctl import contracts, scene_reuse
from cornerctl.util import sha256_file


class SceneReuse(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(folder)
        self.here = stamped(self.root, 18)
        contracts.select(self.root, 18)
        self.addCleanup(contracts.select, self.root, None)
        self.plan = [["episode", name] for name in sorted(scene_reuse.CHECKS)]
        self.cues = dict(cameras={"wide": [0, 1, 2, 0, 1, 0, 45]}, end="word.offer.gift+12")
        self.event = dict(id="offer", text="A gift.", words=[0, .3], end=30, take="locked")
        self.inputs = {"engine/movie.py": "engine", "episodes/part18/mix.py": "room"}
        self.outputs = {"animation.json": "gestures", "candidate.srt": "gift", "cameras.json": "wide"}

    def keys(self, gpu="card"):
        def write(name, value):
            path = self.here / name
            path.write_text(json.dumps(value))
            return sha256_file(path)
        self.inputs["episodes/part18/cues.json"] = write("cues.json", self.cues)
        self.outputs["performance.json"] = write("performance.json", [self.event])
        write("direction.json", dict(version=2, actors=["M"], operations=[], beats={}, tooling={},
                                     inputs=self.inputs, outputs=self.outputs))
        return scene_reuse.keys(self.root, self.plan, {}, gpu, ["episodes/part18/direction.json"], {})

    def test_caption_preserves_staging_but_never_burned_text_or_changed_word_times(self):
        old = self.keys()
        self.event["text"] = "A gift!"
        self.inputs["episodes/part18/SCRIPT.md"] = "script"
        self.outputs["candidate.srt"] = "gift!"
        new = self.keys()
        self.assertEqual([k for k in old if old[k] != new[k]], ["picture"])
        self.event["text"] = "A car!"
        self.assertNotEqual(new["timing"], self.keys()["timing"])
        self.event["text"] = "A gift!"
        self.event["words"][1] += .1
        self.assertNotEqual(new["staging"], self.keys()["staging"])

    def test_static_lens_preserves_only_timing(self):
        old = self.keys()
        self.cues["cameras"]["wide"][-1] += 1
        self.outputs["cameras.json"] = "wider"
        new = self.keys()
        self.assertEqual([k for k in old if old[k] == new[k]], ["timing"])
        self.cues["cameras"]["wide"] = {"at": 2, "until": 14}
        self.assertNotEqual(self.keys()["timing"], old["timing"])

    def test_music_level_alone_preserves_picture(self):
        old = self.keys()
        self.inputs["episodes/part18/mix.py"] = "quieter room"
        self.assertEqual(self.keys(), old)
        self.assertNotEqual(self.keys("other card")["picture"], old["picture"])
        self.inputs["engine/movie.py"] = "updated"
        self.assertTrue(all(old[k] != v for k, v in self.keys().items()))
        (self.here / "preflight.py").touch()
        self.assertEqual(self.keys(), {})

    def test_missing_or_modified_proof_and_mesh_force_all_checks(self):
        scene = self.keys()
        checks = self.here / "checks"
        poses = checks / "poses"
        poses.mkdir(parents=True, exist_ok=True)
        mesh = poses / "pose.glb"
        mesh.write_bytes(b"geometry")
        (poses / "source.json").write_text(json.dumps([dict(name=mesh.name, sha256=sha256_file(mesh))]))
        (poses / "validation.json").write_text("{}")
        (checks / "clearance.json").write_text("{}")
        evidence = {str(p.relative_to(self.root)): sha256_file(p) for p in checks.rglob("*.json")}
        index = dict(episode=18, passed=sorted(scene_reuse.CHECKS), evidence=evidence, sha256=None)
        path = checks / "pre-render.json"
        self.assertFalse(scene_reuse.matches(self.root, scene))
        path.write_text(json.dumps(scene_reuse.seal(index, scene)))
        self.assertEqual(set(scene_reuse.matches(self.root, scene)),
                         {"video-normal", "video-deep", "review-production-gates", "review-production-models"})
        mesh.write_bytes(b"edited")
        self.assertFalse(scene_reuse.matches(self.root, scene))
        mesh.write_bytes(b"geometry")
        damaged = json.loads(path.read_bytes())
        damaged["passed"].pop()
        path.write_text(json.dumps(damaged))
        self.assertFalse(scene_reuse.matches(self.root, scene))
