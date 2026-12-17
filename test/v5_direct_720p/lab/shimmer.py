"""How steadily versions move: flicker by shot and area, from frames or from delivered movies.

Usage: shimmer.py OUT.json LABEL=PATH [LABEL=PATH ...]     (workspace Python, needs numpy)

PATH is a frames.rgb holding the 300 frames (720 x 1280, RGB) or an MP4 of them.  The first
label is the reference the others are set against.

Flicker is the mean absolute second difference of luma in time, taken inside a shot.  Smooth
motion and steady light give little of it.  A surface that moves in steps, or a detail that
comes and goes, gives more.  A one-frame pop is a pixel that differs from the frame before and
the frame after, in the same direction, by at least 16 levels.  Blocks are 16 x 16 pixels.

The areas are boxes placed by eye on the table study's seven shots: x0, y0, x1, y1.
"""
import json
import subprocess as sp
import sys

import numpy as np

N, H, W, B = 300, 1280, 720, 16
SHOTS = [0, 26, 67, 114, 156, 208, 268, 300]
WHOLE = (0, 0, W, H)
WIDE = {
    "table top": [(0, 848, 720, 1008)],
    "table, lamp-lit part": [(496, 848, 720, 960)],
    "tie lettering": [(160, 720, 224, 784), (490, 712, 548, 776)],
    "bench under the table": [(0, 1056, 720, 1280)],
    "wall trim": [(0, 128, 720, 224)],
    "plaster wall": [(0, 240, 720, 352)],
}
LABELS = {1: (380, 1110, 520, 1280), 2: (250, 1110, 410, 1270), 3: (290, 870, 410, 1010),
          4: (340, 780, 490, 1010), 5: (380, 1090, 540, 1280)}
AREAS = {s: dict(WIDE) if s in (0, 6) else {"tie lettering": [LABELS[s]]} for s in range(7)}
KIND = {0: "wide", 6: "wide", 1: "close", 2: "close", 5: "close", 3: "medium", 4: "medium"}


def reader(path):
    """A function giving the luma of frames a to b as float32, 0 to 255."""
    if path.endswith(".mp4"):
        raw = sp.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"],
                     capture_output=True, check=True).stdout
        planes = np.frombuffer(raw, np.uint8).reshape(N, H * W * 3 // 2)[:, :H * W].reshape(N, H, W)
        return lambda a, b: (planes[a:b].astype(np.float32) - 16) * (255 / 219)
    frames = np.memmap(path, np.uint8, "r", shape=(N, H, W, 3))

    def luma(a, b):
        out = np.empty((b - a, H, W), np.float32)
        for i in range(a, b):
            f = frames[i].astype(np.float32)
            out[i - a] = 0.2126 * f[..., 0] + 0.7152 * f[..., 1] + 0.0722 * f[..., 2]
        return out
    return luma


def main():
    target, *pairs = sys.argv[1:]
    sources = dict(p.split("=", 1) for p in pairs)
    names = list(sources)
    ref = names[0]
    read = {k: reader(v) for k, v in sources.items()}
    area = {}
    film = {k: dict(flicker=0.0, pops=0.0, change=0.0) for k in names}
    blocks = {k: [] for k in names}
    triples = pairs_n = 0
    for s, (a, b) in enumerate(zip(SHOTS, SHOTS[1:])):
        triples += b - a - 2
        pairs_n += b - a - 1
        for k in names:
            y = read[k](a, b)
            before, after = y[1:-1] - y[:-2], y[1:-1] - y[2:]
            second = np.abs(before + after)
            pop = np.where(before * after > 0, np.minimum(np.abs(before), np.abs(after)), 0) >= 16
            film[k]["flicker"] += float(second.mean()) * (b - a - 2)
            film[k]["pops"] += float(pop.sum())
            film[k]["change"] += float(np.abs(np.diff(y, axis=0)).mean()) * (b - a - 1)
            per_pixel = second.mean(0)
            blocks[k].append(per_pixel.reshape(H // B, B, W // B, B).mean((1, 3)))
            for label, boxes in dict(AREAS[s], **{"whole frame": [WHOLE]}).items():
                total = size = 0
                for x0, y0, x1, y1 in boxes:
                    total += float(per_pixel[y0:y1, x0:x1].sum())
                    size += (y1 - y0) * (x1 - x0)
                area.setdefault((KIND[s], label), {}).setdefault(k, []).append((total / size, b - a - 2))
            del y, before, after, second, pop
    report = dict(reference=ref, sources=sources, film={}, areas={}, blocks={})
    print(f"whole film, {triples} frames with a neighbour on both sides")
    for k in names:
        f = film[k]
        row = dict(flicker=f["flicker"] / triples, change=f["change"] / pairs_n, pops_per_frame=f["pops"] / triples)
        report["film"][k] = row
        base = report["film"][ref]
        print(f"  {k:16s} flicker {row['flicker']:.3f} ({row['flicker'] / base['flicker']:.3f} of {ref})  "
              f"frame-to-frame change {row['change']:.3f}  one-frame pops per frame {row['pops_per_frame']:.0f}")
    print(f"flicker by area, and as a multiple of {ref}")
    for (kind, label), per in area.items():
        mean = {k: sum(v * n for v, n in rows) / sum(n for _, n in rows) for k, rows in per.items()}
        report["areas"][f"{kind}: {label}"] = mean
        print(f"  {kind:6s} {label:22s} " + "  ".join(f"{k} {mean[k]:.2f} (x{mean[k] / mean[ref]:.2f})" for k in names))
    print(f"blocks of {B} pixels, each shot, against {ref}")
    base = np.concatenate([m.ravel() for m in blocks[ref]])
    for k in names[1:]:
        mine = np.concatenate([m.ravel() for m in blocks[k]])
        gain, ratio = mine - base, mine / np.maximum(base, 0.25)
        row = dict(blocks=int(mine.size), up_by_half_a_level=int((gain > 0.5).sum()), up_by_a_level=int((gain > 1).sum()),
                   down_by_half_a_level=int((gain < -0.5).sum()), largest_rise=float(gain.max()),
                   ratio_p99=float(np.percentile(ratio, 99)), ratio_largest=float(ratio.max()))
        report["blocks"][k] = row
        print(f"  {k:16s} flicker up by more than 0.5 in {row['up_by_half_a_level']} blocks, by more than 1 in "
              f"{row['up_by_a_level']}, down by more than 0.5 in {row['down_by_half_a_level']}, of {row['blocks']}.  "
              f"Largest rise {row['largest_rise']:.2f}, ratio 99th percentile {row['ratio_p99']:.2f}, largest {row['ratio_largest']:.2f}")
    with open(target, "w") as handle:
        json.dump(report, handle, indent=1)
        handle.write("\n")


if __name__ == "__main__":
    main()
