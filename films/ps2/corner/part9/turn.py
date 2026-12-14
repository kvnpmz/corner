"""Part 9 motion test. The maintained cast under the garden key."""

from company import *
import stage, subprocess
from storage import output

W, H = 270, 432
sc = Screen(W, H, 4)
actors = loadcast()
stage.direction = (0.87, 0.648, 0.76)
stage.ambient = (0.506, 0.489, 0.5)
stage.keycolor = (0.544, 0.484, 0.401)
out = output("out/part9/comparisons/turns.mp4")
with subprocess.Popen(
    [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-s",
        f"{4 * W}x{H}",
        "-framerate",
        "30",
        "-pix_fmt",
        "rgb24",
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        out,
    ],
    stdin=subprocess.PIPE,
) as writer:
    for f in range(90):
        frame = Image.new("RGB", (4 * W, H))
        for i, w in enumerate("MGDX"):
            b = Batch()
            a = actors[w]
            h = A([0, heights[w], 0])
            yaw = 62 * sin((f - 44) / 89 * pi)
            R = rot(-2, yaw, 2)
            a.head(
                b,
                h + [0, 0.027, 0],
                R,
                0.51 * max(0, sin(f * 0.18)),
                pulse(f, 48, 18) * 0.67,
                pulse(f, 57, 2.13),
                0.32,
                (9 * sin(f * 0.15), -7),
            )
            coiffure(b, w, h + [0, 0.027, 0], R)
            upper(b, w, h, rot(0, yaw * 0.53), 0)
            shadow.cast(b, h)
            sc.start()
            camera(h + [0, 0.057, 0.69], h + [0, -0.028, 0], 35, W / H)
            b.draw()
            frame.paste(sc.read(), (i * W, 0))
            b.release()
        writer.stdin.write(frame.tobytes())
    writer.stdin.close()
    assert writer.wait() == 0
