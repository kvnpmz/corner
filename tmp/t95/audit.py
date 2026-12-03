#!/usr/bin/env python3
"""t95 read-only audio audit. Reads project VO + mix + reference audio; writes JSON/MD."""
import json, wave, hashlib
from pathlib import Path
import numpy as np

PROJ = Path("/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts")
REF = Path("/root/.agentcraft/goose/worktrees/workspace/wren-t95/tmp/t95/ref_48k.wav")
OUT = Path("/root/.agentcraft/goose/worktrees/workspace/wren-t95/tmp/t95")


def load(p):
    with wave.open(str(p), "rb") as w:
        assert w.getsampwidth() == 2, (p, w.getsampwidth())
        sr = w.getframerate()
        n = w.getnframes()
        ch = w.getnchannels()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr, raw


def db(v):
    return 20 * np.log10(max(v, 1e-12))


def rms(x):
    return float(np.sqrt(np.mean(x * x))) if len(x) else 0.0


def run_intervals(mask, sr, min_len):
    """contiguous True runs -> [(start_s,end_s)] with len>=min_len sec"""
    out = []
    if not len(mask):
        return out
    d = np.diff(mask.astype(np.int8))
    starts = list(np.where(d == 1)[0] + 1)
    ends = list(np.where(d == -1)[0] + 1)
    if mask[0]:
        starts = [0] + starts
    if mask[-1]:
        ends = ends + [len(mask)]
    for a, b in zip(starts, ends):
        if (b - a) / sr >= min_len:
            out.append((a / sr, b / sr))
    return out


def spans_report(x, sr, spans):
    res = []
    for a, b in spans:
        i0, i1 = int(round(a * sr)), int(round(b * sr))
        seg = x[i0:i1]
        res.append({
            "t0": round(a, 3), "t1": round(b, 3), "dur": round(b - a, 3),
            "rms_dbfs": round(db(rms(seg)), 2),
            "peak_dbfs": round(db(float(np.max(np.abs(seg))) if len(seg) else 0.0), 2),
            "n": int(len(seg)),
        })
    return res


def active_bounds(x, sr, thresh_db=-45.0, min_run=0.03):
    """audible (above threshold) bounds with min run"""
    frame = max(1, int(0.005 * sr))
    n = len(x) // frame
    if n == 0:
        return None
    e = np.sqrt(np.mean(x[: n * frame].reshape(n, frame) ** 2, axis=1))
    m = e > 10 ** (thresh_db / 20)
    runs = run_intervals(m, sr / frame, min_run)
    if not runs:
        return None
    return round(runs[0][0], 3), round(runs[-1][1], 3), len(runs)


def ncc(a, b):
    """normalized cross-correlation, best over lags (FFT)"""
    n = len(a) + len(b) - 1
    nf = 1 << (n - 1).bit_length()
    A = np.fft.rfft(a - a.mean(), nf)
    B = np.fft.rfft(b - b.mean(), nf)
    c = np.fft.irfft(A * np.conj(B), nf)
    denom = np.sqrt(np.sum((a - a.mean()) ** 2) * np.sum((b - b.mean()) ** 2))
    k = int(np.argmax(np.abs(c)))
    lag = k if k < len(b) else k - nf
    return float(np.abs(c[k]) / denom), lag


mix, sr, mix_raw = load(PROJ / "edit" / "mix.wav")
ref, ref_sr, _ = load(REF)
assert ref_sr == sr == 48000

# --- 1. exact zero / near-zero runs in mix
zero = mix == 0.0
zero_runs = run_intervals(zero, sr, 0.02)
near = np.abs(mix) < 10 ** (-60 / 20)
near_runs = run_intervals(near, sr, 0.02)
near50 = np.abs(mix) < 10 ** (-50 / 20)
near50_runs = run_intervals(near50, sr, 0.02)

# --- story / clauses
story = json.loads((PROJ / "story.json").read_text())
clauses = json.loads((PROJ / "clauses.json").read_text())["clauses"]
vo = json.loads((PROJ / "vo" / "vo.json").read_text())
words = json.loads((PROJ / "vo" / "words.json").read_text())

vo_info = []
for c in clauses:
    cid = c["id"]
    x, sr2, raw = load(PROJ / vo[cid]["file"])
    info = {
        "id": cid, "file": vo[cid]["file"], "file_dur": round(len(x) / sr2, 3),
        "header_dur": vo[cid]["dur"], "sr": sr2, "samples": len(x),
        "pcm_md5": hashlib.md5(raw).hexdigest(),
        "text": c["text"], "ref_t0": c["ref_t0"], "ref_t1": c["ref_t1"],
        "scene_start": next(s["start"] for s in story["scenes"] if s["id"] == cid),
        "scene_dur": next(s["dur"] for s in story["scenes"] if s["id"] == cid),
        "n_words": len(vo[cid]["words"]),
        "word_first": vo[cid]["words"][0],
        "word_last": vo[cid]["words"][-1],
    }
    info["active"] = active_bounds(x, sr2)
    info["full_rms_dbfs"] = round(db(rms(x)), 2)
    info["full_peak_dbfs"] = round(db(float(np.max(np.abs(x)))), 2)
    # leading / trailing silence length
    if info["active"]:
        info["lead_sil"] = info["active"][0]
        info["trail_sil"] = round(info["file_dur"] - info["active"][1], 3)
    vo_info.append(info)

# --- 2. overlap pairs
def overlap(a, b):
    a0 = float(a["scene_start"]); a1 = a0 + a["file_dur"]
    b0 = float(b["scene_start"]); b1 = b0 + b["file_dur"]
    lo, hi = max(a0, b0), min(a1, b1)
    return round(lo, 3), round(hi, 3), round(max(0.0, hi - lo), 3)

byid = {v["id"]: v for v in vo_info}
pairs = [("c02", "c03"), ("c09", "c10"), ("c13", "c14")]
overlaps = []
for a, b in pairs:
    lo, hi, ov = overlap(byid[a], byid[b])
    seg = mix[int(lo * sr):int(hi * sr)]
    # reference RMS in same interval
    rseg = ref[int(lo * sr):int(hi * sr)] if hi <= len(ref) / sr else np.zeros(0)
    # NCC of the two raw files to show duplicate content
    xa, _, _ = load(PROJ / byid[a]["file"])
    xb, _, _ = load(PROJ / byid[b]["file"])
    # align on b start: compare a with b prefix (and a prefix vs b suffix)
    n = min(len(xa), len(xb))
    ncc_prefix, lag_prefix = ncc(xa[:n], xb[:n])
    n2 = min(len(xa), len(xb))
    # also compare a against b fully at all lags (best lag)
    cval, clag = ncc(xa, xb)
    overlaps.append({
        "a": a, "b": b, "a_span": [round(float(byid[a]["scene_start"]), 3),
                                   round(float(byid[a]["scene_start"]) + byid[a]["file_dur"], 3)],
        "b_span": [round(float(byid[b]["scene_start"]), 3),
                   round(float(byid[b]["scene_start"]) + byid[b]["file_dur"], 3)],
        "overlap": [lo, hi, ov],
        "mix_overlap_rms_dbfs": round(db(rms(seg)), 2),
        "mix_overlap_peak_dbfs": round(db(float(np.max(np.abs(seg))) if len(seg) else 0), 2),
        "ref_overlap_rms_dbfs": round(db(rms(rseg)), 2),
        "ncc_same_start": round(ncc_prefix, 4),
        "ncc_best_lag_sec": round(clag / sr, 4),
        "ncc_best": round(cval, 4),
        "text_a": byid[a]["text"], "text_b": byid[b]["text"],
    })

# pair c12/c14 (identical size)
x12, _, _ = load(PROJ / "vo" / "c12.wav")
x14, _, _ = load(PROJ / "vo" / "c14.wav")
n = min(len(x12), len(x14))
c12_14 = {"ncc_same_start": round(ncc(x12[:n], x14[:n])[0], 4),
          "pcm_equal": hashlib.md5((PROJ / "vo" / "c12.wav").read_bytes()).hexdigest() ==
                        hashlib.md5((PROJ / "vo" / "c14.wav").read_bytes()).hexdigest()}

# --- 3. reported + detected spans, mix vs reference
reported = [(16.0, 22.0), (33.1, 36.6)]
report_spans = spans_report(mix, sr, reported)
ref_report_spans = spans_report(ref, sr, reported)

# silence spans of interest (>=0.25 s) with owning clause
def owner(a, b):
    # clip on timeline at a: which scene covers it, and which VO wav is audible there
    ret = []
    for v in vo_info:
        s = float(v["scene_start"]); e = s + v["file_dur"]
        if e > a and s < b:
            ret.append({"id": v["id"], "audible": [round(max(s, a), 3), round(min(e, b), 3)]})
    return ret

silence_table = []
for a, b in zero_runs:
    if b - a >= 0.25:
        rseg = ref[int(a * sr):int(b * sr)]
        silence_table.append({
            "span": [round(a, 3), round(b, 3)], "dur": round(b - a, 3),
            "mix_rms_dbfs": round(db(rms(mix[int(a * sr):int(b * sr)])), 2),
            "mix_peak_dbfs": round(db(float(np.max(np.abs(mix[int(a * sr):int(b * sr)]))) if b > a else 0), 2),
            "ref_rms_dbfs": round(db(rms(rseg)), 2),
            "ref_peak_dbfs": round(db(float(np.max(np.abs(rseg))) if len(rseg) else 0), 2),
            "clauses_in_span": owner(a, b),
        })

# reference speech fractions in reported spans
def speech_frac(x, sr, a, b, th=-40):
    seg = x[int(a * sr):int(b * sr)]
    frame = int(0.01 * sr)
    n = len(seg) // frame
    if n == 0:
        return None
    e = np.sqrt(np.mean(seg[: n * frame].reshape(n, frame) ** 2, axis=1))
    return round(float(np.mean(e > 10 ** (th / 20))), 3)

result = {
    "mix": {"path": str(PROJ / "edit" / "mix.wav"), "sr": sr, "dur": round(len(mix) / sr, 3),
            "full_rms_dbfs": round(db(rms(mix)), 2),
            "full_peak_dbfs": round(db(float(np.max(np.abs(mix)))), 2),
            "digital_zero_total_s": round(float(np.sum(zero)) / sr, 3)},
    "reported_spans": {
        "mix": report_spans, "ref": ref_report_spans,
        "ref_speech_frac": [speech_frac(ref, sr, a, b) for a, b in reported],
    },
    "zero_runs_ge_20ms": [[round(a, 3), round(b, 3)] for a, b in zero_runs],
    "near60_runs_ge_20ms": [[round(a, 3), round(b, 3)] for a, b in near_runs],
    "silence_ge_250ms": silence_table,
    "vo": vo_info,
    "overlaps": overlaps,
    "c12_vs_c14": c12_14,
    "story_scenes": [{"id": s["id"], "start": s["start"], "dur": s["dur"]} for s in story["scenes"]],
    "words_json_clauses": [{"id": c["id"], "dur": c["dur"], "last_word_end": c["words"][-1]["end"]} for c in words["clauses"]],
}
(OUT / "audit.json").write_text(json.dumps(result, indent=1))
print(json.dumps(result, indent=1))
