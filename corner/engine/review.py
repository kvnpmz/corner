"""Build picture evidence straight from the encoded movie on its original frame clock."""

import argparse
import json
from pathlib import Path
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageFont

if __package__:
    from . import stillness, subtitles
else:
    import stillness
    import subtitles


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def arguments(description, extracts=False):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("episode", type=Path)
    parser.add_argument("movie", type=Path)
    parser.add_argument("--draft", action="store_true", help="use workprint size and separate evidence")
    parser.add_argument("--dest", type=Path, help="override the entire evidence destination")
    if extracts:
        parser.add_argument("--frames", nargs="+", type=int, help="only extract these full-resolution PNGs")
    o = parser.parse_args()
    o.root = o.episode.resolve().parent
    if o.root.name == "episodes":
        from cornerctl.slot_guard import current
        if current().resolve()!=o.episode.resolve():
            raise ValueError("wrong episode")
        o.root=o.root.parent
        if o.dest and not o.dest.resolve().is_relative_to(o.episode.resolve()):
            raise ValueError("review destination outside episode")
    o.ep = o.episode.resolve().name
    folder = o.episode
    o.out = o.dest or folder / ("work/draft" if o.draft else "checks")
    o.contact = o.out / "contact_sheet.jpg"
    o.board = read(o.episode / "shots.json")
    if not all({"lines", "speakers", "visible"} <= s.keys() for s in o.board["shots"]):
        raise ValueError("Expected shared shot schema. Use the original episode tools for legacy films.")
    o.out.mkdir(exist_ok=True, parents=True)
    o.events = read(o.episode / "performance.json")
    o.track = subtitles.load(o.episode)
    o.count = o.board["frames"]
    o.cuts = [s["start"] for s in o.board["shots"]]
    return o


def native(o):
    for f in sorted(set(o.frames)):
        if not 0 <= f < o.count:
            raise ValueError(f"Frame {f} lies outside [0, {o.count})")
        path = o.out / f"full_{f:04}.png"
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-y",
                "-ss",
                f"{f / 30:.9f}",
                "-i",
                o.movie,
                "-map",
                "0:v:0",
                "-frames:v",
                "1",
                "-abort_on",
                "empty_output",
                "-update",
                "1",
                path,
            ],
            check=True,
        )
        print(path)


def scan(o):
    """Measure the scene on every frame. Subtitles are left out, they must not hide a dark or frozen picture."""
    w, h = stillness.SIZE
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-i",
        o.movie,
        "-map",
        "0:v:0",
        "-vf",
        f"scale={w}:{h}",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    images = []
    values = np.empty((o.count, 6))
    still = stillness.Runs(o.cuts)
    with sp.Popen(cmd, stdout=sp.PIPE) as proc:
        previous, covered = None, False
        for f in range(o.count):
            block = proc.stdout.read(w * h * 3)
            if len(block) != w * h * 3:
                raise ValueError(f"Incomplete picture at frame {f}")
            im = Image.frombytes("RGB", (w, h), block)
            images.append(im)
            y, text = stillness.luma(im), o.track.hidden(f, h, w)
            still.add(f, y, text)
            motion = 0 if previous is None else np.abs(y - previous)[~(text | covered)].mean()
            scene = y[~text]
            spread, black, white = stillness.exposure(scene)
            values[f] = f, scene.mean(), spread, motion, black, white
            previous, covered = y, text
        if proc.stdout.read(1) or proc.wait():
            raise ValueError("Extra frame or failed video decode")
    still.close(o.count)
    np.savetxt(
        o.out / "master.csv",
        values,
        delimiter=",",
        fmt=["%d"] + ["%.6f"] * 5,
        header="frame,mean,contrast,motion,near_black,near_white",
    )
    return images, values, still.found


def extrema(values, cuts):
    frames = np.setdiff1d(np.arange(len(values)), cuts)
    result = {}
    names = ["mean", "contrast", "motion", "near_black", "near_white"]
    for col, key in enumerate(names, 1):
        line = values[frames, col]
        result[key] = (
            [[int(frames[i]), float(line[i])] for i in (line.argmin(), line.argmax())] if len(line) else []
        )
    return result


def review(o):
    """Write the review pages. Return the frame measurements, the still runs and the small frames."""
    images, values, still = scan(o)
    shots = o.board["shots"]
    book = {}
    bold = "/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf"
    title = ImageFont.truetype(bold, 15)
    amber, cream, teal = "#ffc46b", "#f7f2e4", "#85d4cd"

    def grid(name, heading, items, cols, rows, w):
        h = round(w * 16 / 9)
        cap = rows * cols
        font = ImageFont.truetype(bold, 11 if w < 130 else 13)
        for i in range(0, len(items), cap):
            section = items[i : i + cap]
            count = (len(section) + cols - 1) // cols
            img = Image.new("RGB", (cols * (w + 3) + 9, count * (h + 22) + 39), "#121a22")
            draw = ImageDraw.Draw(img)
            label = f"{o.ep.upper()}     /     {heading}"
            if len(items) > cap:
                label += f"     /     {1 + i // cap} of {(len(items) + cap - 1) // cap}"
            draw.text((7, 6), label, fill=amber, font=title)
            for k, (f, note) in enumerate(section):
                x, y = 6 + k % cols * (w + 3), 32 + k // cols * (h + 22)
                if images[f].size == (w, h):
                    img.paste(images[f], (x, y))
                else:
                    img.paste(images[f].resize((w, h)), (x, y))
                draw.text((x + 2, y + h + 1), f"{f:04}", fill=cream, font=font)
                if note:
                    while draw.textlength(note, font=font) > w - 43 and note:
                        note = note[:-1]
                    draw.text((x + 38, y + h + 1), note, fill=teal, font=font)
            suffix = f"_{i // cap + 1:02}" if len(items) > cap else ""
            dest = o.contact if name == "contact_sheet" and not suffix else o.out / (name + suffix + ".jpg")
            img.save(dest, quality=94, subsampling=0)
            book[dest.name] = [int(f) for f, _ in section]

    grid(
        "contact_sheet",
        "SHOT SELECTS",
        [((s["start"] + s["end"]) // 2, str(s["id"])) for s in shots],
        min(6, len(shots)),
        len(shots),
        180,
    )
    grid(
        "joins",
        "CUTS     /     OUTGOING AND INCOMING",
        [(0, "opening"), (o.count - 1, "ending")]
        + [
            (f, str(s["id"])) for a, b in zip(shots, shots[1:]) for f, s in ((a["end"] - 1, a), (b["start"], b))
        ],
        8,
        7,
        135,
    )
    timeline = np.linspace(0, o.count - 1, min(o.count, 100), dtype=int)
    grid("overview", "FIRST TO LAST", [(f, "") for f in timeline], 10, 10, 90)
    frames = sorted(set(range(0, o.count, 6)) | {o.count - 1})
    grid("motion", "MOTION     /     EVERY SIX FRAMES", [(f, "") for f in frames], 10, 7, 108)
    art = read(o.episode / "articulation.json")
    handoffs = []
    for i, p in enumerate(o.events):
        a, b = p["start"], p["end"]
        actor = p["speaker"]
        peak = a + int(np.argmax(np.asarray(art[actor])[a:b, 0]))
        following = o.events[i + 1]["start"] if i + 1 < len(o.events) else o.count - 1
        handoffs.extend(
            [
                (a, f"{actor} / {p['id']}"),
                (peak, "jaw"),
                (b - 1, "out"),
                ((b - 1 + following) // 2, "gap" if following >= b else "overlap"),
                (following, "next" if i + 1 < len(o.events) else "end"),
            ]
        )
    grid("speech", "DIALOGUE     /     ENTRY, PEAK, EXIT AND HANDOFF", handoffs, 5, 6, 153)
    selected = set([0, o.count - 1])
    for col in (1, 2, 4, 5):
        selected.update([int(values[:, col].argmin()), int(values[:, col].argmax())])
    body = np.setdiff1d(np.arange(o.count), o.cuts)
    fastest = body[np.argsort(values[body, 3])[::-1]]
    if len(fastest):
        selected.add(int(fastest[-1]))
    grid(
        "extremes",
        "EXPOSURE, OPENING, ENDING AND LEAST CHANGE",
        [(f, "") for f in sorted(selected)],
        5,
        3,
        180,
    )
    peaks = []
    for v in fastest:
        if all(abs(v - b) > 7 for b in peaks):
            peaks.append(int(v))
        if len(peaks) == 5:
            break
    grid(
        "fast",
        "LARGEST CHANGES BETWEEN CUTS     /     EACH FRAME",
        [
            (f, "peak" if f == p else "")
            for p in peaks
            for f in np.clip(np.arange(p - 2, p + 3), 0, o.count - 1)
        ],
        5,
        5,
        162,
    )
    data = read(o.episode / "animation.json")
    moments = []
    for actor, series in data["actors"].items():
        indices = [f for s in shots if actor in s["visible"] for f in range(s["start"], s["end"])]
        for j, channel in enumerate(data["columns"]):
            if indices and channel.lower() in {"smile", "blink", "brow", "gazex", "gazey", "snore"}:
                column = np.asarray(series)[indices, j]
                if np.ptp(column) > 0:
                    for k in [column.argmin(), column.argmax()]:
                        moments.append((indices[k], f"{actor} / {channel}"))
    grid("acting", "VISIBLE PERFORMANCE EXTREMES", moments, 5, 5, 153)
    write(o.out / "pages.json", book)
    print(f"{o.count} frames sampled for exposure, {len(book)} review pages at {o.out} and {o.contact}")
    return values, still, images


if __name__ == "__main__":
    options = arguments(__doc__, extracts=True)
    if options.frames:
        native(options)
    else:
        review(options)
