#!/usr/bin/env python3
"""tank3d: synth bed + ticks on cuts -> mix with VO -> two-pass loudnorm to -16 LUFS."""
import json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np

HERE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
SR = 48000
VO = HERE / "vo"


def read_wav(p):
    with wave.open(str(p)) as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    return x


def write_wav(p, x):
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def rms(x):
    return float(np.sqrt(np.mean(x ** 2) + 1e-12))


def tone(f, m):
    t = np.arange(m) / SR
    return (np.sin(2 * np.pi * f * t) + 0.30 * np.sin(2 * np.pi * 2 * f * t)
            + 0.10 * np.sin(2 * np.pi * 3 * f * t))


def main():
    tl = json.loads((HERE / "timeline.json").read_text())
    total = float(tl["total"])
    vo = read_wav(VO / "all.wav")[:int(total * SR)]
    n = int(total * SR)
    vo = np.pad(vo, (0, n - len(vo)))

    # ---- bed: slow low drone, drifting voicings ----
    rng = np.random.default_rng(20261130)
    x = np.zeros(n)
    roots = [55.0, 49.0, 55.0, 61.74, 49.0, 55.0]
    seg = n // len(roots)
    for i, r in enumerate(roots):
        a, b = i * seg, min(n, (i + 1) * seg + seg // 3)
        m = b - a
        v = tone(r, m) * 0.55 + tone(r * 1.5, m) * 0.18 + tone(r * 2.0, m) * 0.10
        t = np.arange(m) / SR
        v *= 0.66 + 0.34 * np.sin(2 * np.pi * 0.035 * t + i * 1.1)
        w = np.ones(m)
        ramp = int(1.6 * SR)
        w[:ramp] = np.linspace(0, 1, ramp)
        w[-ramp:] = np.linspace(1, 0, ramp)
        x[a:a + m] += v * w

    # air
    noise = rng.normal(0, 1, n)
    for _ in range(2):
        noise = np.convolve(noise, np.ones(190) / 190, mode="same")
    x += noise * 0.5

    # idle pulse, one every 1.1 s
    ph = 0.0
    while ph < total - 0.2:
        i = int(ph * SR); m = int(0.22 * SR)
        if i + m < n:
            tt = np.arange(m) / SR
            thump = np.sin(2 * np.pi * 46 * tt) * np.exp(-tt / 0.055)
            x[i:i + m] += thump * 0.35
        ph += 1.1

    # tick on every cut
    for s in tl["shots"][1:]:
        i = int(float(s["start"]) * SR)
        m = int(0.09 * SR)
        if i + m < n:
            tick = np.sin(2 * np.pi * 820 * np.arange(m) / SR) * np.exp(-np.arange(m) / (0.015 * SR))
            x[i:i + m] += tick * 0.09

    x = x - x.mean()
    bed = x / max(1e-9, np.abs(x).max())

    # ---- balance: bed ~10 dB under the voice ----
    act = np.abs(vo) > 1e-4
    vo_rms = rms(vo[act]) if act.any() else rms(vo)
    bed_rms = rms(bed)
    gain = vo_rms / (bed_rms * 10 ** (10 / 20.0))
    bed = bed * gain
    write_wav(VO / "bed.wav", bed)

    pre = vo * 1.15 + bed
    write_wav(VO / "pre.wav", pre)
    print("VO:bed = %.1f dB" % (20 * np.log10(vo_rms / (bed_rms * gain))))

    # ---- two-pass loudnorm ----
    probe = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(VO / "pre.wav"),
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    js = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", probe, re.S).group(0)
    m = json.loads(js)
    af = ("loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=%s:measured_LRA=%s:"
          "measured_TP=%s:measured_thresh=%s:offset=%s:linear=true" %
          (m["input_i"], m["input_lra"], m["input_tp"], m["input_thresh"], m["target_offset"]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(VO / "pre.wav"),
                    "-af", af + ",alimiter=limit=0.78:level=false:attack=5:release=60,aresample=48000", "-ac", "1", str(VO / "mix.wav")], check=True)
    print("OK bed+mix")


if __name__ == "__main__":
    main()
