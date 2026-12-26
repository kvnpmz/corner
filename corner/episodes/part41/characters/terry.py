"""Terry, the attendant. Silver walrus moustache, sun-worn cheeks, yellow cap and bib apron."""
import numpy as np
import paint as eyes
from ensemble import formal, gus, men, suit
from ensemble.men import build, pose  # noqa: F401  (registry operations)
from model import rx, rz

KEY = "T"
men.SEED[KEY] = 4101
YELLOW, BLUE, TRIM = "e3a92c", "3f6f8f", "27465c"
HAIR = dict(gus.HAIR, rings=[(86, 58, 105, 0), (86, 74, 100, 1), (76, 93, 85, 3), (50, 111, 67, 5),
                             (19, 118, 34, 3), (0, 120, 0, 0)], sweep=None,
            locks=[([(s * x, y, z) for x, y, z in [(78, 19, 30), (84, 40, 20), (84, 50, -13), (76, 44, -52)]],
                    [6, 10, 9, 2]) for s in (-1, 1)])
DESIGN = dict(gus.DESIGN, hair=HAIR, hand="f3b21d",
              maps=dict(gus.DESIGN["maps"], head="Thead", hair="Tlocks", legs="Tweave", coat="Tfront"))


def paint(key):
    eyes.IRIS[key] = [96, 138, 168]
    result = gus.paint(key)
    men.LIBRARY["Tlocks"] = men.LIBRARY["Tlocks"].mean(2)[:, :, None] * [1.45, 1.44, 1.38]
    men.wear(key, dict(formal.DUTY, cloth=BLUE, stripe="477a9a", collar=TRIM, shirt="4d8098", wing="5689a3",
                       gold="d9b25c"))
    return result


def cast(key, materials):
    man = men.cut(key, materials, DESIGN, gus.CROWN, -1.0)
    man.design.update(crown=None, tie=None, ring=False, cuffs=suit.cuffs(TRIM),
                      band=dict(man.design["band"], colour=BLUE))
    face = man.d["base"].copy()
    x, y, z = face.copy().T
    cheek = np.exp(-((y + .06) / .036) ** 2 - ((abs(x) - .046) / .026) ** 2)
    face[:, 0] += np.sign(x) * cheek * .009
    face[:, 2] += .012 * np.exp(-((y + .039) / .018) ** 2 - (x / .021) ** 2) * np.clip(z * 15, 0, 1)
    man.d["base"] = face
    return man


def dress(m, man, p):
    man.dress(m, p)
    with m.at(p["H"], p["R"]["head"]):
        # Cotton cap with a stiff peak, worn low.
        with m.at([0, .012, -.006], rx(-4)):
            m.lathe([0, 0, 0], [(.030, 0), (.030, .108, .127), (.082, .112, .130), (.118, .096, .110),
                                (.140, .055, .062), (.143, 0)], YELLOW, "cloth", 14, .42, 31)
            m.ball([0, .030, .122], [.092, .009, .074], "b9791d", "cloth", 12, .26, 31)
            m.tube([[.109 * np.sin(a), .040, .128 * np.cos(a)] for a in np.linspace(0, 2 * np.pi, 15)],
                   .0045, "8c5516", "cloth", 5, .4, 31, cap=False)
            m.quad([[-.046, .052, .1245], [.046, .052, .1245], [.040, .094, .119], [-.040, .094, .119]],
                   "2f5b78", "cloth", spec=31)
        for s in (-1, 1):
            m.tube([[s * x, y, z] for x, y, z in [(.001, -.050, .108), (.014, -.052, .115), (.032, -.060, .101),
                                                  (.050, -.072, .084), (.056, -.090, .073)]],
                   [.010, .016, .017, .012, .002], "e9e2d4", "Tlocks", 8, .5, 31)
            m.tube([[s * .008, -.047, .121], [s * .025, -.054, .117], [s * .045, -.068, .098]],
                   [.003, .005, .001], "fff8e8", "grain", 5, .35, 31)
            m.tube([[s * .012, .024, .101], [s * .030, .030, .099], [s * .052, .022, .083]],
                   [.003, .006, .002], "e2dccf", "Tlocks", 6, .45, 31)
    with m.at(p["S"], p["C"]):
        # The bib of a waterproof apron on two straps, with his name on it.
        rows = [(-.045, .083, .1635), (-.13, .104, .174), (-.24, .127, .178), (-.40, .146, .168)]
        for (y0, w0, z0), (y1, w1, z1) in zip(rows, rows[1:]):
            for a, b in ((-1, 0), (0, 1)):
                bulge = .014
                m.quad([[a * w1, y1, z1 - bulge * abs(a)], [b * w1, y1, z1 - bulge * abs(b)],
                        [b * w0, y0, z0 - bulge * abs(b)], [a * w0, y0, z0 - bulge * abs(a)]],
                       YELLOW, "cloth", (1.2, .8), spec=31)
        m.tube([[-.083, -.045, .150], [0, -.043, .166], [.083, -.045, .150]], .0045, "a96c18", "cloth", 5, .4, 31)
        for s in (-1, 1):
            m.tube([[s * .080, -.046, .151], [s * .092, .040, .098], [s * .088, .064, .010],
                    [s * .060, .010, -.110], [s * .020, -.12, -.142]], .0085, "a96c18", "cloth", 6, .4, 31)
        m.quad([[-.058, -.158, .1785], [.058, -.158, .1785], [.054, -.112, .1755], [-.054, -.112, .1755]],
               "ffffff", "name", spec=32)
        # The straps cross on his back and meet the tie.
        m.box([0, -.245, -.142], [.30, .040, .012], "a96c18", "cloth", 3, 31)
        m.ball([.02, -.245, -.155], [.040, .024, .014], "b9791d", "cloth", 8, .4, 31)
        for s in (-1, 1):
            m.tube([[.02, -.25, -.156], [.02 + s * .035, -.32, -.158], [.02 + s * .025, -.37, -.150]],
                   [.012, .010, .006], "b9791d", "cloth", 5, .4, 31)
