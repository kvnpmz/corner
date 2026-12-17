"""Check stream clocks, every decoded frame and two reference renders."""

import subprocess, json
from pathlib import Path
import cv2 as cv
import numpy as np

root = Path(__file__).resolve().parents[1]
cv.setNumThreads(1)
for name, pick in (("Stella", 37), ("Stella_Close", 102)):
    path = root / (name + ".mp4")
    streams = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)])
    )["streams"]
    v, a = streams
    assert (
        v["width"],
        v["height"],
        v["r_frame_rate"],
        v["codec_name"],
        v["pix_fmt"],
        v["color_space"],
    ) == (720, 1280, "30/1", "h264", "yuv420p", "bt709")
    assert (a["sample_rate"], a["channels"], a["codec_name"]) == ("48000", 2, "aac")
    assert all(abs(float(s["duration"]) - 6) < 0.002 for s in streams)
    assert path.read_bytes().find(b"moov") < path.read_bytes().find(b"mdat")
    frames = 0
    last = None
    changes = []
    strip = []
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-xerror",
        "-threads",
        "2",
        "-i",
        str(path),
        "-map",
        "0:v",
        "-vf",
        "scale=in_color_matrix=bt709:in_range=limited:out_range=full",
        "-pix_fmt",
        "bgr24",
        "-f",
        "rawvideo",
        "-",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as ff:
        while True:
            data = ff.stdout.read(720 * 1280 * 3)
            if not data:
                break
            rgb = np.frombuffer(data, np.uint8).reshape(1280, 720, 3)
            if frames == pick:
                cv.imwrite(str(root / (name + ".png")), rgb)
            if frames in (37, 98) and name == "Stella":
                ref = root / "matched" / (str(frames) + "_0.png")
                if ref.exists():
                    mae = np.mean(cv.absdiff(rgb, cv.imread(str(ref))))
                    print(name, frames, "mean absolute error in code values", round(float(mae), 2))
                    assert mae < 5.0
            small = cv.resize(rgb, (216, 384), interpolation=cv.INTER_AREA)
            assert small.std() > 15
            if last is not None:
                changes.append(cv.absdiff(last, small).mean())
            if frames in [0, 20, 37, 51, 61, 76, 89, 102, 123, 130, 155, 179]:
                strip.append(small)
            frames += 1
            last = small
    assert ff.returncode == 0 and frames == 180 and min(changes) > 0 and max(changes) < 16
    cv.imwrite(
        str(root / (name + "_sequence.jpg")),
        np.vstack([np.hstack(strip[i : i + 4]) for i in range(0, 12, 4)]),
    )
    audio = np.frombuffer(
        subprocess.check_output(
            ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-map", "0:a", "-f", "f32le", "-"]
        ),
        np.float32,
    ).reshape(-1, 2)
    assert 288000 <= len(audio) < 289024 and 0.01 < audio.std() < 0.2 and np.max(np.abs(audio)) < 1
    print(
        name,
        frames,
        "frames /",
        len(audio),
        "decoded audio samples per channel including AAC padding / consecutive frame differences",
        round(float(min(changes)), 2),
        round(float(max(changes)), 2),
    )
