"""verify out/part2 masters against storyboard/storyboard.json: format, cuts, line placement, radio, silence."""
import json, os, subprocess, sys
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
B = json.load(open(f"{ROOT}/storyboard/storyboard.json"))
P = json.load(open(f"{ROOT}/audio/part2/placement.json"))
MS, MSIL = f"{ROOT}/out/part2/master_sound.mp4", f"{ROOT}/out/part2/master_silent.mp4"
FPS, NF, W, H = B["fps"], B["frames"], B["format"]["width"], B["format"]["height"]
fails = []

def probe(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
                        "stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,duration:format=duration",
                        "-of", "json", p], capture_output=True, text=True, check=True).stdout
    return json.loads(o)
for p in (MSIL, MS):
    j = probe(p); v = [s for s in j["streams"] if s["codec_type"] == "video"][0]
    a = [s for s in j["streams"] if s["codec_type"] == "audio"]
    num, den = map(int, v["r_frame_rate"].split("/"))
    ok = v["width"] == W and v["height"] == H and num / den == FPS and int(v["nb_read_frames"]) == NF \
        and abs(float(j["format"]["duration"]) - B["runtime_seconds"]) < 0.02
    print("%s: %dx%d %s fps, %s frames, %.3f s, audio=%s  [%s]" % (os.path.basename(p), v["width"], v["height"],
          v["r_frame_rate"], v["nb_read_frames"], float(j["format"]["duration"]),
          a[0]["codec_name"] + " " + a[0]["duration"] + " s" if a else "none", "MATCH" if ok else "MISMATCH"))
    if not ok: fails.append(p)

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MSIL, "-vf", "scale=90:160", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                     capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(np.float32)
d = np.r_[0, np.abs(np.diff(fr, axis=0)).mean((1, 2))]

ar = subprocess.run(["ffmpeg", "-v", "error", "-i", MS, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True).stdout
au = np.frombuffer(ar, np.float32)
vo = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{ROOT}/audio/part2/stems/vo.wav", "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True).stdout
vo = np.frombuffer(vo, np.float32)
def onset(x, t0, win=0.4, after=0.0):
    a, b = max(int(t0 * 48000) - int(0.1 * 48000), int(after * 48000) + 1), int((t0 + win) * 48000)
    seg = np.abs(x[max(0, a):b]); th = 10 ** (-45 / 20)
    i = np.argmax(seg > th) if (seg > th).any() else -1
    return None if i < 0 else (max(0, a) + i) / 48000

print("\nshot  board in   frames  cut found      line(s): board in-point -> onset in master audio")
for s in B["shots"]:
    f0 = round(s["start_s"] * FPS); n = s["frames"]
    inner = d[f0 + 2:f0 + n - 1]
    cut_ok = True; cut_txt = "start" if f0 == 0 else ""
    if f0:
        ratio = d[f0] / max(1e-6, np.median(inner))
        cut_ok = ratio > 3.0 and d[f0] == d[max(0, f0 - 3):f0 + 4].max()
        cut_txt = "f%d %.0fx" % (f0, ratio)
    lines = [l for l in P["lines"] if l["shot"] == s["id"]]
    lt = []
    for li, l in enumerate(lines):
        on = onset(vo, l["start_s"], after=lines[li - 1]["end_s"] if li else 0.0)
        ok = on is not None and abs(on - l["start_s"]) <= 0.06 and l["end_s"] <= s["start_s"] + s["duration_s"] + 1e-6
        if l is lines[0]:
            ok = ok and abs(l["start_s"] - s["start_s"]) < 1e-6
        lt.append("%s %.3f->%s%s" % (l["speaker"], l["start_s"], "%.3f" % on if on is not None else "none", "" if ok else " BAD"))
        cut_ok = cut_ok and ok
    status = "MATCH" if cut_ok else "MISMATCH"
    if not cut_ok: fails.append(s["id"])
    print("%s  %6.2f s  %4d    %-12s  %s  [%s]" % (s["id"], s["start_s"], n, cut_txt, "; ".join(lt) or "-", status))

ov = [(a["shot"], b["shot"]) for a, b in zip(P["lines"], P["lines"][1:]) if b["start_s"] < a["end_s"]]
print("\noverlapping lines:", ov or "none")
radio = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{ROOT}/audio/part2/stems/radio.wav", "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True).stdout
radio = np.frombuffer(radio, np.float32)
cut = int(B["music"]["out_s"] * 48000)
pre = np.abs(radio[cut - 4800:cut - 240]).max(); post = np.abs(radio[cut:]).max()
print("radio: peak in the 0.1 s before %.2f s = %.4f; after = %.6f  [%s]" % (B["music"]["out_s"], pre, post, "MATCH" if post == 0 and pre > 0 else "MISMATCH"))
s22 = int(B["shots"][-1]["start_s"] * 48000)
tail = np.abs(au[s22 + 2400:]).max()
print("shot 22 (from %.2f s): peak %.6f in master audio  [%s]" % (B["shots"][-1]["start_s"], tail, "MATCH (silence)" if tail < 1e-3 else "MISMATCH"))
if post != 0 or tail >= 1e-3 or ov: fails.append("audio")
print("\nRESULT:", "ALL MATCH" if not fails else "MISMATCHES: %s" % fails)
