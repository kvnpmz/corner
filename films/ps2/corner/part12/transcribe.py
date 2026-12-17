import subprocess, numpy as np
import sys
from faster_whisper import WhisperModel

model = WhisperModel(__import__("glob").glob("/root/.cache/huggingface/hub/models--Systran--faster-whisper-medium.en/snapshots/*")[0], device="cpu", compute_type="int8", cpu_threads=4, local_files_only=True)
for f in sys.argv[1:]:
    print(f)
    for seg in model.transcribe(
        np.frombuffer(
            subprocess.check_output(
                ["ffmpeg", "-loglevel", "error", "-i", f, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"]
            ),
            np.float32,
        ),
        beam_size=5,
        word_timestamps=True,
        condition_on_previous_text=False,
    )[0]:
        print(
            round(seg.start, 2),
            round(seg.end, 2),
            seg.text,
            [(w.word, round(w.probability, 2)) for w in seg.words if w.probability < 0.45],
        )
