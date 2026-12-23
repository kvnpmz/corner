"""Episode hooks and review targets for Part 25, Feel the Burn."""
from ensemble import tux
from characters import trainer, client

CAST = {"M": tux, "T": trainer, "C": client}
ISOLATED_UNTIL = 96000
INNER = ("agent", "move")              # Marv's inner voice: lips still
SILENCE = [(k, 0, 96000) for k in ("atmosphere", "music", "foley")]
HIDDEN = {
    "palm": "The bottle over his open palm in close-up; no face in frame.",
    "toe": "His shoe on the laptop lid at carpet level; no face in frame.",
    "street": "Wide blue-hour street; the two men are small shapes inside the coupe.",
    "shoulders": "From behind the coupe: the backs of their heads frame the window.",
    "window": "Only the two shadows on the client's curtain.",
}
POSES = {"M": [10, 150, 300, 384, 420, 470, 530, 545, 630, 760, 1020, 1085, 1300, 1360, 1380, 1410, 1430, 1500],
         "G": [600, 650, 700, 760, 850, 940, 1060, 1300, 1450, 1500]}
MATCH = [0, 15, 59, 60, 64, 190, 290, 405, 467, 529, 545, 584, 614, 658, 702, 916, 1074, 1093, 1104, 1105,
         1268, 1355, 1377, 1401, 1426, 1469, 1525, 1527]


def repair(key, name, raw):
    """Gus's sung line, retuned syllable by syllable from his own spoken take, and
    Marv's narration with its two long silences tightened to a dry half-second beat."""
    import song
    if key == "agent" and name == "beat1":
        return song.tighten(raw, 0.5)
    return song.repair(key, name, raw)


def level(x):
    """Active speech level in dB: mean power of the 10 ms blocks above -30 dBFS."""
    import numpy as np
    x = x[: len(x) // 480 * 480]
    ms = (x.reshape(-1, 480, 2).astype(float) ** 2).mean((1, 2))
    return 10 * np.log10(ms[ms > 0.001].mean())


def check_stems(events, stems):
    import numpy as np
    import blocking
    first, lines = events[0], {e["id"]: e for e in events}
    assert first["id"] == "one" and first["text"] == "One!" and first["speaker"] == "M"
    assert first["startSample"] == 0 and first["endSample"] < 92000 and events[1]["startSample"] >= 96000
    for k in ("premix", "dialogue", "mix"):
        assert stems[k][:960].any() and not stems[k][first["endSample"]:96000].any(), k
    m = blocking.marks(events)
    spf = 1600
    music = stems["music"]
    # The laptop's loop plays right up to the lid and dies with it; nothing until the street.
    assert music[(m["shut"] - 2) * spf:m["shut"] * spf].any(), "loop before the lid"
    assert not music[m["shut"] * spf:m["street"] * spf].any(), "loop after the lid"
    # The spy pulse runs in the street and is gone well before the last "Okay."
    assert music[(m["street"] + 30) * spf:(m["reach"] - 10) * spf].any(), "pulse"
    assert not music[lines["again"]["startSample"] - 30 * spf:].any(), "pulse before the last Okay"
    # "One!" sits with normal speech: no more than 7 dB hotter or 3 dB quieter.
    normal = [level(stems["dialogue"][e["startSample"]:e["endSample"]]) for e in events
              if e["speaker"] in "MG" and e["id"] not in INNER and e is not first]
    hook = level(stems["dialogue"][: first["endSample"]])
    assert np.median(normal) - 3 < hook < np.median(normal) + 7, (hook, normal)
    peak = abs(stems["dialogue"][: first["endSample"]]).max()
    assert peak < 0.89, peak


def check(play):
    import numpy as np
    import blocking
    assert 1500 <= play.N <= 1800, play.N
    assert all(play.cut[f]["id"] == "carpet" for f in range(60))
    assert play.shots[-1]["id"] == "tight"
    m = blocking.marks(play.events)
    lines = {e["id"]: e for e in play.events}
    # Marv's lips stay still under his inner voice and move for what he says aloud.
    for key in INNER:
        e = lines[key]
        talk = [play.pose("M", f)["talk"] for f in range(e["start"], e["end"], 4)]
        assert max(talk) < 0.02, (key, max(talk))
    for key in ("one", "okay", "never", "again"):
        e = lines[key]
        assert max(play.pose("M", f)["talk"] for f in range(e["start"], e["end"])) > 0.1, key
    # The bedroom business, the lid, the cut to the street, then the pistol before the bottle.
    assert m["place"] < m["door"] < m["shut"] < m["street"] < m["jacket"] < m["gun"] < m["clack"] < m["bottle"]
    assert m["pshake"] < lines["lotion"]["start"]
    assert play.cut[m["street"]]["set"] == "street" and play.cut[m["street"] - 1]["set"] == "bed"
    assert all(s["set"] == "street" for s in play.shots if {"T", "C"} & set(s["visible"]))
    # Gus does not react: from Marv's reach into his jacket to the end, his head, eyes and hands hold.
    g = play.curves["G"]
    still = [play.columns.index(c) for c in "x y z bx by bz yaw roll gazeX gazeY lx ly lz rx ry rz".split()]
    assert not np.ptp(g[m["jacket"] - 10:, still], axis=0).any()


def check_eyes(shot, opened):
    import numpy as np
    red, _, contrast, left, right = np.median(opened, axis=0)
    assert len(opened) >= 6 and red > 2, (shot, len(opened), red)
    if shot in ("kneel", "floor"):
        # Three-quarter views: the far eye turns away from the lens, the near eye keeps the series colour.
        assert max(left, right) > 15, (shot, left, right)
    else:
        assert min(left, right) > 15, (shot, left, right)


def check_mouth(key, frames, opening, volume, area):
    import numpy as np
    if key in INNER:
        assert len(frames) >= 8 and np.max(opening) < 0.02, (key, len(frames), np.max(opening))
    else:
        assert len(frames) >= 8 and np.ptp(opening) > 0.1 and np.ptp(area) > 5, (key, len(frames))
