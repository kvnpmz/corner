"""Verify delivery, frame clock, edit, speech, motion and audio against the locked episode."""

from concurrent.futures import ThreadPoolExecutor
import csv
from fractions import Fraction
import hashlib
import json
import re
import subprocess as sp
import time

import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

if __package__:
    from . import stillness
    from .film_length import FPS, check_length
    from .review import arguments, extrema, read, review, write
else:
    import stillness
    from film_length import FPS, check_length
    from review import arguments, extrema, read, review, write


RATE = 48000
STEP = RATE // FPS
FROZEN = 3 * stillness.VISIBLE
MEANING = dict(
    suspect_exposure="the picture is almost flat, or mostly crushed to black or white",
    unexpected_duplicates="the camera is directed to move and the picture repeats the frame before",
    near_freeze_ranges="the camera is directed to move and the picture never changes",
    large_changes="the picture jumps inside a shot",
)


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def spans(mask):
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return edges.reshape(-1, 2).tolist()


def matrix(data, count, name):
    rows = np.asarray(data, dtype=float)
    require(
        rows.ndim == 2 and rows.shape[0] == count and rows.shape[1] and np.isfinite(rows).all(),
        f"Missing, incomplete or invalid {name} curves",
    )
    return rows


def editorial(o):
    board, shots, events, n = o.board, o.board["shots"], o.events, o.count
    check_length(n)
    require(board.get("fps", FPS) == FPS and board.get("rate", RATE) == RATE, "Wrong edit clock")
    for board_path in (o.episode / "storyboard").glob("storyboard.json", case_sensitive=False):
        require(board == read(board_path), "Stale storyboard")
    approved = o.episode / "approved.json"
    if approved.exists():
        require(
            read(approved) == {e["id"]: [e["take"], e["path"], e["sha256"]] for e in events},
            "Takes disagree with approval manifest",
        )
    require(len({s["id"] for s in shots}) == len(shots), "Duplicate shot ID")
    require(len({e["id"] for e in events}) == len(events), "Duplicate performance ID")
    cameras = read(o.episode / "cameras.json")["frames"]
    require(len(cameras) == n, "Incomplete cameras")
    cam = matrix([c[1:] for c in cameras], n, "camera")
    require(
        cam.shape[1] == 7
        and np.all((cam[:, 6] > 0) & (cam[:, 6] < 180))
        and np.all(np.linalg.norm(cam[:, :3] - cam[:, 3:6], axis=1) > 1e-6),
        "Invalid lens or aim",
    )
    anim = read(o.episode / "animation.json")
    fields = anim["columns"]
    actors = {k: matrix(v, n, k) for k, v in anim["actors"].items()}
    art = {k: matrix(v, n, k + " articulation") for k, v in read(o.episode / "articulation.json").items()}
    for k, rows in actors.items():
        require(len(fields) == rows.shape[1] and len(set(fields)) == len(fields), f"{k} animation columns")
        if k in art:
            require(np.allclose(rows[:, fields.index("jaw")], art[k][:, 0], atol=1e-5), f"{k} jaw drift")
    masks = {k: np.zeros(n, dtype=bool) for k in art}
    views = {e["id"]: [] for e in events}
    silent = []
    end = 0
    for s in shots:
        a, b, shot = s["start"], s["end"], s["id"]
        require(a == end and a < b <= n, f"Shot range discontinuity at {shot}")
        end = b
        require(s.get("duration", b - a) == b - a, f"Stale shot duration at {shot}")
        require(all(c[0] == shot for c in cameras[a:b]), f"Camera ID mismatch at {shot}")
        present = [e for e in events if a < e["end"] and e["start"] < b]
        for field, key in [("lines", "id"), ("speakers", "speaker")]:
            require(sorted(set(e[key] for e in present)) == sorted(s[field]), f"{field} disagree at {shot}")
        if "offscreen" in s:
            require(set(s["offscreen"]) == set(s["speakers"]) - set(s["visible"]), f"Offscreen list at {shot}")
        if not present:
            silent.append(shot)
        for e in present:
            on = e["speaker"] in s["visible"]
            require(not on or e["speaker"] in actors, f"Missing visible speaker curves at {shot}")
            views[e["id"]].append((shot, "on" if on else "off"))
    require(end == n, "Incomplete shot coverage")
    voices, rows, gaps, overlaps = {}, [], [], []
    for i, e in enumerate(events):
        a, b, k, key = e["start"], e["end"], e["speaker"], e["id"]
        begin = e.get("startSample", a * STEP)
        finish = begin + e["samples"]
        require(
            all(type(v) is int for v in (a, b, begin, finish))
            and 0 <= a < b <= n
            and begin // STEP == a
            and begin < finish
            and (finish + STEP - 1) // STEP == b
            and e.get("endSample", finish) == finish,
            f"Clock at {key}",
        )
        require(k in art and views[key] and e["text"].strip(), f"Unmapped performance {key}")
        require(voices.setdefault(k, e["voice"]) == e["voice"], f"Inconsistent voice for {k}")
        take = o.root / e["path"]
        require(take.is_file(), f"Missing take for {key}")
        if "sha256" in e:
            with take.open("rb") as f:
                require(hashlib.file_digest(f, "sha256").hexdigest() == e["sha256"], f"Stale take for {key}")
        jaw = art[k][a:b, 0]
        require(jaw.max() > 0.15 and (len(jaw) < 4 or np.ptp(jaw) > 0.05), f"Inactive line {key}")
        require(not masks[k][a:b].any(), f"Same-speaker overlap at {key}")
        masks[k][a:b] = True
        gap = None
        if i:
            prev = events[i - 1]
            last = prev.get("startSample", prev["start"] * STEP)
            require(begin >= last, f"Performance order at {key}")
            gap = (begin - last - prev["samples"]) / RATE
            gaps.append(gap)
            if gap < 0:
                require(e.get("overlap") or prev.get("overlap"), f"Undeclared interruption at {key}")
                overlaps.append(key)
        rows.append(
            [
                key,
                k,
                e["voice"],
                a,
                b,
                begin,
                finish,
                gap,
                jaw.max(),
                " ".join(f"{s}/{where}" for s, where in views[key]),
            ]
        )
    active = np.zeros(n, dtype=bool)
    for k, mask in masks.items():
        active |= mask
        require(not np.any(art[k][~mask, 0]), f"Dialogue jaw active outside takes for {k}")
    with (o.out / "speech.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(
            "line speaker voice start end startSample endSample gapBeforeSec maxJaw coverage".split()
        )
        writer.writerows(rows)
    return dict(
        shots=len(shots),
        voices=len(events),
        cast=voices,
        onscreen_curves=list(actors),
        camera_frames=n,
        silent_shots=silent,
        no_dialogue_ranges=spans(~active),
        overlaps=overlaps,
        offscreen_lines=[p for p, v in views.items() if any(q == "off" for _, q in v)],
        across_cuts=[p for p, v in views.items() if len(v) > 1],
        min_median_max_gap_seconds=np.round(np.percentile(gaps, [0, 50, 100]), 5).tolist() if gaps else [],
    )


def faststart(path):
    size = path.stat().st_size
    with path.open("rb") as f:
        pos = 0
        while pos + 8 <= size:
            f.seek(pos)
            length = int.from_bytes(f.read(4))
            name = f.read(4)
            if length == 1:
                length = int.from_bytes(f.read(8))
            if name == b"mdat" or length < 8 or pos + length > size:
                return False
            if name == b"moov":
                return True
            pos += length
    return False


def streams(o):
    probe = ["ffprobe", "-v", "error", "-of", "json"]
    info = json.loads(sp.check_output([*probe, "-show_format", "-show_streams", o.movie]))
    write(o.out / "streams.json", info)
    video, audio = info["streams"]
    width = 360 if o.draft else 720
    height = width * 16 // 9
    for stream, expected in [
        (
            video,
            dict(
                codec_name="h264",
                profile="High",
                width=width,
                height=height,
                pix_fmt="yuv420p",
                color_range="tv",
                color_space="bt709",
                color_transfer="bt709",
                color_primaries="bt709",
                r_frame_rate="30/1",
                avg_frame_rate="30/1",
                nb_frames=str(o.count),
                start_pts=0,
            ),
        ),
        (
            audio,
            dict(
                codec_name="aac",
                profile="LC",
                sample_rate="48000",
                channels=2,
                channel_layout="stereo",
                start_pts=0,
            ),
        ),
    ]:
        for key, want in expected.items():
            require(stream.get(key) == want, f"{key} expected {want}, got {stream.get(key)}")
    durations = [float(s["duration"]) for s in (video, audio, info["format"])]
    require(max(abs(d - o.count / FPS) for d in durations) < 0.002, f"Durations {durations} vs {o.count / FPS}")
    pts = json.loads(
        sp.check_output([*probe, "-select_streams", "v:0", "-show_entries", "frame=pts", o.movie])
    )["frames"]
    require(len(pts) == o.count, "Unexpected decoded frame count")
    base = Fraction(video["time_base"])
    err = max(abs(int(row["pts"]) * base - Fraction(f, FPS)) for f, row in enumerate(pts))
    require(err == 0, f"Video presentation clock error {err} s")
    require(faststart(o.movie), "moov does not precede mdat")
    with o.movie.open("rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    return dict(
        file=str(o.movie),
        sha256=sha,
        bytes=o.movie.stat().st_size,
        faststart=True,
        frames=o.count,
        duration_seconds=o.count / FPS,
        track_seconds=dict(zip(["video", "audio", "file"], durations)),
        video=f"{width}x{height} 30/1 H.264 High yuv420p BT.709",
        video_max_timestamp_error_s=float(err),
        audio="AAC-LC stereo 48000",
        audio_bps=int(audio["bit_rate"]),
    )


LOUDNESS = ("-map", "0:a:0", "-af", "ebur128=peak=true:framelog=verbose", "-f", "null", "-")


def level_issues(loudness, peak):
    issues = []
    if not -16.5 <= loudness <= -13.8:
        issues.append(f"{loudness} LUFS (need -16.5 to -13.8)")
    if not peak <= -1:
        issues.append(f"{peak} dBTP (max -1)")
    return issues


def loudness_summary(summary):
    values = []
    for key, unit in (("I", "LUFS"), ("Peak", "dBFS")):
        match = re.search(rf"(?m)^\s*{key}:\s*([+-]?\d+(?:\.\d+)?)\s+{unit}\s*$", summary)
        if not match or not np.isfinite(value := float(match[1])):
            raise ValueError(f"Missing or invalid FFmpeg {key} ({unit}), inspect loudness.txt")
        values.append(value)
    return values


def decode(o):
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-xerror",
        "-i",
        o.movie,
        "-map",
        "0:v:0",
        "-fps_mode",
        "passthrough",
        "-f",
        "framehash",
        "-hash",
        "murmur3",
        "-",
        *LOUDNESS,
    ]
    res = sp.run(cmd, check=True, text=True, capture_output=True)
    (o.out / "framehash.txt").write_text(res.stdout)
    hashes = [row.split(",")[-1].strip() for row in res.stdout.splitlines() if row and not row.startswith("#")]
    require(len(hashes) == o.count, "Incomplete full-resolution decode")
    summary = res.stderr.rsplit("Summary:", 1)[-1]
    (o.out / "loudness.txt").write_text(summary)
    require("Summary:" in res.stderr, "Missing FFmpeg loudness summary, inspect loudness.txt")
    loudness, peak = loudness_summary(summary)
    return hashes, dict(full_decode="pass", integrated_LUFS=loudness, true_peak_dBTP=peak)


def held(shot, a, b):
    """Parts of [a, b) that the shot's declared hold does not explain."""
    hold = shot.get("hold")
    if not hold:
        return [(a, b)]
    return [(x, y) for x, y in ((a, min(b, hold["start"])), (max(a, hold["end"]), b)) if x < y]


def expected(o, images, cameras, a, b):
    """How much the scene should change from frame a to frame b because of the camera alone."""
    y = stillness.luma(images[a])
    return stillness.camera_change(y, cameras[a], cameras[b], o.track.hidden(a, *y.shape))


def quiet(o, runs, images, duplicates):
    """Sort still stretches into declared, undeclared and frozen while the camera was directed to move."""
    cameras = [row[1:] for row in read(o.episode / "cameras.json")["frames"]]
    frozen, repeats, unexplained = [], [], []
    for start, end in runs:
        shot = next(s for s in o.board["shots"] if s["start"] <= start < s["end"])
        for a, b in held(shot, start, end):
            if b - a < stillness.SHORTEST:
                continue
            if expected(o, images, cameras, a, b - 1) >= FROZEN:
                frozen.append([a, b])
            elif b - a >= stillness.NOTICEABLE:
                unexplained.append(dict(shot=str(shot["id"]), start=a, end=b))
    for f in np.flatnonzero(duplicates).tolist():
        shot = next(s for s in o.board["shots"] if s["start"] <= f < s["end"])
        if f > shot["start"] and held(shot, f, f + 1) and expected(o, images, cameras, f - 1, f) >= FROZEN:
            repeats.append(f)
    return frozen, repeats, unexplained


def see(o, frames):
    """The command that shows these frames, a list of numbers or a (start, end) stretch."""
    if isinstance(frames, tuple):
        a, b = frames
        shown = f"{a}:{b}:{max(1, -(-(b - a) // 12))}"
    else:
        shown = ",".join(map(str, frames[:12]))
    movie = f" --movie {o.movie.resolve().relative_to(o.root.resolve())}" if o.draft else ""
    return f"See corner review {o.ep.removeprefix('part')} --frames {shown} --sheet{movie}"


def notice(o, row):
    """One warning a filmmaker can act on: what, where, and how to look at it."""
    a, b = row["start"], row["end"]
    return (f"WARN {row['shot']} stands still for {(b - a) / FPS:.1f} s, frames {a} to {b}. "
            f'If that is meant, give the shot a "hold" reason. {see(o, (a, b))}')


def pictured(o, key, found):
    """A failed picture check in words, its frames, and the command that shows them."""
    if key == "near_freeze_ranges":
        runs, look = found, tuple(found[0])
    else:
        mask = np.zeros(o.count + 1, dtype=bool)
        mask[found] = True
        runs = spans(mask)
        look = tuple(runs[0]) if key == "suspect_exposure" else sorted(
            {f for frame in found[:6] for f in (frame - 1, frame) if f >= 0})
    shown = ", ".join(f"{a} to {b - 1}" if b - a > 1 else str(a) for a, b in runs[:4])
    more = f" and {len(runs) - 4} more places" if len(runs) > 4 else ""
    return f"{MEANING[key]}, frames {shown}{more}. {see(o, look)}"


def picture(o, seen, hashes):
    data, runs, images = seen
    body = np.ones(o.count, dtype=bool)
    body[o.cuts] = False
    duplicates = np.r_[False, np.equal(hashes[:-1], hashes[1:])]
    frozen, repeats, unexplained = quiet(o, runs, images, duplicates)
    for row in unexplained:
        print(notice(o, row), flush=True)
    return dict(
        luma_measurement="180x320 RGB downsample, Rec.709 coefficients, every frame, subtitles left out",
        duplicate_test="Adjacent Murmur3 hashes of full decoded YUV frames",
        noncut_extrema_frame_value=extrema(data, o.cuts),
        min_std_any_frame=float(data[:, 2].min()),
        darkest=int(data[:, 1].argmin()),
        brightest=int(data[:, 1].argmax()),
        suspect_exposure=np.flatnonzero(stillness.suspect(data[:, 2], data[:, 4], data[:, 5])).tolist(),
        large_changes=np.flatnonzero(body & (data[:, 3] > stillness.JUMP)).tolist(),
        intentional_holds=[dict(s["hold"], shot=str(s["id"])) for s in o.board["shots"] if s.get("hold")],
        duplicate_frames=np.flatnonzero(duplicates).tolist(),
        unexpected_duplicates=repeats,
        zero_motion_noncut_frames=int(((data[:, 3] == 0) & body).sum()),
        still_ranges=[list(r) for r in runs],
        undeclared_stills=unexplained,
        near_freeze_ranges=frozen,
    )


def sync(o):
    rate, pcm = wavfile.read(o.episode / "audio" / "mix.wav")
    n = o.count * STEP
    require(rate == RATE and pcm.shape == (n, 2) and np.isfinite(pcm).all(), "Invalid PCM mix")
    reference = pcm.mean(1, dtype=float)
    if np.issubdtype(pcm.dtype, np.integer):
        reference /= float(np.iinfo(pcm.dtype).max) + 1
    block = sp.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", o.movie, "-map", "0:a:0", "-f", "f32le", "-"]
    )
    decoded = np.frombuffer(block, np.float32).reshape(-1, 2).mean(1, dtype=float)
    require(abs(len(decoded) - n) <= 1024, "Unexpected AAC padding")
    power = np.r_[0.0, np.cumsum(reference**2)]
    margin = 1024
    windows = []
    cuts = np.linspace(margin, min(n, len(decoded)) - margin, 4, dtype=int)
    for lo, hi in zip(cuts, cuts[1:]):
        length = min(RATE, int(hi - lo))
        require(length > 0, "Insufficient audio for three sync windows")
        candidates = np.arange(lo, hi - length + 1, RATE // 10)
        energies = power[candidates + length] - power[candidates]
        pos = int(candidates[energies.argmax()])
        require(energies.max() > 1e-10, f"No active PCM signal in samples {lo} to {hi}")
        x = reference[pos : pos + length]
        y = decoded[pos - margin : pos + length + margin]
        c = correlate(y, x, mode="valid", method="fft")
        peak = int(c.argmax())
        ratio = float(c[peak] / max(1e-12, np.linalg.norm(x) * np.linalg.norm(y[peak : peak + length])))
        windows.append(dict(start_sample=pos, length=length, delay_samples=peak - margin, correlation=ratio))
    return dict(
        mix_samples_per_channel=n,
        decoded_samples_including_padding=len(decoded),
        sync_windows=windows,
        pcm_to_aac_delay_samples=[w["delay_samples"] for w in windows],
    )


def verify(o):
    """Four independent readings of the movie at once, judged in a fixed order."""
    start = time.monotonic()
    report = o.out / "checks.json"
    write(report, dict(status="incomplete", file=str(o.movie)))
    results = editorial(o)
    with ThreadPoolExecutor(4) as readers:
        container, frames, sound, pages = (readers.submit(job, o) for job in (streams, decode, sync, review))
        results.update(container.result())
        hashes, audio = frames.result()
        results.update(audio)
        results.update(sound.result())
        results.update(picture(o, pages.result(), hashes))
    failures = []
    if level_issues(results["integrated_LUFS"], results["true_peak_dBTP"]):
        failures.append("Loudness or peak headroom")
    if any(abs(w["delay_samples"]) > 1 or w["correlation"] < 0.90 for w in results["sync_windows"]):
        failures.append("PCM to AAC synchronization")
    for key in ["suspect_exposure", "unexpected_duplicates", "near_freeze_ranges", "large_changes"]:
        if results[key]:
            failures.append(key)
    results.update(
        status="fail" if failures else "pass",
        failures=failures,
        verification_seconds=round(time.monotonic() - start, 2),
    )
    write(report, results)
    for key in [
        "status",
        "frames",
        "integrated_LUFS",
        "true_peak_dBTP",
        "pcm_to_aac_delay_samples",
        "noncut_extrema_frame_value",
        "verification_seconds",
    ]:
        print(key, results[key])
    for failure in failures:
        if failure == "Loudness or peak headroom":
            detail = f"{results['integrated_LUFS']} LUFS (-16.5 to -13.8), {results['true_peak_dBTP']} dBTP (max -1)"
        elif failure == "PCM to AAC synchronization":
            detail = results["sync_windows"]
        else:
            detail = pictured(o, failure, results[failure])
        print("FAIL", failure, detail, flush=True)
    require(not failures, f"Inspect {report} for {failures}")


if __name__ == "__main__":
    verify(arguments(__doc__))
