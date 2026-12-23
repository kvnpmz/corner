"""Hand props: laptop, lotion bottle and dollop, cake and candle, Gus's phone. Metres.
Tags: -30 laptop shell, -31 laptop screen (emissive, faces Marv), -32 bottle, -33 lotion,
-34 cake, -35 candle flame (emissive), -36 phone shell, -37 phone photo (emissive)."""
import numpy as np
from model import A, rx, ry, rz, norm

LAPTOP = A([0.0, 0.0, 0.66])  # centre of the keyboard deck on the carpet
DECK = (0.33, 0.017, 0.225)
HINGE = LAPTOP + A([0.0, DECK[1], DECK[2] / 2])
LID = (0.33, 0.215, 0.008)
OPEN = 108.0  # degrees between deck and lid


def lid_frame(angle):
    """Rotation of the lid about its hinge. 0 is shut on the deck, OPEN is upright behind it."""
    return rx(-(180 - angle) if angle > 0 else -180)


def laptop(m, angle=OPEN, screen=True):
    w, h, d = DECK
    m.box(LAPTOP + [0, h / 2, 0], [w, h, d], "3a3d46", "metal", spec=-30)
    m.box(LAPTOP + [0, h + 0.0006, -0.012], [w - 0.03, 0.001, d - 0.06], "1c1d22", "grain", spec=-30)
    m.box(LAPTOP + [0, h + 0.0006, -d / 2 + 0.035], [0.1, 0.001, 0.05], "4a4e58", "metal", spec=-30)
    # The lid turns about the hinge from flat on the deck (0) to open.
    t = np.radians(angle)
    up = A([0, np.sin(t), -np.cos(t)])  # along the lid, away from the hinge
    out = A([0, np.cos(t), np.sin(t)])  # the lid's back, facing away from the keyboard
    lw, lh, ld = LID
    centre = HINGE + up * (lh / 2) + out * (ld / 2)
    R = np.column_stack((A([1, 0, 0]), up, out))
    m.box(centre, [lw, lh, ld], "3b3f49", "metal", spec=-30, rot=R)
    if screen:
        face = HINGE + up * (lh / 2 + 0.004) - out * 0.0006
        m.box(face, [lw - 0.024, lh - 0.03, 0.0012], "ffffff", "grain", spec=-31, rot=R)
    return HINGE + up * lh, up, out


BOTTLE = 0.7   # scale: about 11 cm tall


def bottle(m, at, R, cap=0.0):
    """A small unlabelled white bottle with a flip cap. at is the bottle's centre, R its frame
    (local +Y from the base to the cap). cap 0 shut, 1 flicked open."""
    with m.at(at, R * BOTTLE):
        m.lathe([0, -0.055, 0], [(0, 0.0), (0.0, 0.019), (0.004, 0.022), (0.075, 0.022), (0.088, 0.019),
                                 (0.094, 0.012), (0.098, 0.0)], "f4f1ea", "grain", 16, 0.6, -32)
        m.lathe([0, 0.040, 0], [(0, 0.013), (0.016, 0.013), (0.017, 0.0)], "ece8de", "grain", 14, 0.5, -32)
        # The flap hinges at the back of the cap.
        with m.at([0, 0.057, -0.012], rx(-125 * cap)):
            m.lathe([0, 0, 0.012], [(0, 0.012), (0.005, 0.012), (0.006, 0.0)], "e2ddd0", "grain", 12, 0.5, -32)
        if cap > 0.5:
            m.lathe([0, 0.057, 0], [(0, 0.003), (0.006, 0.002), (0.007, 0.0)], "d8d2c4", "grain", 8, 0.5, -32)


def dollop(m, palm, normal, size=1.0):
    """A white dollop sitting on the palm."""
    if size <= 0:
        return
    n = norm(A(normal))
    m.ball(palm + n * 0.006 * size, A([0.017, 0.009, 0.017]) * size, "fbf8f1", "flat", 10, 0.7, -33)
    m.ball(palm + n * 0.013 * size, A([0.008, 0.006, 0.008]) * size, "ffffff", "flat", 8, 0.7, -33)


def splutter(m, start, end, u):
    """The wet splutter in flight from the nozzle to the palm, 0..1."""
    if not 0 < u < 1:
        return
    p = start + (end - start) * u
    m.ball(p, A([0.006, 0.012, 0.006]) * (0.7 + 0.6 * u), "fbf8f1", "flat", 8, 0.7, -33)


def cake(m, at, R, flame_lean=0.0, lit=True, t=0.0):
    """A small iced cake with one lit candle. at is the base centre of the cake."""
    with m.at(at, R):
        m.lathe([0, 0, 0], [(0, 0.0), (0.0, 0.088), (0.055, 0.09), (0.062, 0.086), (0.064, 0.0)],
                "fbf2e6", "grain", 24, 0.55, -34)
        m.lathe([0, 0, 0], [(0.0, 0.098), (0.004, 0.11), (0.006, 0.0)], "e9e4d8", "metal", 24, 0.5, -34)
        for a in np.linspace(0, 2 * np.pi, 16, endpoint=False):
            m.ball([0.083 * np.sin(a), 0.062, 0.083 * np.cos(a)], 0.0085, "f2a8b8", "grain", 6, 0.7, -34)
            m.ball([0.089 * np.sin(a + 0.2), 0.012, 0.089 * np.cos(a + 0.2)], 0.007, "f7c6cf", "grain", 6, 0.7, -34)
        m.tube([[0, 0.063, 0], [0, 0.125, 0]], 0.0042, "e85f7a", "grain", 8, 0.4, -34)
        for y in (0.075, 0.095, 0.115):
            m.tube([[0, y, 0], [0, y + 0.006, 0]], 0.0045, "fbf2e6", "grain", 8, 0.4, -34)
        m.tube([[0, 0.125, 0], [0, 0.131, 0]], 0.0008, "2a1d18", "grain", 4, 0.4, -34)
        if lit:
            wobble = 0.08 * np.sin(23 * t) + 0.05 * np.sin(37 * t + 1)
            with m.at([0, 0.131, 0], rz(-flame_lean) @ rx(wobble * 10)):
                m.lathe([0, 0, 0], [(0.0, 0.0), (0.003, 0.0045), (0.009, 0.0058), (0.017, 0.004), (0.027, 0.0)],
                        "fff2c0", "flat", 10, 0.8, -35)
    return at + R @ A([0, 0.14, 0])


def phone(m, at, R, photo=True):
    """Gus's phone, screen along local +Z. 7 x 15 cm."""
    with m.at(at, R):
        m.box([0, 0, 0], [0.072, 0.15, 0.008], "1e1b24", "metal", spec=-36)
        m.box([0, 0, -0.0036], [0.068, 0.144, 0.002], "2f2a36", "grain", spec=-36)
        if photo:
            m.quad([[-0.032, -0.069, 0.0042], [0.032, -0.069, 0.0042], [0.032, 0.069, 0.0042], [-0.032, 0.069, 0.0042]],
                   "ffffff", "photo", spec=-37)
