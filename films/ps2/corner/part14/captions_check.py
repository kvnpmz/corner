from sound import *


def ms(x):
    return round((60 * int(x[3:5]) + float(x[6:].replace(",", "."))) * 1000)


def level(x):
    return 20 * np.log10(max(1e-9, np.sqrt((x**2).mean())))


base = Path("out/part14")
rows = json.load(open("part14/performance.json"))
subs = (
    (base / ("review.srt" if "--review" in __import__("sys").argv else "captions.srt"))
    .read_text()
    .strip()
    .split("\n\n")
)
assert len(rows) == len(subs)
report = {}
vo, music = [wavfile.read("audio/part14/" + s + ".wav")[1] for s in ("dialogue", "music")]
last = 0
for i, (r, sub) in enumerate(zip(rows, subs)):
    idx, stamp, *text = sub.splitlines()
    assert i + 1 == int(idx) and " ".join(text) == {"H":"Host: ","M":"Marv: ","G":"Gus: ","D":"Destiny: ","Q":"Dad: "}.get(r["speaker"],"")+r["text"]
    a, z = map(ms, stamp.split(" --> "))
    t, e = r["startSample"], r["endSample"]
    err = max(abs(t / 48 - a), abs(e / 48 - z))
    assert (last <= a or r.get('overlap')) and a < z and err <= 0.501
    last = z
    report[r["id"]] = dict(
        max_ms_error=err, voice_over_music_dB=round(float(level(vo[t:e]) - level(music[t:e])), 2)
    )
dump(base / "verification/captions.json", report)
print(len(rows), "matched, maximum rounding error", max(r["max_ms_error"] for r in report.values()))
assert len(rows)==20 and last < json.load(open("part14/shots.json"))["frames"]*1000/30
