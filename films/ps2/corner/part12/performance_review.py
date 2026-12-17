import readings
"""Measure the encoded reads independently, including silent recognition after the last line."""

from pathlib import Path
import sys, json
import numpy as np
from sound import raw, wav, rate, speech, dump, wavfile, digest
from storage import output

movie = output(sys.argv[1])
draft = movie.name in {"review.mp4", "workprint.mp4"}
area = output(
    "out/part12/early/checks"
    if "early" in movie.parts
    else "out/part12/review"
    if draft
    else "out/part12/verification"
)
area.mkdir(exist_ok=True, parents=True)
lines = json.load(open("part12/performance.json"))
edit = json.load(open("part12/shots.json"))
n = edit["frames"] * 1600
audio = raw(movie)[:n].astype(float)/np.sqrt(2)
assert len(audio) == n and 1500<=n/1600<=1800


def openstem(k):
    hz, mat = wavfile.read(Path("audio/part12") / (k + ".wav"))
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
        original_vs_voice=corr(source, openstem(event['speaker'])[a:b]),
        voice_vs_encoded=corr(vo[a:b], audio[a:b]),
        mix_vs_encoded=corr(pcm[a:b], audio[a:b]),
        encoded_rms_db=rms(audio[a:b]),
        word_target=event["text"],
    )
    assert metrics[key]["original_vs_voice"] > 0.99
    assert metrics[key]["voice_vs_encoded"] > 0.90
    assert metrics[key]["mix_vs_encoded"] > 0.99
from board import lines as script
assert len(lines)==len(script)==28
assert [(q['id'],q['speaker'],q['text']) for q in lines]==[r[:3] for r in script]
assert lines[0]['text']=='KISS!' and lines[-1]['text']=="Gus, I come up in the car."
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
music_hash=digest(Path('audio/part12/music.wav'))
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
