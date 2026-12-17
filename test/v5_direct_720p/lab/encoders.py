"""Encoder trials on the 300 V5 frames, outside the renderer.

Usage, through lab/run v5 NAME ../lab/encoders.py @ V5_FRAMES [ROUNDS]

Every trial is the engine's own FFmpeg command (engine/encode.py) reading the frames from a
file, with one thing changed.  `fast` is the command unchanged and must give V5's movie.  The
trials run in a fixed order and then in reverse, so each is timed early and late at the
sustained power limit.  Each movie is compared with the frames as the encoder receives them
(yuv420p, BT.709).  Hardware trials are recorded as unavailable if the device refuses them.
"""
import hashlib
import json
import re
import resource
import subprocess as sp
import sys
from pathlib import Path
from statistics import median
from time import perf_counter as now

from readings import OUT
from storage import output

name, frames = sys.argv[1], sys.argv[2]
rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 2
assert name.isidentifier()
dest = output(OUT / "verification/v5" / name)
dest.mkdir(parents=True)
V5 = "bdb879c5706d44df9cccee09d9d37b190ed949ff2f75644297a22ddc93f473ac"
RAW = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "720x1280", "-framerate", "30", "-i", frames]
SOUND = ["-ss", "0.0", "-i", "audio/part15/mix.wav", "-t", "10.0"]
MATRIX = "scale=out_color_matrix=bt709,format=yuv420p"
TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
TAIL = ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart"]
yuv = str(dest / "frames.yuv")
YUV = ["-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", "720x1280", "-framerate", "30", "-i", yuv]
CARD = ["-vaapi_device", "/dev/dri/renderD128"]


def x264(preset="fast", extra=(), source=RAW, convert=True, crf="15"):
    return [*source, *SOUND, *(["-vf", MATRIX] if convert else []), *TAGS,
            "-c:v", "libx264", "-preset", preset, "-crf", crf, *extra, *TAIL]


TRIALS = {
    "fast": x264(),
    "faster": x264("faster"),
    "veryfast": x264("veryfast"),
    "superfast": x264("superfast"),
    "veryfast_crf14": x264("veryfast", crf="14"),
    "veryfast_crf13": x264("veryfast", crf="13"),
    "superfast_crf17": x264("superfast", crf="17"),
    "superfast_crf19": x264("superfast", crf="19"),
    "fast_threads_8": x264(extra=["-threads", "8"]),
    "fast_threads_4": x264(extra=["-threads", "4"]),
    "fast_from_yuv": x264(source=YUV, convert=False),
    "vaapi_qp18": [*CARD, *RAW, *SOUND, "-vf", "scale=out_color_matrix=bt709,format=nv12,hwupload", *TAGS,
                   "-c:v", "h264_vaapi", "-qp", "18", *TAIL],
    "vaapi_qp22": [*CARD, *RAW, *SOUND, "-vf", "scale=out_color_matrix=bt709,format=nv12,hwupload", *TAGS,
                   "-c:v", "h264_vaapi", "-qp", "22", *TAIL],
    "qsv_q18": [*RAW, *SOUND, "-vf", "scale=out_color_matrix=bt709,format=nv12", *TAGS,
                "-c:v", "h264_qsv", "-global_quality", "18", *TAIL],
}


def throttled():
    rows = dict(line.split() for line in Path("/sys/fs/cgroup/cpu.stat").read_text().splitlines())
    return int(rows["nr_throttled"]), int(rows["throttled_usec"]) / 1e6


def timed(args, path):
    before, held, start = resource.getrusage(resource.RUSAGE_CHILDREN), throttled(), now()
    done = sp.run(["ffmpeg", "-loglevel", "error", "-y", *args, str(path)], capture_output=True, text=True)
    wall, after, later = now() - start, resource.getrusage(resource.RUSAGE_CHILDREN), throttled()
    cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    return dict(status=done.returncode, wall=wall, cpu=cpu, throttled_periods=later[0] - held[0],
                throttled_seconds=later[1] - held[1], error=done.stderr.strip()[-300:])


def quality(path):
    graph = "[0:v]split[a][b];[1:v]split[c][d];[a][c]psnr;[b][d]ssim"
    log = sp.run(["ffmpeg", "-hide_banner", "-i", str(path), *YUV, "-lavfi", graph, "-f", "null", "-"],
                 capture_output=True, text=True).stderr
    psnr = re.search(r"PSNR y:([\d.]+) u:([\d.]+) v:([\d.]+) average:([\d.]+) min:([\d.]+)", log)
    ssim = re.search(r"SSIM Y:([\d.]+).*All:([\d.]+)", log)
    return dict(psnr_y=float(psnr[1]), psnr_average=float(psnr[4]), psnr_worst_frame=float(psnr[5]),
                ssim_y=float(ssim[1]), ssim_all=float(ssim[2]))


record = dict(frames=frames, rounds=rounds, trials={})
record["rgb_to_yuv_alone"] = timed([*RAW, "-vf", MATRIX, "-f", "rawvideo"], yuv)
assert record["rgb_to_yuv_alone"]["status"] == 0
order = list(TRIALS) + list(reversed(TRIALS))
for index in range(rounds):
    for key in (order if index % 2 == 0 else order[::-1])[: len(TRIALS)]:
        path = dest / f"{key}.mp4"
        row = timed(TRIALS[key], path)
        entry = record["trials"].setdefault(key, dict(runs=[]))
        entry["runs"].append(row)
        print(key, row["status"], round(row["wall"], 2), flush=True)
for key, entry in record["trials"].items():
    path = dest / f"{key}.mp4"
    good = [r for r in entry["runs"] if r["status"] == 0]
    entry["available"] = bool(good)
    if not good:
        continue
    entry["wall_median"] = median(r["wall"] for r in good)
    entry["cpu_median"] = median(r["cpu"] for r in good)
    entry["bytes"] = path.stat().st_size
    entry["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    entry["equals_v5_movie"] = entry["sha256"] == V5
    video = sp.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v", "-c", "copy", "-f", "md5", "-"], text=True)
    entry["video_stream_md5"] = video.strip()
    entry.update(quality(path))
Path(yuv).unlink()
assert record["trials"]["fast"]["equals_v5_movie"]
(dest / "encoders.json").write_text(json.dumps(record, indent=1))
for key, e in record["trials"].items():
    if e["available"]:
        print(f"{key:16s} wall {e['wall_median']:.2f}  cpu {e['cpu_median']:.1f}  MB {e['bytes'] / 1e6:.2f}  "
              f"psnr-y {e['psnr_y']:.2f}  worst {e['psnr_worst_frame']:.2f}  ssim-y {e['ssim_y']:.4f}  "
              f"throttled {[round(r['throttled_seconds'], 1) for r in e['runs']]}  same-video-as-fast "
              f"{e['video_stream_md5'] == record['trials']['fast']['video_stream_md5']}")
    else:
        print(f"{key:16s} unavailable: {e['runs'][0]['error'][-160:]!r}")
print("rgb to yuv alone:", {k: round(v, 2) for k, v in record["rgb_to_yuv_alone"].items() if isinstance(v, float)})
