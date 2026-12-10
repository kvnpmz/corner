"""poses.py - held poses for the hero, Euler degrees per bone (see rig.py)."""

def curl(side, deg):
    return {f"finger{i}-{j}.{side}": (deg, 0, 0) for i in range(2, 6) for j in (1, 2, 3)}

POSES = {
    "rest": {},
    "lounge": {
        "upperleg01.L": (-50, 0, -4), "upperleg01.R": (-50, 0, 4),
        "spine03": (6, 0, 0), "spine01": (-4, 0, 0),
        "neck01": (16, 6, 0), "neck02": (8, 0, 0), "head": (14, 14, 4),
        "jaw": (-6, 0, 0),
        "upperarm01.L": (10, 0, -30), "lowerarm01.L": (-30, 0, 0),
        "upperarm01.R": (-18, 21, 5), "lowerarm01.R": (-3, 7, 0),
        **curl("R", 65), **curl("L", 20),
        "finger1-2.R": (40, 0, -40), "finger1-3.R": (40, 0, -40),
    },
    "booth": {
        "upperleg01.L": (-85, 0, -3), "upperleg01.R": (-85, 0, 3),
        "lowerleg01.L": (85, 0, 0), "lowerleg01.R": (85, 0, 0),
        "spine03": (4, 0, 0),
        "neck01": (4, 8, 0), "head": (2, 10, -4),
        "jaw": (-6, 0, 0),
        "upperarm01.R": (-9, 35, 24), "lowerarm01.R": (-12, 30, 0),
        "upperarm01.L": (-7, -31, -22), "lowerarm01.L": (-17, -35, 0),
        **curl("R", 30), **curl("L", 30),
    },

    "sit_car": {
        "upperleg01.L": (-92, 0, -4), "upperleg01.R": (-92, 0, 4),
        "lowerleg01.L": (18, 0, 0), "lowerleg01.R": (18, 0, 0),
        "foot.L": (-6, 0, 0), "foot.R": (-6, 0, 0),
        "spine01": (-16, 0, 0), "spine02": (-16, 0, 0), "spine03": (-16, 0, 0),
        "neck01": (14, 0, 0), "neck02": (8, 0, 0), "head": (10, -4, 0),
        "jaw": (-4, 0, 0),

        "upperarm01.L": (-10, 0, -10), "lowerarm01.L": (10, 0, -70),
        "upperarm01.R": (-10, 0, 10), "lowerarm01.R": (10, 0, 70),
        "wrist.L": (0, 0, 0), "wrist.R": (0, 0, 0),
        **curl("L", 58), **curl("R", 58),
        **{f"finger1-{j}.{sd}": (34, 0, 0) for sd in "LR" for j in (1, 2, 3)},
    },

    "stand_door": {
        "upperleg01.L": (-9, 0, -3), "lowerleg01.L": (7, 0, 0),
        "upperleg01.R": (5, 0, 3), "lowerleg01.R": (2, 0, 0),
        "foot.R": (-6, 0, 0),
        "spine01": (1, 0, 0), "spine03": (2, 0, -2),
        "neck01": (2, -10, 0), "head": (3, -12, -3),
        "jaw": (-3, 0, 0),
        "upperarm01.R": (-60, 0, 60), "lowerarm01.R": (20, 0, 30),
        "wrist.R": (-8, 0, 0),
        "upperarm01.L": (4, 0, -9), "lowerarm01.L": (-8, 0, 0),
        **curl("R", 28), **curl("L", 18),
    },
    "sit_booth": {
        "upperleg01.L": (-85, 0, -3), "upperleg01.R": (-85, 0, 3),
        "lowerleg01.L": (85, 0, 0), "lowerleg01.R": (85, 0, 0),
        "spine03": (6, 0, 0),
        "neck01": (4, 0, 0), "head": (2, 0, 0),
        "jaw": (-4, 0, 0),
        "upperarm01.R": (-9, 35, 24), "lowerarm01.R": (-12, 30, 0),
        "upperarm01.L": (-7, -31, -22), "lowerarm01.L": (-17, -35, 0),
        **curl("R", 30), **curl("L", 30),
    },

    "stand_booth": {
        "upperleg01.L": (-4, 0, -3), "lowerleg01.L": (5, 0, 0),
        "upperleg01.R": (2, 0, 4), "lowerleg01.R": (1, 0, 0),
        "spine01": (1, 0, 2), "spine03": (1, 0, -2),
        "neck01": (2, 0, 0), "head": (2, 0, -3),
        "jaw": (-3, 0, 0),
        "upperarm01.R": (4, 0, 38), "lowerarm01.R": (-10, 0, 0),
        "upperarm01.L": (4, 0, -38), "lowerarm01.L": (-10, 0, 0),
        **curl("R", 22), **curl("L", 22),
    },
}
