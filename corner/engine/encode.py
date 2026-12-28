from pathlib import Path
import subprocess as sp
import time


# The PCM master already has two channels. Keep the same AAC-LC encoder for both cuts and the level probe.
AAC = ("-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart")


def _input(w):
    return [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{w * 16 // 9}",
        "-framerate",
        "30",
        "-i",
        "-",
    ]


def _picture():
    return [
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "15",
    ]


def sample(images, out):
    """A silent reel of delivery-size samples through the candidate's colour conversion and codec."""
    with sp.Popen([*_input(720), *_picture(), out], stdin=sp.PIPE) as proc:
        for image in images:
            if image.size != (720, 1280) or image.mode != "RGB":
                raise ValueError("expected a delivery-size RGB sample")
            proc.stdin.write(image.tobytes())
    if proc.returncode:
        raise ValueError("failed to encode picture samples")


def remix(previous, out, frames, mix):
    """Copy the checked video packets and encode only the new master."""
    path = Path(str(out) + ".partial.mp4")
    sp.run(["ffmpeg", "-loglevel", "error", "-y", "-i", previous, "-ss", "0.0", "-i", mix,
            "-map", "0:v:0", "-map", "1:a:0", "-t", str(frames / 30), "-c:v", "copy", *AAC, path],
           check=True)
    path.replace(out)


def encode(render, out, w, first, end, mix):
    start = time.monotonic()
    path = Path(str(out) + ".partial.mp4")
    cmd = [
        *_input(w),
        "-ss",
        str(first / 30),
        "-i",
        mix,
        "-t",
        str((end - first) / 30),
        *_picture(),
        *AAC,
        path,
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as p:
        for f in range(first, end):
            im = render(f)
            assert im.size == (w, w * 16 // 9)
            p.stdin.write(im.tobytes())
            if (f - first) % 100 == 0:
                print(f, round(time.monotonic() - start, 2), flush=True)
        p.stdin.close()
        if p.wait():
            raise RuntimeError("encoder")
    assert (
        int(
            sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-show_entries",
                    "stream=nb_frames",
                    "-of",
                    "csv=p=0",
                    path,
                ]
            )
        )
        == end - first
    )
    path.replace(out)
    print("Encoded", out, round(time.monotonic() - start, 2))
