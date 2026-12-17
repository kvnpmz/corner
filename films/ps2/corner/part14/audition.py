import readings
from sound import *
from scipy.signal import correlate

clock = 0
for e in json.load(open("out/part14/audition.json")):
    x = wav(e["path"])
    pitches = []
    for i in range(0, len(x) - 1920, 960):
        a = x[i : i + 1920]
        c = correlate(a, a)[1919:]
        p = np.argmax(c[150:720]) + 150
        if c[p] > c[0] * 0.29 and np.std(a) > 0.02 * np.max(abs(x)):
            pitches.append([i / 48000, 48000 / p])

    def hz(i):
        v = [h for t, h in pitches if int(t * 3 * 48000 / len(x)) == i]
        return int(np.median(v)) if v else 0

    print(round(clock, 2), e["take"], len(x) / rate, [hz(i) for i in range(3)], e.get("delivery", e["text"]))
    clock += (len(x) + 22000) / rate
