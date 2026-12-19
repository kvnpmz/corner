"""Episode cast, review targets and extra gates for Hard Boiled. See PRODUCTION.md."""
from ensemble import men, women
from characters import eggman, tux

# The driver is a voice on the PA. She keeps a shared adapter for the roster and is never drawn.
men.SEED.setdefault("D", 1806)
CAST = {"M": tux, "E": eggman, "D": women}

# The door, dashboard and pistol inserts are the only shots without faces.
ISOLATED_UNTIL = 96000
SILENCE = [(name, 0, 64 * 1600) for name in ("music", "atmosphere", "foley")]
PRINCIPAL = dict(hook="M", call="G", react="G", aisle="M", across="G", pocket="M", pa="G",
                 curb="G", sun="G", reach="M", clear="M", turn="M", reveal="G", parked="M",
                 ride="G", dash="G", end="M")
HIDDEN = dict(doors="Folding door leaves only", insert="Cropped forearm against sky",
              crack="Macro of hand and egg touching dashboard")
MATCH = (4, 18, 59, 60, 64, 175, 230, 232, 248, 269, 306, 374, 445, 486, 544, 588, 700, 770,
         808, 850, 895, 900, 907, 915, 925, 926, 927, 930, 937, 970, 1021, 1040, 1065, 1095,
         1149, 1180, 1336, 1364, 1483, 1509, 1510, 1519, 1536, 1610, 1627, 1641)
POSES = dict(M=[59, 911, 926, 1632], G=[486, 544, 1303, 1510, 1627], E=[230, 486, 894, 1040])
SIGHTS = [
    ("E", "G", range(423, 487, 4), 6),
    ("G", [-.027, .97, .24], range(450, 487, 3), 8),
    ("M", [-5.29, 1.93, 1.49], range(832, 880, 3), 5),
    ("G", [-5.29, 1.93, 1.49], range(832, 880, 3), 5),
    ("M", [-5.01, 4.62, 1.4], range(911, 920), 5),
    ("E", [-5.01, 4.62, 1.4], range(999, 1066, 3), 10),
    ("M", [-2.65, .85, 11.98], range(1148, 1297, 5), 6),
    ("G", [-2.65, .85, 11.98], range(1241, 1271, 3), 5),
    ("M", [.37, 1.05, 30], range(1622, 1672, 2), 5),
]


def landmarks(k, f, pose):
    from screening import landmarks as shared
    face = shared(k, f, pose)
    # Blink excursions above the resting lid pose. Keep all actual pupil/face geometry.
    rest = .20 if k == "G" else .18 if k == "M" and f < 720 else .10
    face["blink"] = max(0, pose["blink"] - rest) / (1 - rest)
    return face


def check_stems(events, stems):
    import numpy as np
    import blocking
    import mix
    import sound
    from directions import require

    k = blocking.plan(events)
    for a, b in ((k.click, k.pull), (k.crack, k.n)):
        require(not stems["music"][a*1600:b*1600].any(), a, "score crosses a hard stop")
    for name in ("foley", "premix", "mix"):
        y = abs(stems[name].astype(float))
        require(np.argmax(y)//3200 == k.flash, name, "shot should be loudest")
    for i, (a, b) in enumerate(mix.gas_spans(k)):
        # These two passages have no other Foley. Compare both channels to a fresh placement.
        x = stems["foley"][a*1600:b*1600]
        ref = np.zeros_like(x)
        sound.add(ref, mix.vinyl(i, b-a), 0, mix.gas_level(i), -.21, .009)
        require(np.array_equal(x, ref) and np.std(x) > .01, a, "wrong gas cue or placement")


def check_eyes(key, opened):
    """Use both series eye highlights in front-lit closeups. Check contrast at distance and in profile."""
    from directions import require
    import numpy as np
    red, _, contrast, left, right = np.median(opened, axis=0)
    require(len(opened) >= 6 and contrast > 12, key, "insufficient open eye detail")
    if key in {"hook", "source", "react", "warn", "last"}:
        require(red > 20 and min(left, right) > 15, key, "bilateral series eye colour")
    elif key in {"stung", "reach", "hold", "pocket", "parked", "across", "call"}:
        require(red > 10 and max(left, right) > 6, key, "lost near-eye highlight")


def review(play, movie, reports):
    """Bind the episode-specific evidence to the same movie as the live matches."""
    import numpy as np
    from scipy.signal import resample_poly
    from directions import require
    import sound
    import soundstage
    import staging

    k = staging.plan()
    audio = soundstage.decode(movie, play.N * 1600)
    peak = int(np.argmax(np.abs(audio))//3200)
    require(abs(peak-k.flash) <= 1, peak, "decoded peak missing the shot")
    report = dict(peakFrame=peak, lines={})
    for key in ("control", "extract", "off", "signoff"):
        e = k.line[key]
        x = audio[e["startSample"]:e["endSample"]]
        level = np.mean(x.reshape(-1,480,2).astype(float)**2, axis=(1,2))
        active = level > level.max() * .001
        report["lines"][key] = dict(
            activeDB=float(10*np.log10(level[active].mean())),
            attack50=soundstage.db(x[:2400]), tail40=soundstage.db(x[-1920:]),
            dBTP4x=float(20*np.log10(abs(resample_poly(x, 4, 1, axis=0)).max())),
            takeSHA=sound.digest(e["path"]))
    l = report["lines"]
    require(l["control"]["activeDB"] > l["extract"]["activeDB"] > l["signoff"]["activeDB"],
            "Control", "check relative delivery levels")
    require(not audio[96000:98400].any(), "AAC", "preroll encroaches on the opening")
    reports["performance"]["sound"] = report
