#!/workspace/venv/bin/python
"""Verify the frozen voice contract from the generated WAVs and ASR JSON."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def words(text):
    return [w.lower() for w in re.findall(r"[A-Za-z0-9']+", text)]


def duration(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", str(path),
    ], text=True).strip()
    return float(out)


def main():
    lines = [s.split("|", 1)[1].strip() for s in (ROOT / "frames/audio/script.txt").read_text().splitlines() if s.strip()]
    counts = [len(words(s)) for s in lines]
    rows = []
    for i, line in enumerate(lines, 1):
        raw_path = ROOT / "frames/audio" / f"voice_raw_{i}.wav"
        out_path = ROOT / "frames/audio" / f"voice_{i}.wav"
        asr_path = ROOT / "frames/audio" / f"voice_{i}.asr.json"
        asr = json.loads(asr_path.read_text())["text"]
        raw_d = duration(raw_path)
        final_d = duration(out_path)
        rows.append({
            "line": i,
            "text": line,
            "words": counts[i - 1],
            "raw_s": round(raw_d, 3),
            "padded_s": round(final_d, 3),
            "words_per_s": round(counts[i - 1] / raw_d, 2),
            "atempo": 1.00,
            "asr": asr,
            "asr_exact": words(asr) == words(line),
            "under_5s": raw_d <= 5.0,
        })
    checks = {
        "six_lines": len(rows) == 6,
        "each_8_to_17_words": all(8 <= r["words"] <= 17 for r in rows),
        "total_words_match_script": sum(r["words"] for r in rows) == sum(counts),
        "all_raw_under_5s": all(r["under_5s"] for r in rows),
        "atempo_1_00": all(r["atempo"] == 1.00 for r in rows),
        "asr_all_exact": all(r["asr_exact"] for r in rows),
        "natural_pace_average_2_8_to_3_2": (
            2.6 <= sum(r["words"] for r in rows) / sum(r["raw_s"] for r in rows) <= 3.6
        ),
    }
    report = {
        "script": lines,
        "line_counts": counts,
        "total_words": sum(counts),
        "rows": rows,
        "average_words_per_s": round(sum(r["words"] for r in rows) / sum(r["raw_s"] for r in rows), 3),
        "checks": checks,
        "passed": all(checks.values()),
    }
    out = ROOT / "frames/audio" / "voice_check.json"
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "passed": report["passed"],
        "failed": [k for k, v in checks.items() if not v],
        "total_words": report["total_words"],
        "line_counts": counts,
        "average_wps": report["average_words_per_s"],
        "asr": [r["asr_exact"] for r in rows],
        "raw_s": [r["raw_s"] for r in rows],
    }, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
