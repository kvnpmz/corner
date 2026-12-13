"""Run in separate interpreters, with either pinned control or production core first."""

from tailor import *
import stage
import subprocess
from pathlib import Path

P = Path("out/part8/comparisons")
if len(sys.argv) == 1:
    for name, folder in [("seven", "part8/control"), ("eight", "part8/core")]:
        subprocess.run(
            [sys.executable, __file__, name],
            env=dict(os.environ, PYTHONPATH=folder + ":part8:part5/lib"),
            check=True,
        )
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            P / "seven.mp4",
            "-i",
            P / "eight.mp4",
            "-filter_complex",
            "hstack",
            "-pix_fmt",
            "yuv420p",
            P / "turns.mp4",
        ],
        check=True,
    )
    a, b = [Image.open(P / (k + ".jpg")) for k in ["seven", "eight"]]
    o = Image.new("RGB", (a.width, 2 * a.height))
    for j in range(2):
        for i, m in enumerate([a, b]):
            o.paste(m.crop((0, 384 * j, a.width, 384 * j + 384)), (0, 384 * (2 * j + i)))
    o.save(P / "hair.jpg", quality=96)
    quit()
name = sys.argv[1]
sc = Screen(288, 384, 4)
stage.direction = (0.94, 0.56, 0.82)
stage.ambient = (0.49, 0.482, 0.49)
stage.keycolor = (0.538, 0.479, 0.39)
cast = {w: Actor(w) for w in "MG"}
panel = Image.new("RGB", (288 * 6, 768))
with subprocess.Popen(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-s",
        "576x384",
        "-pix_fmt",
        "rgb24",
        "-framerate",
        "30",
        "-i",
        "-",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        P / (name + ".mp4"),
    ],
    stdin=subprocess.PIPE,
) as enc:
    for f in range(90):
        frame = Image.new("RGB", (576, 384))
        for i, w in enumerate("MG"):
            actor = cast[w]
            H = A([0, 1, 0])
            u = f / 89
            b = Batch()
            actor.head(
                b,
                H + [0, 0.027, 0],
                rot(7 * sin(u * 8), 86 * sin(pi * (u - 0.5)), 2),
                0.4 * max(0, sin(15 * u)),
                0.6 * sin(u * pi),
                np.exp(-(((f - 55) / 2.5) ** 2)),
                0.4,
                (13 * sin(8 * u), 0),
            )
            suit(b, w, H, rot(-5))
            shadow.cast(b, H)
            sc.start()
            camera([0, 1.092, 0.598], A([0, 1.052, 0]), 32, 0.75)
            b.draw()
            pic = sc.read()
            ImageDraw.Draw(pic).text(
                (10, 351),
                name + "  /  " + w + "  " + str(f),
                font=ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans.ttf", 18),
                stroke_width=1,
                stroke_fill="#191310",
            )
            b.release()
            frame.paste(pic, (288 * i, 0))
            sel = [0, 27, 44, 55, 63, 89]
            if f in sel:
                panel.paste(pic, (288 * sel.index(f), i * 384))
        enc.stdin.write(frame.tobytes())
    enc.stdin.close()
    assert enc.wait() == 0
panel.save(P / (name + ".jpg"), quality=97)
