"""Measure the encoded reads independently, including silent recognition after the last line."""

from pathlib import Path
import sys, json
import numpy as np
from sound import raw, wav, rate, speech, dump, wavfile, digest
from storage import output

movie = output(sys.argv[1])
draft = movie.name in {"review.mp4", "workprint.mp4"}
area = output(
    "out/part9/early/checks"
    if "early" in movie.parts
    else "out/part9/review"
    if draft
    else "out/part9/verification"
)
area.mkdir(exist_ok=True, parents=True)
lines = json.load(open("part9/performance.json"))
edit = json.load(open("part9/shots.json"))
n = edit["frames"] * 1600
audio = raw(movie)[:n].astype(float)
assert len(audio) == n


def openstem(k):
    hz, mat = wavfile.read(Path("audio/part9") / (k + ".wav"))
    assert hz == rate and mat.shape == (n, 2)
    if mat.dtype == np.int32:
        mat = mat.astype(float) / 2147483648
    return mat.mean(1, dtype=float)


def rms(x):
    return round(float(20 * np.log10(max(1.0e-10, np.mean(x**2) ** 0.5))), 2)


def corr(a, b):
    return round(float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b))), 6)


pcm = openstem("mix")
vo = openstem("dialogue")
music = openstem("music")
room = openstem("atmos")
metrics = {}
for event in lines:
    a, b = event["startSample"], event["endSample"]
    source = speech(wav(event["path"]))
    assert len(source) == b - a
    key = event["id"]
    metrics[key] = dict(
        original_vs_voice=corr(source, vo[a:b]),
        voice_vs_encoded=corr(vo[a:b], audio[a:b]),
        mix_vs_encoded=corr(pcm[a:b], audio[a:b]),
        encoded_rms_db=rms(audio[a:b]),
        word_target=event["text"],
    )
    assert metrics[key]["original_vs_voice"] > 0.99
    assert metrics[key]["voice_vs_encoded"] > 0.90
    assert metrics[key]["mix_vs_encoded"] > 0.99
words = " ".join(r["text"] for r in lines if r["id"] in ("what", "means", "once", "forever"))
assert (
    words
    == "So what if my girl is ran through, that just means that all of those other guys had her physically one time but I have her heart forever."
)
assert np.count_nonzero(vo[lines[-1]["endSample"] :]) == 0
last = {}
for shot in edit["shots"][-5:]:
    a, b = shot["start"] * 1600, shot["end"] * 1600
    key = shot["id"]
    last[key] = dict(
        music_db=rms(music[a:b]),
        ambience_db=rms(room[a:b]),
        encoded_db=rms(audio[a:b]),
        pcm_vs_encoded=corr(pcm[a:b], audio[a:b]),
    )
    assert last[key]["pcm_vs_encoded"] > 0.98
# This cut uses the approved non-ducked stereo recording through the final frame.
music_hash = digest(Path("audio/part9/music.wav"))
assert music_hash == "a1356264438e9dbd1e6b7cd05f4d527ac75803f5d971526efce640c3873e8ef1"
assert rms(audio[-1600:]) > -70
stats = dict(
    movie_sha256=digest(movie),
    music_sha256=music_hash,
    full_correlation=corr(pcm, audio),
    duration_samples=n,
    events=metrics,
    final_sequence=last,
    dialogue_end=lines[-1]["endSample"],
    last_frame_rms_db=rms(audio[-1600:]),
)
dump(area / "encoded-dialogue.json", stats)
print("AAC correlation against whole PCM", stats["full_correlation"])
print(
    "Minimum of all selected readings against encoded mix",
    min(m["voice_vs_encoded"] for m in metrics.values()),
)
print(last)
print("PASS", len(metrics), "cues. Final frame dBFS", stats["last_frame_rms_db"])
