"""Silent 30 fps articulation proof in the real look, entirely in 3D."""

import subprocess

import numpy as np
import presets
from coupe import HERE, Controls
from model import Z, ease, mix
from studio import render_view, scope, stage

MOVIE = HERE / "checks/motion.mp4"
COUNT = 330


def shot(i):
    if i < 74:
        # Track a real 2.8 metre roll, deriving spin from each rolling radius.
        t = i / 73
        z = -2.8 * (1 - t) ** 2
        eye = mix([3.42, 1.71, 5.56], [2.28, 0.657, 1.92], ease(t)) + z * Z
        target = mix([0.07, 0.684, 0.48], [0.85, 0.47, 1.18], ease(t)) + z * Z
        return (eye, target, 66 + 5 * t), {"pos": z * Z, "controls": Controls(travel=z + 2.8)}
    if i < 128:
        u = (i - 74) / 53
        steer = 24 * np.sin(2 * np.pi * ease(u))
        return ((2.419, 0.546, 2.067), (0.872, 0.445, 1.14), 62), {"controls": Controls(front_steer=steer)}
    if i < 181:
        t = (i - 128) / 52
        eye = mix([0.22, 1.68, 3.41], [-0.16, 1.43, 2.72], t)
        return (eye, (0, 0.986, -0.038), 56), {"transmission": 0.87}
    if i < 252:
        t = (i - 181) / 70
        left = 62 * ease(t / 0.6)
        right = 62 * ease((t - 0.22) / 0.65)
        eye = mix([4.3, 1.71, -2.59], [3.7, 2.03, -1.546], ease(t))
        return (eye, (0.792, 0.809, -0.035), 64), {
            "controls": Controls(door_left=left, door_right=right),
            "transmission": 0.83,
        }
    t = (i - 252) / 77
    rise = 48 * ease(t / 0.42) * ease((1.0 - t) / 0.38)
    shut = 62 * ease((0.7 - t) / 0.63)
    eye = mix([2.31, 2.82, -6.15], [0.15, 2.04, -7.3], t)
    return (eye, (0, 0.88, -0.8), 72 - 18 * t), {"controls": Controls(0, 0, shut, shut, rise)}


def movie():
    cam = scope()
    ground = {"draws": cam.upload(stage())}
    MOVIE.parent.mkdir(exist_ok=True)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "720x1280",
        "-framerate",
        "30",
        "-i",
        "-",
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        presets.preset("proof"),
        "-crf",
        "15",
        "-movflags",
        "+faststart",
        str(MOVIE),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for i in range(COUNT):
            frame = render_view(cam, ground, *shot(i), full=True)
            encoder.stdin.write(frame.tobytes())
    if encoder.returncode:
        raise subprocess.CalledProcessError(encoder.returncode, cmd)
    cam.release(ground["draws"])
    presets.delivery(MOVIE)
    print("PASS", COUNT, "frames", MOVIE)


if __name__ == "__main__":
    movie()
