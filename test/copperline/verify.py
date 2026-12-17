"""Check the Part 12 originals, the whole video stream and all GLB buffers."""

from pathlib import Path
import hashlib
import json
import subprocess
import numpy as np
from kit import glb

root = Path(__file__).resolve().parent
expected = json.loads((root / "engine/manifest.json").read_text())
expected["play.py"] = "2d13a074a84d07d9dc7caec4f7b1bebdf1c009ab658da932b8e52e2db5317653"
for name, digest in expected.items():
    assert hashlib.sha256((root / "engine" / name).read_bytes()).hexdigest() == digest, name
print("Verified all frozen files and play.py")
path = root / "Vespro.mp4"
data = json.loads(
    subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", path])
)
v, a = data["streams"]
assert (v["width"], v["height"], v["avg_frame_rate"], v["nb_frames"]) == (720, 1280, "30/1", "150")
assert (v["codec_name"], v["color_space"], a["codec_name"], a["sample_rate"]) == (
    "h264",
    "bt709",
    "aac",
    "48000",
)
assert a["channels"] == 2
assert float(v["duration"]) == float(a["duration"]) == 5
subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", path, "-f", "null", "-"], check=True)
md5 = subprocess.check_output(
    ["ffmpeg", "-v", "error", "-i", path, "-an", "-f", "framemd5", "-"]
).decode()
frames = [r.split(",")[-1].strip() for r in md5.splitlines() if r and not r.startswith("#")]
assert len(frames) == len(set(frames)) == 150
print("Decoded 150 distinct frames, 720 x 1280, 30 fps, 5.000 seconds. Stereo AAC at 48 kHz.")
print(hashlib.sha256(path.read_bytes()).hexdigest(), path.name)
j, buf = glb.read(root / "Vespro.glb")
for i, acc in enumerate(j["accessors"]):
    assert np.isfinite(glb.accessor(j, buf, i)).all()
for mesh in j["meshes"]:
    for p in mesh["primitives"]:
        assert (
            glb.accessor(j, buf, p["indices"]).max()
            < j["accessors"][p["attributes"]["POSITION"]]["count"]
        )
print("Verified", len(j["nodes"]), "scene groups and", len(j["images"]), "embedded texture images.")
