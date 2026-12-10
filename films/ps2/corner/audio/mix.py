"""audio/mix.py - the corner film's soundtrack, placed on the picture's frame clock (30 fps, 1710 f).

Part One  f0-899    street ambience (looped Sao bed) + the song (music/skyline_car_song.mp3 0:00-0:30)
          f896      door slam (blocking.json: door shut at f896); the synth cuts on that frame
Part Two  f900-1649 engine hum only, under the three alba VO takes
          f1650-    silence (cut to black)
Writes audio/stems/*.wav and audio/premix.wav (48 kHz stereo, unnormalised); mix.sh loudnorms it.
"""
import json, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR, FPS = 48000, 30
D = json.load(open(os.path.join(ROOT, "blocking.json")))
N_FRAMES = D["frames"]
SH = {s["name"]: s for s in D["shots"]}
P2 = SH["dialogue"]["from"]                       # 900
BLACK = SH["black"]["from"]                       # 1650
door = D["door"]
SLAM_F = max(i for i, a in enumerate(door) if a) + 1   # first frame the door is shut again: 896
N = int(round(N_FRAMES / FPS * SR))

def fr(f): return int(round(f / FPS * SR))
def db(x): return 10 ** (x / 20)

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2",
                          "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def write(path, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR),
                    "-i", "-", "-c:a", "pcm_s24le", path], input=x.astype(np.float32).tobytes(),
                   check=True)

def place(bus, clip, at, gain=1.0):
    end = min(len(bus), at + len(clip))
    if end > at:
        bus[at:end] += clip[:end - at] * gain

def loop_bed(clip, length, xf=1.5):
    """loop a Sao clip to length with equal-power crossfades of xf seconds."""
    x = int(xf * SR)
    out = np.zeros((length + len(clip), 2), np.float32)
    fin = np.sqrt(np.linspace(0, 1, x))[:, None]
    fout = np.sqrt(np.linspace(1, 0, x))[:, None]
    pos, first = 0, True
    while pos < length:
        c = clip.copy()
        if not first:
            c[:x] *= fin
        c[-x:] *= fout
        out[pos:pos + len(c)] += c
        pos += len(c) - x
        first = False
    return out[:length]

def ramp(x, a, b):
    """fade in a s, fade out b s (anti-click; b=0.005 is a 'hard' cut)."""
    n = len(x); ia, ib = int(a * SR), int(b * SR)
    if ia: x[:ia] *= np.linspace(0, 1, ia)[:, None]
    if ib: x[n - ib:] *= np.linspace(1, 0, ib)[:, None]
    return x

def trim_lead(clip, thresh=db(-40)):
    i = int(np.argmax(np.abs(clip).max(1) > thresh))
    return clip[max(0, i - int(0.01 * SR)):]

# ---- Part One: street ambience, f0 -> f900 (runs under the slam; hard cut at the picture cut)
street = ramp(loop_bed(load(f"{HERE}/sfx/street.wav"), fr(P2)), 0.3, 0.005)

# ---- Part One: tense synth, f0 -> SLAM_F. A drone on A1 (retriggered, crossfaded), a heartbeat
# pulse on A2 that tightens, and a minor pad (C3 / E3, then F2 for the turn) - building to the slam
# the score (owner, 2026-12-09): work/skyline_car_song.mp3 from 0:00 - its dark low intro under the
# wait (centroid ~600 Hz to 8 s), the build as he walks (8-18 s), full from 18 s - cut dead on the slam
SONG_IN = 0.0
song = load(f"{HERE}/music/skyline_car_song.mp3")[int(SONG_IN * SR):]
synth = np.zeros((N, 2), np.float32)
send = fr(SLAM_F)
synth[:send] = song[:send]
synth[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
synth[send - int(0.004 * SR):send] *= np.linspace(1, 0, int(0.004 * SR))[:, None]   # THE CUT

# ---- the door slam, its transient on SLAM_F
slam = trim_lead(load(f"{HERE}/sfx/slam.wav"))

# ---- Part Two: engine hum f900 -> f1650, hard in on the cut, hard out to black
engine = ramp(loop_bed(load(f"{HERE}/sfx/engine.wav"), fr(BLACK) - fr(P2)), 0.005, 0.005)

# ---- VO: the measured takes, placed in Part Two (s from the dialogue's first frame)
# one alba take (audio/vo/take.wav) split at its pauses, so the voice is the same man throughout
# t1 speech ends 4.57 s in; t2 has 0.15 s lead, t3 0.30 s: 1.5 s beat, then 2.0 s beat
VO = [("t1", 2.0), ("t2", 7.92), ("t3", 10.45)]

bus = {k: np.zeros((N, 2), np.float32) for k in ("street", "synth", "slam", "engine", "vo")}
place(bus["street"], street, 0, db(-13.5))
bus["synth"] += synth * db(-4.0)
place(bus["slam"], slam, fr(SLAM_F), db(0))
place(bus["engine"], engine, fr(P2), db(-16.5))
for name, s in VO:
    place(bus["vo"], load(f"{HERE}/vo/{name}.wav"), fr(P2) + int(s * SR), db(0))
for k in bus:                                         # nothing after the cut to black
    bus[k][fr(BLACK):] = 0.0

os.makedirs(f"{HERE}/stems", exist_ok=True)
for k, x in bus.items():
    write(f"{HERE}/stems/{k}.wav", x)
write(f"{HERE}/premix.wav", sum(bus.values()))
print("slam at f%d (%.3f s); part two f%d-%d; black f%d; %d samples = %.3f s"
      % (SLAM_F, SLAM_F / FPS, P2, BLACK - 1, BLACK, N, N / SR))
for name, s in VO:
    print("  %s at %.3f s (f%d)" % (name, P2 / FPS + s, P2 + round(s * FPS)))
