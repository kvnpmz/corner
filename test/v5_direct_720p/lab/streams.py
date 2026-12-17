"""Stream facts for the two delivered movies: are the container, encoder settings and audio the same?

Usage: streams.py V4.mp4 V5.mp4      writes results/streams.json
"""
import hashlib
import json
import re
import subprocess as sp
import sys
from collections import Counter
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
VIDEO = ("codec_name", "profile", "level", "pix_fmt", "width", "height", "r_frame_rate", "avg_frame_rate",
         "nb_frames", "duration", "color_range", "color_space", "color_transfer", "color_primaries",
         "field_order", "has_b_frames", "sample_aspect_ratio", "time_base", "bit_rate")
AUDIO = ("codec_name", "profile", "sample_rate", "channels", "channel_layout", "nb_frames", "duration", "bit_rate")


def run(*args):
    return sp.check_output(args, text=True, cwd=LAB)


def facts(path):
    probe = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path))
    video = next(s for s in probe["streams"] if s["codec_type"] == "video")
    audio = next(s for s in probe["streams"] if s["codec_type"] == "audio")
    data = Path(path).read_bytes()
    settings = re.search(rb"x264 - core[^\x00]*", data)
    kinds = Counter(run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "frame=pict_type",
                        "-of", "csv=p=0", path).split())
    return dict(
        file=str(path),
        bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(),
        container=dict(format=probe["format"]["format_name"], duration=probe["format"]["duration"],
                       bit_rate=probe["format"]["bit_rate"], streams=len(probe["streams"])),
        video={k: video.get(k) for k in VIDEO},
        audio={k: audio.get(k) for k in AUDIO},
        x264=settings.group().decode("latin1") if settings else None,
        picture_types=dict(kinds),
        audio_packets_md5=run("ffmpeg", "-v", "error", "-i", path, "-map", "0:a", "-c", "copy", "-f", "md5", "-").strip(),
        audio_decoded_md5=run("ffmpeg", "-v", "error", "-i", path, "-map", "0:a", "-f", "md5", "-").strip(),
    )


def main():
    a, b = (facts(Path(p).resolve()) for p in sys.argv[1:3])
    same = dict(
        x264_settings=a["x264"] == b["x264"],
        audio_packets=a["audio_packets_md5"] == b["audio_packets_md5"],
        audio_decoded=a["audio_decoded_md5"] == b["audio_decoded_md5"],
        video_fields_differing=[k for k in VIDEO if a["video"][k] != b["video"][k]],
        audio_fields_differing=[k for k in AUDIO if a["audio"][k] != b["audio"][k]],
        container_fields_differing=[k for k in a["container"] if a["container"][k] != b["container"][k]],
    )
    (LAB / "results/streams.json").write_text(json.dumps(dict(v4=a, v5=b, same=same), indent=1) + "\n")
    print(json.dumps(same, indent=1))
    for k in ("bytes", "container", "picture_types"):
        print(k, a[k], b[k])
    print("x264", a["x264"])


if __name__ == "__main__":
    main()
