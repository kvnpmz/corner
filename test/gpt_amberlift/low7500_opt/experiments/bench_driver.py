import argparse
import subprocess
import sys
import time
from pathlib import Path

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--frames", default="0,12,35,65,99,114,149")
    ap.add_argument("--out", default="")
    ap.add_argument("--crowd", type=int, default=0)
    ap.add_argument("--snow", type=int, default=1)
    ap.add_argument("--video", default="")
    ap.add_argument("--audio", default="")
    ap.add_argument("--nframes", type=int, default=150)
    ap.add_argument("--warmup", type=int, default=1)
    args = ap.parse_args()

    sys.path.insert(0, args.src)
    import cv2 as cv
    import render
    import scene

    if args.crowd:
        base = scene.animate
        if not args.snow:
            scene.snow = lambda *a: None

        def stage(mesh, t):
            a = base(mesh, t)
            for i in range(1, args.crowd):
                actor = render.Mesh(compact=True)
                ti = (t + 0.47 * i) % 5
                with actor.at([(0.5 * (i % 4) - 0.75), 0.17 * (i // 4), -0.25 * (i // 4)]):
                    scene.character(actor, ti, scene.action(ti))
                for k, batch in actor.pack().items():
                    mesh.batches[k].append(batch)
            return a

        scene.animate = stage
        cam = (render.A([-0.5, 0.51, 2.87]), render.A([-0.10, 0.26, 0.12]), 52.0)
        render.camera = lambda t: cam

    out = Path(args.out) if args.out else None
    if out:
        out.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    draw = render.build(args.width)
    t_build = time.perf_counter() - t0
    print(f"build {t_build:.3f}s", flush=True)

    frames = [int(x) for x in args.frames.split(",") if x.strip()] if args.frames else []
    if args.video:
        frames = list(range(args.nframes))
    for i in range(args.warmup):
        draw(i / 30.0)

    if args.video:
        cmd = [
            "ffmpeg", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", "720x1280", "-framerate", "30",
            "-i", "pipe:0",
        ]
        if args.audio:
            cmd += ["-i", args.audio]
        cmd += [
            "-vf", "scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-threads", "4",
            "-c:a", "aac", "-b:a", "192k", "-shortest",
            "-movflags", "+faststart", "-metadata", "title=Cedar Pass",
            args.video,
        ]
        tstart = time.perf_counter()
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
            for f in frames:
                img = cv.resize(draw(f / 30.0), (720, 1280), interpolation=cv.INTER_AREA)
                pipe.stdin.write(img.tobytes())
                if f and f % 100 == 0:
                    print(f, round(time.perf_counter() - tstart, 2), flush=True)
            pipe.stdin.close()
            rc = pipe.wait()
        total = time.perf_counter() - tstart
        print(f"video frames={len(frames)} total={total:.3f}s per_frame={total/len(frames)*1000:.2f}ms out={args.video}", flush=True)
        return

    times = []
    for f in frames:
        t1 = time.perf_counter()
        img = draw(f / 30.0)
        dt = time.perf_counter() - t1
        times.append(dt)
        if out:
            cv.imwrite(str(out / f"{f}.png"), img[:, :, ::-1])
            cv.imwrite(str(out / f"{f}_720.png"), cv.resize(img, (720, 1280), interpolation=cv.INTER_AREA)[:, :, ::-1])
        print(f"frame {f} {dt*1000:.2f} ms", flush=True)
    if times:
        print(f"mean draw {np.mean(times)*1000:.2f} ms/frame (min {np.min(times)*1000:.2f}, max {np.max(times)*1000:.2f})", flush=True)


if __name__ == "__main__":
    main()
