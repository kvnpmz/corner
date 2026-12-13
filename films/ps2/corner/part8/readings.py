"""Review the exit at three different gaps. These assemblies don't enter the mix."""

from sound import *

out = Path("out/part8")
p = json.load(open("part8/performance.json"))
aud = json.load(open(out / "audition.json"))
a = wav(p[-2]["path"])
trials = []
for i, gap in [(1, 8), (2, 23), (0, 17)]:
    e = next(x for x in aud if x["id"] == "cab" and x["take"] == "p8-" + str(i))
    x = wav(e["path"])
    trials.append(np.r_[norm(a, -19), np.zeros(gap * spf), norm(x, -19), np.zeros(rate)])
    print(i, e["sha256"], len(a), gap, len(x))
wavfile.write(out / "cab-trials.wav", rate, np.concatenate(trials).astype("f"))
