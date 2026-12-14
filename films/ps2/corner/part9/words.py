from faster_whisper import WhisperModel
import json, sys, subprocess as sp, numpy as np

m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=4, local_files_only=True)
test = json.load(open("out/part9/audition.json"))
if len(sys.argv) == 1:
    cases = [
        (r["take"], r["path"], 0, 7)
        for r in test
        if r["id"] in ["what", "means", "once", "forever", "here", "how", "eat"]
    ]
else:
    cases = [
        (r["id"], sys.argv[1], r["start"] / 30, r["samples"] / 48000)
        for r in json.load(open("part9/performance.json"))
    ]
for take, path, a, d in cases:
    x = np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-ss",
                str(a),
                "-i",
                path,
                "-t",
                str(d),
                "-ar",
                "16000",
                "-ac",
                "1",
                "-f",
                "f32le",
                "-",
            ]
        ),
        np.float32,
    )
    words = [
        (w.word, round(float(w.probability), 2))
        for s in m.transcribe(np.pad(x, (3000, 8000)), word_timestamps=True, beam_size=5, language="en")[0]
        for w in s.words
    ]
    print(take, words, flush=True)
