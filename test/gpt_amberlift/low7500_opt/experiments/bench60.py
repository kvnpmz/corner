import argparse
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="/workspace/test/gpt_amberlift/low7500_opt/src")
    ap.add_argument("--out", default="/workspace/test/gpt_amberlift/low7500_opt/experiments/Cedar_Pass_60s_crowd12_opt.mp4")
    ap.add_argument("--frames", type=int, default=1800)
    ap.add_argument("--crowd", type=int, default=12)
    ap.add_argument("--audio", default="/workspace/test/gpt_amberlift/low7500_opt/experiments/radio60.wav")
    ap.add_argument("--pipeline", type=int, default=1)
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--loop", type=int, default=1)
    args = ap.parse_args()

    sys.path.insert(0, args.src)
    import cv2 as cv
    import render
    import scene
    from model import Mesh

    if args.crowd:
        base = scene.animate
        scene.snow = lambda *a: None

        def stage(mesh, t):
            a = base(mesh, t)
            for i in range(1, args.crowd):
                actor = Mesh(compact=True)
                ti = (t + 0.47 * i) % 5
                with actor.at([(0.5 * (i % 4) - 0.75), 0.17 * (i // 4), -0.25 * (i // 4)]):
                    scene.character(actor, ti, scene.action(ti))
                for k, batch in actor.pack().items():
                    mesh.batches[k].append(batch)
            return a

        scene.animate = stage
        cam = (render.A([-0.5, 0.51, 2.87]), render.A([-0.10, 0.26, 0.12]), 52.0)
        render.camera = lambda t: cam

    t_build0 = time.perf_counter()
    draw = render.build(args.width)
    build_s = time.perf_counter() - t_build0
    print(f"build {build_s:.3f}s", flush=True)

    cmd = [
        "ffmpeg", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", "720x1280", "-framerate", "30",
        "-i", "pipe:0", "-i", args.audio,
        "-vf", "scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-threads", "4",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", "-metadata", "title=Cedar Pass",
        args.out,
    ]

    raw_times = []
    grade_times = []
    resize_times = []
    write_times = []
    if args.pipeline and hasattr(draw, "raw"):
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
            start = time.perf_counter()

            def consume(f, job):
                t1 = time.perf_counter()
                img = draw.finish(job)
                t2 = time.perf_counter()
                out = cv.resize(img, (720, 1280), interpolation=cv.INTER_AREA)
                t3 = time.perf_counter()
                pipe.stdin.write(out.tobytes())
                t4 = time.perf_counter()
                grade_times.append(t2 - t1)
                resize_times.append(t3 - t2)
                write_times.append(t4 - t3)
                if f % 150 == 0:
                    print(f"{f} {time.perf_counter() - start:.2f}s", flush=True)

            with ThreadPoolExecutor(max_workers=1) as pool:
                pending = []
                for f in range(args.frames):
                    tf = (f % 150) / 30.0 if args.loop else f / 30.0
                    t0 = time.perf_counter()
                    job = draw.raw(tf)
                    raw_times.append(time.perf_counter() - t0)
                    pending.append(pool.submit(consume, f, job))
                    if len(pending) >= 2:
                        pending.pop(0).result()
                for future in pending:
                    future.result()
            elapsed = time.perf_counter() - start
    else:
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
            start = time.perf_counter()
            for f in range(args.frames):
                tf = (f % 150) / 30.0 if args.loop else f / 30.0
                t0 = time.perf_counter()
                img = draw(tf)
                t1 = time.perf_counter()
                out = cv.resize(img, (720, 1280), interpolation=cv.INTER_AREA)
                t2 = time.perf_counter()
                pipe.stdin.write(out.tobytes())
                t3 = time.perf_counter()
                raw_times.append(t1 - t0)
                grade_times.append(0.0)
                resize_times.append(t2 - t1)
                write_times.append(t3 - t2)
                if f % 150 == 0:
                    print(f"{f} {t3 - start:.2f}s", flush=True)
            elapsed = time.perf_counter() - start
    if pipe.returncode:
        raise SystemExit(pipe.returncode)
    n = args.frames

    def avg_ms(xs):
        return sum(xs) / len(xs) * 1000 if xs else 0.0

    print(
        f"frames={n} total={elapsed:.3f}s per_frame={elapsed / n * 1000:.2f}ms "
        f"raw={avg_ms(raw_times):.2f}ms finish={avg_ms(grade_times):.2f}ms "
        f"resize={avg_ms(resize_times):.2f}ms write={avg_ms(write_times):.2f}ms out={args.out}",
        flush=True,
    )


if __name__ == "__main__":
    main()
