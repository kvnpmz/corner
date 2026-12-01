#!/usr/bin/env python3
"""vo.json + story.json -> subs/subs.srt + subs/subs.ass (portrait safe area)"""
import json, re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "shorts.yaml").read_text())["captions"]


def die(r):
    print("STEP fail subs " + r)
    sys.exit(1)


STOP = {"a","an","the","of","to","and","from","by","in","on","with","that","it","is","for","as","at"}


def cues(text: str, maxw: int = 8):
    parts = [p for p in re.split(r"(?<=[.!?;:])\s+|(?<=,)\s+", text) if p.strip()]
    chunks = []
    for p in parts:
        w = p.split()
        while len(w) > maxw:
            chunks.append(" ".join(w[:maxw])); w = w[maxw:]
        if w:
            chunks.append(" ".join(w))
    out = []
    for c in chunks:
        if out and len(out[-1].split()) + len(c.split()) <= maxw:
            out[-1] = out[-1] + " " + c
        else:
            out.append(c)
    for i in range(len(out) - 1):
        w = out[i].split()
        while w and w[-1].lower().strip(",.;:") in STOP:
            out[i + 1] = w.pop() + " " + out[i + 1]
        out[i] = " ".join(w)
    return [c for c in out if c.strip()]


def wrap(text: str, n: int):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= n:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        mid = len(words) // 2
        lines = [" ".join(words[:mid]), " ".join(words[mid:])]
    return lines


def word_cues(words, maxw=8):
    """Build caption groups from exact word timestamps."""
    groups, cur = [], []
    for w in words:
        token = str(w.get("word", "")).strip()
        if not token:
            continue
        cur.append(w)
        soft = token.endswith((",", ".", "!", "?", ";", ":"))
        if len(cur) >= maxw or soft:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    out = []
    for g in groups:
        text = " ".join(str(w.get("word", "")).strip() for w in g)
        out.append((text, float(g[0]["start"]), float(g[-1]["end"])))
    return out


def ts(t, dot=False):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    if dot:
        return "%d:%02d:%05.2f" % (h, m, s)
    ms = int(round((s - int(s)) * 1000))
    return "%02d:%02d:%02d,%03d" % (h, m, int(s), ms)


def main(proj: Path) -> int:
    story = json.loads((proj / "story.json").read_text())
    vo = json.loads((proj / "vo" / "vo.json").read_text())
    if len(vo) != len(story["scenes"]):
        die("scene count %d != voice clips %d" % (len(story["scenes"]), len(vo)))
    words_file = proj / "vo" / "words.json"
    words = json.loads(words_file.read_text()) if words_file.exists() else {}
    word_list = list(words.get("words") or [])
    if not word_list:
        for c in words.get("clauses") or []:
            for w in c.get("words") or []:
                row = dict(w)
                row.setdefault("clause", c.get("id"))
                word_list.append(row)
    by_clause = {}
    for w in word_list:
        by_clause.setdefault(str(w.get("clause") or w.get("scene") or ""), []).append(w)
    out = proj / "subs"; out.mkdir(exist_ok=True)
    srt, ass, idx = [], [], 1
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\n"
            "WrapStyle: 2\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, "
            "PrimaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
            "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
            "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: Cap,%s,%d,%s,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,4,3,2,40,40,%d,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, "
            "MarginV, Effect, Text\n" % (story["size"][0], story["size"][1],
                                         CFG["font"], CFG["size"], CFG["colour"],
                                         CFG["margin_v"]))
    ass.append(head)
    for s in story["scenes"]:
        timed = by_clause.get(s["id"]) or s.get("words") or []
        if timed:
            cue_rows = word_cues(timed, CFG["max_chars"] // 3)
        else:
            cue_rows = [(c, None, None) for c in cues(s["text"])]
        if not cue_rows:
            continue
        vdur = max(vo[s["id"]]["dur"], 1.2)
        total = sum(len(c[0]) + 1 for c in cue_rows)
        t = s["start"] + 0.10
        for text, w0, w1 in cue_rows:
            if w0 is not None:
                begin = max(float(w0), t)
                end = min(float(w1), s["start"] + s["dur"] - 0.02)
            else:
                share = (len(text) + 1) / total
                begin = t
                end = min(t + max(1.1, vdur * share), s["start"] + s["dur"] - 0.02)
            if end - begin < 0.5:
                continue
            lines = wrap(text, CFG["max_chars"])[:2]
            srt.append("%d\n%s --> %s\n%s\n" % (idx, ts(begin), ts(end), "\n".join(lines)))
            ass.append("Dialogue: 0,%s,%s,Cap,,0,0,0,,%s\n" % (
                ts(begin, True), ts(end, True), "\\N".join(lines)))
            idx += 1
            t = end
    (out / "subs.srt").write_text("\n".join(srt))
    (out / "subs.ass").write_text("".join(ass))
    print("STEP ok subs %d cues" % (idx - 1))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
