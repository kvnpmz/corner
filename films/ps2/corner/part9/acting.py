"""Sampled body motion and authored holds. Distances are metres, angles are degrees."""

from company import *
from motion import anchored

B = json.load(open("part9/shots.json"))
shots = B["shots"]
N = B["frames"]
events = json.load(open("part9/performance.json"))
art = json.load(open("part9/articulation.json"))
T = anchored(events)
cut = [s for s in shots for _ in range(s["duration"])]
start = {s["id"]: s["start"] for s in shots}
columns = "x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY".split()
base = {
    "E": (1.76, 1.16, -53),
    "I": (1.167, 1.55, 119),
    "O": (0.68, 11.12, -127),
    "R": (-0.07, 10.9, 83),
    "D": (-1.105, 5.54, -103),
    "B": (-1.702, 5.48, 105),
    "X": (2.0, 9.60, 156),
    "S": (2.713, 9.47, 182),
    "C": (1.32, 3.72, -130),
    "J": (1.92, 3.55, -113),
    "P": (-2.79, 6.81, 143),
    "V": (3.24, 6.42, -71),
    "L": (2.63, 6.68, 127),
    "K": (-2.92, 9.56, 124),
    "N": (-2.22, 9.24, -65),
    "A": (-2.34, 1.39, 61),
    "F": (-1.74, 1.53, -102),
}


def center(w):
    return A([-0.406 if w == "M" else 0.397, 0, 0])


def step(w, f):
    z, feet = step_pose(w, f)
    return center(w) + [0, 0, z], feet + center(w)


def blink(f, frames):
    return max((float(pulse(f, i, 2.13)) for i in frames if abs(f - i) < 9), default=0)


def movement(w, f):
    seed = ord(w)
    ph = seed * 16.51
    a = sin(f * 0.063 + ph)
    u = sin(f * 0.112 + ph * 2)
    sm = 0.16
    br = 0.1
    pitch = 0
    roll = 2
    gx = -1
    gy = -6
    lean = 0
    bob = 0.0031 * a
    shift = 0.009 * sin(f * 0.026 + ph)
    bl = blink(f, range(29 + seed % 91, N, 124 + seed % 47))
    if w in "MG":
        origin, feet = step(w, f)
        t = f - (25 if w == "M" else 31)
        walk = ease(t, -7, 7) - ease(t, 142, 160)
        phase = pi * t / 16
        sample = cycle(w, t)
        idle = clip(w, "Idle", f % 108)
        door = clip(w, "StandDoor", min(60, f * 2))
        shift += 0.023 * sin(phase) * walk + 0.14 * (-1 if w == "M" else 1) * (1 - ease(f, 0, 27))
        bob += (
            walk * (-0.016 + 0.018 * cos(2 * phase) + 0.26 * (sample[0, 1] - 0.744))
            + 0.28 * (idle[0, 1] - 0.78)
            + 0.26 * (door[0, 1] - 0.777) * (1 - ease(f, 0, 30))
        )
        x, _, z = origin
        turn = clip(w, "Turn", round(36 * ease(f, T("how", -17), start["axis"])))
        by = (-1 if w == "M" else 1) * 4.6 * cos(phase) * walk + 1.8 * a
        shift += 0.48 * (turn[0, 0] - turn[1, 0])
        if w == "M":
            by += keys(
                f,
                [
                    (0, 9),
                    (45, 0),
                    (T("look"), -8),
                    (T("talk"), -18),
                    (T("what"), 10),
                    (T("forever"), -22),
                    (T("eat"), -32),
                    (T("seat"), -22),
                    (T("how"), 9),
                    (T("always"), 36),
                    (start["axis"], 22),
                ],
            )[0]
            # The look to Destiny and the return to her on 'heart' have different speeds.
            yaw, pitch, sm, br, gx, gy, roll = keys(
                f,
                [
                    (0, 9, 5, 0.14, 0, 5, -11, 2),
                    (47, 0, 1, 0.16, 0.06, -2, -7, 2),
                    (85, 18, 1, 0.18, 0.12, 8, -6, 2),
                    (119, 14, -2, 0.21, 0.37, 9, -5, 1),
                    (T("hot"), 18, 1, 0.16, 0.34, 10, -7, 3),
                    (T("hot", 23), 27, 0, 0.06, 0.21, 10, -6, 2),
                    (T("far", 12), 39, 1, 0.12, 0.02, 11, -6, 1),
                    (235, -21, 2, 0.15, 0.24, -9, -6, 1),
                    (T("look", -28), -26, 1, 0.12, 0.06, -12, -6, 3),
                    (T("look"), -42, 1, 0.34, 0.36, -6, -7, 6),
                    (T("look", 27), -46, -3, 0.63, 0.53, -5, -6, 4),
                    (T("talk", 44), -45, -2, 0.47, 0.19, -5, -5, 3),
                    (T("hear", -3), -34, 4, 0.28, 0.09, -7, -8, 5),
                    (T("hear", 9), -33, 9, 0.26, 0.06, -7, -10, 3),
                    (T("hear", 24), -36, 1, 0.27, 0.18, -8, -7, 2),
                    (T("hurt", 16), -31, 3, 0.13, 0.23, 11, -6, 2),
                    (T("what", -22), 23, 7, 0.1, 0.14, 11, -11, 2),
                    (T("what"), 42, 2, 0.16, 0.42, 12, -6, -2),
                    (T("what", 14), 50, -3, 0.18, 0.52, 11, -6, -3),
                    (T("what", 40), 47, 1, 0.09, 0.3, 10, -6, 3),
                    (T("means", 15), 44, 4, 0.16, 0.31, 11, -5, 5),
                    (T("once"), 4, 3, 0.26, 0.17, -5, -6, 2),
                    (T("forever", -23), -36, 2, 0.34, 0.11, -10, -7, 4),
                    (T("forever", 3), -40, 0, 0.23, 0.36, -9, -6, 4),
                    (T("forever", 21), -46, 3, 0.24, 0.47, -6, -6, 6),
                    (T("forever", 38), -47, 1, 0.23, 0.26, -7, -6, 5),
                    (T("forever", 61), -46, -2, 0.51, 0.32, -7, -6, 4),
                    (T("eat", -16), -48, 1, 0.45, 0.29, -5, -5, 2),
                    (T("eat", 7), -44, 7, 0.21, 0.5, -6, -12, 3),
                    (T("eat", 29), -49, 3, 0.26, 0.44, -4, -6, 5),
                    (start["give"], -54, 23, 0.46, 0.12, -5, -14, 3),
                    (T("remember"), -51, 4, 0.29, 0.25, -6, -7, 4),
                    (T("remember", 38), -44, -1, 0.69, 0.32, -6, -6, 6),
                    (T("seat", 28), -39, 2, 0.54, 0.35, 8, -5, 2),
                    (T("how", -26), 36, 4, 0.12, 0.17, 13, -6, 3),
                    (T("how", 25), 56, 2, 0.13, 0.15, 10, -6, 3),
                    (T("always", -6), 53, 7, 0.18, 0.27, 9, -10, 3),
                    (T("always", 13), 60, -2, 0.34, 0.25, 9, -6, 1),
                    (T("always", 30), 59, 1, 0.52, 0.36, 9, -6, 2),
                    (N, 20, 1, 0.31, 0, 0, -6, 2),
                ],
            )
            bl = blink(
                f,
                [
                    59,
                    167,
                    263,
                    T("look", -19),
                    T("hear", 4),
                    T("what", -27),
                    T("means", 24),
                    T("forever", -23),
                    T("forever", 27),
                    T("eat", -19),
                    T("mint", 18),
                    T("remember", 31),
                    T("here"),
                    T("always", -11),
                ],
            )
        else:
            by += keys(
                f,
                [
                    (0, -4),
                    (173, 1),
                    (T("priest"), -14),
                    (T("talk"), -32),
                    (T("hurt"), -36),
                    (T("means"), -28),
                    (T("seat"), -34),
                    (T("here", 47), 1),
                    (T("how"), -26),
                    (start["axis"], 9),
                ],
            )[0]
            yaw, pitch, sm, br, gx, gy, roll = keys(
                f,
                [
                    (0, -12, 3, 0.13, 0.23, 0, -9, 4),
                    (100, 22, -2, 0.15, 0.16, 9, -6, 1),
                    (T("far", -12), 15, 2, 0.11, 0.22, 5, -6, 2),
                    (T("far", -4), 13, 1, 0.13, 0.29, -13, -6, 2),
                    (T("far", 16), -11, 1, 0.22, 0.19, -7, -6, 2),
                    (T("priest", -13), -36, 5, 0.11, 0.15, -6, -10, 2),
                    (T("priest", 4), -40, 0, 0.13, 0.42, -9, -5, 2),
                    (T("priest", 33), -32, -1, 0.25, 0.27, 5, -6, 3),
                    (T("look"), -22, 2, 0.19, 0.18, -9, -6, 3),
                    (T("talk", -6), -47, 1, 0.13, 0.27, -13, -6, 4),
                    (T("talk", 21), -56, -1, 0.06, 0.36, -11, -6, 5),
                    (T("talk", 60), -51, 4, 0.04, 0.18, -12, -7, 3),
                    (T("hurt"), -54, 2, 0.03, 0.24, -9, -7, 1),
                    (T("hurt", 21), -59, -2, 0.05, 0.47, -10, -6, -2),
                    (T("means", 14), -58, 1, 0.04, 0.12, -12, -6, 2),
                    (T("means", 38), -51, -1, 0.11, 0.32, -10, -6, 4),
                    (T("once"), -44, 3, 0.07, 0.12, -11, -6, 5),
                    (T("eat"), -27, 2, 0.14, 0.1, 7, -6, 2),
                    (T("seat", -23), 18, -1, 0.14, 0.35, 11, -6, 2),
                    (T("seat", 11), -30, 2, 0.16, 0.21, -12, -8, 3),
                    (T("ours", -9), -53, 4, 0.13, 0.08, -8, -6, 2),
                    (T("ours", 3), -52, -3, 0.2, 0.45, -10, -6, 3),
                    (T("ours", 24), -54, 1, 0.16, 0.27, -9, -6, 3),
                    (T("here", 38), -45, 2, 0.16, 0.11, 11, -5, 2),
                    (T("how", -55), -2, 22, 0.04, 0.07, 1, -16, 2),
                    (T("how", -22), -11, 25, 0.06, 0.03, -7, -14, 1),
                    (T("how"), -38, 5, 0.08, 0.19, -13, -7, 3),
                    (T("how", 20), -51, 2, 0.03, 0.34, -11, -6, 4),
                    (T("always", 18), -55, 2, 0.08, 0.13, -9, -6, 3),
                    (start["axis"] + 4, -12, -1, 0.22, 0.16, 13, -7, 3),
                    (start["find"], 12, 0, 0.14, 0.25, 5, -6, 2),
                    (start["held"], 10, 2, 0.075, 0.2, 7, -7, 2),
                    (start["held"] + 19, 14, -1, 0.043, 0.36, 5, -6, 1),
                    (N, 15, 0, 0.035, 0.22, 3, -7, 2),
                ],
            )
            # The hint of a smile builds across the last fraction of the eyeline match.
            soften = ease(f, start["lift"] - 1, N - 2)
            sm += 0.59 * soften
            br -= 0.094 * soften
            roll += 0.68 * soften
            bl = blink(
                f,
                [
                    54,
                    T("far", 21),
                    T("priest", -14),
                    T("look", 12),
                    T("talk", 4),
                    T("hurt", -11),
                    T("means", 28),
                    905,
                    1062,
                    T("seat", -4),
                    T("ours", 20),
                    T("how", -46),
                    T("how", -13),
                    T("always", 22),
                    start["held"] + 11,
                ],
            )
    else:
        x, z, by = base[w]
        yaw = by + 11 * a
        pitch = 3 * u
        gx = 6 * a
        sm = 0.36 + 0.18 * u
        by += 4 * sin(f * 0.031 + ph)
        yaw += 6 * sin(f * 0.029 + ph * 2)
        if w == "D":
            by, yaw, pitch, sm, br, gx, gy, roll = keys(
                f,
                [
                    (0, -96, -91, 1, 0.2, 0.2, 0, -7, 3),
                    (start["sisters"], -102, -96, -8, 0.21, 0.37, 1, -4, 4),
                    (T("look", -40), -98, -89, -5, 0.17, 0.12, -5, -7, -1),
                    (T("look", -17), -95, -101, -2, 0.63, 0.34, -4, -8, 6),
                    (T("what"), -97, -100, 4, 0.35, 0.3, 1, -7, 4),
                    (start["straighten"], -104, -95, -7, 0.11, 0.21, 2, -5, -2),
                    (T("once", 13), -105, -99, -5, 0.23, 0.37, 4, -5, 1),
                    (T("once", 38), -114, -103, 2, 0.7, 0.36, -6, -6, 5),
                    (start["notice"] - 10, -139, -121, 1, 0.37, 0.26, -11, -6, 3),
                    (start["notice"] + 6, -157, -146, 4, 0.26, 0.32, -15, -6, 3),
                    (T("eat", -20), -198, -224, -2, 0.42, 0.56, -10, -6, 4),
                    (T("eat", 15), -227, -231, 1, 0.59, 0.25, -4, -6, 6),
                    (T("mint", -7), -229, -230, 12, 0.17, 0.2, -3, -14, 4),
                    (T("mint", 14), -229, -232, -2, 0.24, 0.47, -4, -6, 3),
                    (T("mint", 36), -229, -232, 9, 0.48, 0.36, 2, -12, 3),
                    (T("remember", -9), -230, -229, 18, 0.13, 0.16, 3, -14, 2),
                    (T("remember", 13), -231, -235, -3, 0.26, 0.39, -4, -6, 4),
                    (T("remember", 35), -231, -235, -4, 0.61, 0.26, -4, -6, 7),
                    (T("seat", -9), -230, -236, -2, 0.33, 0.25, -10, -6, 3),
                    (T("seat", 7), -235, -247, 0, 0.21, 0.51, -7, -6, 2),
                    (T("seat", 54), -236, -242, -3, 0.46, 0.23, -8, -6, 3),
                    (T("here", -10), -236, -245, 1, 0.45, 0.34, -6, -6, 4),
                    (T("here", 14), -238, -256, 0, 0.24, 0.24, -14, -5, 4),
                    (T("here", 39), -258, -292, -3, 0.36, 0.37, -15, -6, 5),
                    (N, -242, -244, 0, 0.44, 0.3, -5, -7, 3),
                ],
            )
            lean = 3 + 3 * pulse(f, T("seat", 25), 25)
            bl = blink(
                f,
                [
                    312,
                    T("look", 10),
                    T("what", -12),
                    T("once", 18),
                    start["notice"] + 13,
                    T("mint", -8),
                    T("remember", 2),
                    T("seat", -5),
                    T("here", 9),
                ],
            )
        elif w == "I":
            yaw += 21 * pulse(f, 459, 27)
            br += 0.36 * pulse(f, 459, 26)
        elif w == "B":
            yaw = 109 + 8 * a
            pitch = 6 * u + 4
            sm = 0.58 + 0.24 * u
            roll = 4 + 4 * a
        elif w == "X":
            by, yaw, pitch, sm, br, gx, gy, roll = keys(
                f,
                [
                    (0, 152, 131, 3, 0.35, 0.13, -6, -7, 3),
                    (start["axis"], 151, 125, 9, 0.31, 0.19, -6, -9, 4),
                    (start["find"] + 5, 156, 136, 14, 0.32, 0.12, -6, -12, 4),
                    (start["find"] + 49, 159, 153, 19, 0.26, 0.11, -8, -13, 4),
                    (start["meet"], 166, 160, 17, 0.18, 0.19, -7, -13, 2),
                    (start["meet"] + 15, 169, 165, 14, 0.16, 0.17, -6, -12, 2),
                    (start["lift"] - 12, 174, 185, 5, 0.087, 0.26, -13, -14, 2),
                    (start["lift"] - 1, 177, 192, 0, 0.072, 0.23, 6, -6, 2),
                    (N, 177, 192, 0, 0.072, 0.23, 6, -6, 2),
                ],
            )
            bl = blink(f, [start["find"] + 23, start["meet"] + 22])
            shift += 0.031 * ease(f, start["meet"] + 3, start["lift"] - 10)
        elif w == "S":
            pitch = 30 + 4 * a
            lean = 17
            gx = -4
            gy = -12
            z -= 0.035
        elif w == "C":
            yaw = -159 - 79 * ease(f, 86, 111) - 31 * ease(f, 123, 152)
            sm = 0.42 + 0.57 * pulse(f, 113, 14)
            roll = 8 * a
            pitch -= 9 * pulse(f, 115, 12)
        elif w == "J":
            bob -= 0.117 * pulse(f, 117, 9)
            pitch = 28 * pulse(f, 117, 11)
            yaw = -128 - 27 * ease(f, 86, 131)
        elif w == "P":
            by = 139
            pitch = 18 - 21 * ease(f, 202, 229)
            yaw = 114 + 34 * ease(f, 207, 235)
            sm = 0.21 + 0.43 * ease(f, 214, 241)
            bl = blink(f, [215])
        elif w == "L":
            # Cross in front of the couple, then clear X.
            q = np.clip((f - start["axis"] - 2) / 98, 0, 1)
            x += -1.93 * q
            z += 1.37 * q
            by = 127 - 186 * ease(f, start["axis"] - 46, start["axis"])
            yaw = by + 9 * a
            bob += 0.017 * sin(f * pi / 8) * (0 < q < 1)
    jaw, fric, rnd, wide = art[w][f] if w in art else (0.0, 0.0, 0.0, 0.0)
    if w not in "MGDX":
        jaw = (0.22 + 0.15 * u) * max(0, sin(f * 0.491 + ph)) * (0.55 + 0.45 * a)
    if w == "C":
        jaw += 0.37 * pulse(f, 112, 11)
    pitch += u * 0.67 + 1.81 * jaw
    return A(
        [
            x + shift,
            heights[w] + bob,
            z,
            lean,
            by,
            0.67 * a,
            pitch,
            yaw + 0.86 * a,
            roll + 0.47 * a,
            jaw,
            fric,
            rnd,
            wide,
            sm,
            bl,
            br,
            gx + 0.47 * u,
            gy,
        ]
    )


def eye(row):
    return row[:3] + [0, 0.027, 0] + rot(*row[6:9]) @ [0.0019, 0.046, 0.070]


def target(row, point):
    local = rot(*row[6:9]).T @ unit(point - eye(row))
    return np.degrees([np.arctan2(local[0], local[2]), np.arcsin(local[1])]) + [-1.3, -7]


def motion(w, f):
    r = movement(w, f)
    if w in "GX" and f >= start["held"]:
        other = movement("G" if w == "X" else "X", f)
        fixation = eye(other)
        if w == "G":
            weight = ease(f, start["held"] + 9, start["held"] + 16)
        else:
            # Across the cut, finish the last few centimetres from cheek to pupil.
            fixation = fixation - [0, 0.064 * (1 - ease(f, start["lift"] - 1, N - 7)), 0]
            weight = ease(f, start["lift"] - 10, start["lift"] - 1)
        r[16:18] = mix(r[16:18], target(r, fixation), weight)
    return r
