"""Hand-painted map library for the car lane.

Five seamless 512 px RGB maps generated here with numpy only (FFT brush
noise and a periodic Voronoi flagstone grid).  They are uploaded through the
live look (`scope.map`) and sampled as real textures in episode_car.glsl, so
the surfaces get the coarse, mottled, painterly coat the V4 studies use
instead of flat vertex colour:

    wash     soft brush-cloud mottling (value and temperature drift)
    cobble   night courtyard flagstones with dark mortar joints
    stucco   warm aged plaster: trowel patches, stains, hairline cracks
    wood     dark vertical garage-door planks with grain and plank gaps
    leaf     crowded leaf dabs for hedges, ivy and potted shrubs

Every map repeats seamlessly because the noise is periodic and the Voronoi
grid wraps.  Values are RGB in 0..1; `scope.map` stores the half range that
`mapAt`/`*2.` read back.
"""

import numpy as np

SIZE = 512


def _noise(rng, n, beta=2.0, rx=1.0, ry=1.0, rot=0.0, lo=0.0):
    """Periodic fractal noise, 0..1.  rx/ry stretch the spectrum along two axes."""
    white = rng.standard_normal((n, n))
    spec = np.fft.fft2(white)
    f = np.fft.fftfreq(n) * n
    kx, ky = np.meshgrid(f, f)
    c, s = np.cos(rot), np.sin(rot)
    u = (kx * c + ky * s) / rx
    v = (-kx * s + ky * c) / ry
    r = np.sqrt(u * u + v * v)
    gain = 1.0 / (1.0 + (r / max(lo, 1e-3)) ** beta)
    gain[0, 0] = 0.0
    out = np.real(np.fft.ifft2(spec * gain))
    a, b = np.percentile(out, [1.5, 98.5])
    return np.clip((out - a) / (b - a + 1e-9), 0.0, 1.0)


def _rgb(r, g, b):
    return np.clip(np.stack([r, g, b], -1), 0.0, 1.0).astype(np.float32)


def wash(n=SIZE):
    rng = np.random.default_rng(4107)
    cloud = _noise(rng, n, 2.5, 1.0, 1.0, 0.3, 1.6)
    diag = _noise(rng, n, 1.45, 4.2, 0.62, 0.72, 0.9)
    diag2 = _noise(rng, n, 1.3, 4.8, 0.55, -0.62, 0.8)
    cloud2 = _noise(rng, n, 2.7, 1.2, 0.85, -0.4, 1.3)
    cloud3 = _noise(rng, n, 2.2, 0.9, 1.3, 0.2, 1.2)
    r = 0.50 + 0.42 * (cloud - 0.5) + 0.30 * (diag - 0.5) + 0.10 * (cloud2 - 0.5)
    g = 0.50 + 0.40 * (cloud - 0.5) + 0.26 * (diag2 - 0.5) + 0.10 * (cloud3 - 0.5)
    b = 0.50 + 0.36 * (cloud2 - 0.5) + 0.30 * (diag - 0.5) + 0.08 * (cloud - 0.5)
    # warm dabs in red, cool dabs in blue, kept subtle
    wd = np.clip((diag2 - 0.62) * 3.0, 0.0, 1.0)
    cd = np.clip((diag - 0.64) * 3.0, 0.0, 1.0)
    r += 0.10 * wd - 0.05 * cd
    g += 0.03 * wd
    b += 0.10 * cd - 0.06 * wd
    return _rgb(r, g, b)


def cobble(n=SIZE, cells=6):
    rng = np.random.default_rng(7121)
    px = (np.arange(n) + 0.5) / n * cells
    xx, yy = np.meshgrid(px, px)
    ix, iy = np.floor(xx).astype(int), np.floor(yy).astype(int)
    jx = rng.uniform(0.18, 0.82, (cells, cells))
    jy = rng.uniform(0.18, 0.82, (cells, cells))
    tone = rng.uniform(0.0, 1.0, (cells, cells))
    cellp = rng.uniform(0.0, 1.0, (cells, cells, 3))
    d1 = np.full((n, n), 9.0)
    d2 = np.full((n, n), 9.0)
    cbest = np.zeros((n, n), int)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            cx, cy = ix + ox, iy + oy
            wx, wy = cx % cells, cy % cells
            dx = (wx + jx[wy, wx]) - xx
            dy = ((wy + jy[wy, wx]) - yy) * 1.18
            dd = np.sqrt(dx * dx + dy * dy)
            closer = dd < d1
            d2 = np.where(closer, d1, np.minimum(d2, dd))
            cbest = np.where(closer, wy * cells + wx, cbest)
            d1 = np.where(closer, dd, d1)
    gap = d2 - d1
    mortar = 1.0 - np.clip((gap - 0.035) / 0.07, 0.0, 1.0)
    tj = tone.ravel()[cbest]
    cj = cellp.reshape(-1, 3)[cbest]
    # cool blue-grey stones with a few warm ochre ones
    lo = np.array([0.34, 0.35, 0.43])
    hi = np.array([0.62, 0.56, 0.50])
    stone = lo + (hi - lo) * tj[..., None]
    stone = stone * (0.82 + 0.36 * cj)
    # bevel highlight on the lit top-left of each stone and darker rim
    bevel = np.clip((gap - 0.07) / 0.10, 0.0, 1.0)
    stone *= 0.80 + 0.34 * bevel[..., None]
    grain = _noise(rng, n, 1.7, 1.0, 1.0, 0.3, 3.0)
    stone *= 0.80 + 0.40 * grain[..., None]
    mort = np.array([0.115, 0.105, 0.135]) * (0.75 + 0.5 * grain[..., None])
    out = stone * (1.0 - mortar[..., None]) + mort * mortar[..., None]
    # soft damp patches crossing joints
    damp = _noise(rng, n, 2.6, 1.0, 1.0, 0.0, 1.2)
    out *= 0.72 + 0.48 * damp[..., None]
    return np.clip(out, 0.0, 1.0).astype(np.float32)


def stucco(n=SIZE):
    rng = np.random.default_rng(9913)
    cloud = _noise(rng, n, 2.6, 1.0, 1.0, 0.2, 1.5)
    trowel = _noise(rng, n, 1.5, 2.6, 0.9, 0.8, 1.0)
    fine = _noise(rng, n, 1.0, 1.0, 1.0, 0.0, 6.0)
    stain = _noise(rng, n, 2.0, 0.45, 1.6, 0.0, 1.1)   # vertical damp streaks
    lo = np.array([0.52, 0.41, 0.29])
    hi = np.array([0.92, 0.83, 0.67])
    t = np.clip(0.20 + 0.62 * cloud + 0.30 * (trowel - 0.5), 0.0, 1.0)
    col = lo + (hi - lo) * t[..., None]
    col *= (0.86 + 0.26 * fine[..., None])
    col *= (0.78 + 0.34 * stain[..., None])
    # patched repairs: a few flatter, paler rectangles with trowel edges
    patch = _noise(rng, n, 3.4, 1.3, 1.1, 0.5, 0.8)
    p = np.clip((patch - 0.60) * 8.0, 0.0, 1.0)
    col = col * (1.0 - 0.45 * p[..., None]) + np.array([0.86, 0.78, 0.64]) * 0.45 * p[..., None]
    # hairline cracks: thin contour lines of two smooth fields
    for seed, width, depth in ((rng, 0.008, 0.42), (rng, 0.006, 0.32)):
        fld = _noise(seed, n, 2.2, 1.1, 1.0, 0.4, 1.1)
        line = 1.0 - np.clip(np.abs(fld - 0.5) / width, 0.0, 1.0)
        wob = _noise(seed, n, 1.6, 1.0, 1.0, 1.1, 4.0)
        line *= np.clip((wob - 0.30) * 3.0, 0.0, 1.0)
        col *= (1.0 - depth * line[..., None])
    # warm ochre bloom near the bottom third
    yy = np.linspace(0.0, 1.0, n)[:, None]
    col *= (0.90 + 0.22 * yy[..., None])
    return np.clip(col, 0.0, 1.0).astype(np.float32)


def wood(n=SIZE, planks=8):
    rng = np.random.default_rng(3529)
    pw = n / planks
    xx, yy = np.meshgrid(np.arange(n), np.arange(n))
    plank = (xx // pw).astype(int) % planks
    tone = rng.uniform(0.0, 1.0, planks)
    shift = rng.uniform(0.0, 1.0, (planks, 2))
    # grain: strongly stretched along y, with per-plank offset
    grain = _noise(rng, n, 1.35, 0.55, 7.0, 0.02, 2.2)
    grain2 = _noise(rng, n, 1.0, 0.30, 3.0, -0.03, 6.0)
    fine = _noise(rng, n, 1.0, 1.0, 1.0, 0.0, 8.0)
    wave = np.sin(xx * 0.16 + grain * 2.0 + shift[plank, 0][...] * 6.0) * 0.5 + 0.5
    g = 0.55 * grain + 0.30 * wave + 0.15 * grain2
    lo = np.array([0.16, 0.085, 0.050])
    hi = np.array([0.48, 0.30, 0.17])
    t = np.clip(0.22 + 0.66 * g + 0.26 * (tone[plank] - 0.5), 0.0, 1.0)
    col = lo + (hi - lo) * t[..., None]
    col *= (0.85 + 0.30 * fine[..., None])
    # dark gap between planks and a lit chamfer on the right edge of each
    fx = np.mod(xx, pw)
    gap = 1.0 - np.clip((fx - 1.0) / 3.0, 0.0, 1.0) - np.clip((pw - 1.0 - fx) / 3.0, 0.0, 1.0)
    col *= (1.0 - 0.78 * gap[..., None])
    edge = np.clip((fx - (pw - 7.0)) / 4.0, 0.0, 1.0) * (1.0 - gap)
    col += np.array([0.16, 0.11, 0.07]) * edge[..., None] * 0.6
    # knots
    for _ in range(7):
        kx, ky = rng.uniform(0, n, 2)
        dx = np.minimum(np.abs(xx - kx), n - np.abs(xx - kx)) / 15.0
        dy = np.minimum(np.abs(yy - ky), n - np.abs(yy - ky)) / 9.0
        r = np.sqrt(dx * dx + dy * dy)
        ring = np.exp(-r * r * 1.4)
        col *= (1.0 - 0.45 * ring[..., None])
    return np.clip(col, 0.0, 1.0).astype(np.float32)


def leaf(n=SIZE):
    rng = np.random.default_rng(6073)
    big = _noise(rng, n, 1.25, 1.0, 1.0, 0.5, 4.5)
    dabs = _noise(rng, n, 1.05, 1.3, 0.85, -0.6, 7.0)
    dabs2 = _noise(rng, n, 1.1, 0.8, 1.4, 0.9, 6.0)
    veil = _noise(rng, n, 2.3, 1.0, 1.0, 0.0, 1.4)
    dark = np.array([0.055, 0.14, 0.070])
    mid = np.array([0.16, 0.33, 0.12])
    light = np.array([0.46, 0.58, 0.20])
    pale = np.array([0.70, 0.70, 0.34])
    m1 = np.clip((dabs - 0.52) / 0.20, 0.0, 1.0)
    m2 = np.clip((dabs2 - 0.60) / 0.18, 0.0, 1.0)
    col = dark + (mid - dark) * big[..., None]
    col = col * (1.0 - 0.85 * m1[..., None]) + light * 0.85 * m1[..., None]
    col = col * (1.0 - 0.6 * m2[..., None]) + pale * 0.6 * m2[..., None]
    col *= (0.68 + 0.55 * veil[..., None])
    # dark gaps between leaf clumps
    gap = np.clip((dabs - 0.33) / 0.10, 0.0, 1.0)
    col *= (0.35 + 0.65 * gap[..., None])
    # a scatter of warm blossoms
    fl = np.clip((_noise(rng, n, 0.9, 1.6, 1.6, 0.2, 10.0) - 0.80) / 0.08, 0.0, 1.0)
    col = col * (1.0 - 0.8 * fl[..., None]) + np.array([0.93, 0.55, 0.42]) * 0.8 * fl[..., None]
    return np.clip(col, 0.0, 1.0).astype(np.float32)


def maps():
    return {
        "wash": wash(),
        "cobble": cobble(),
        "stucco": stucco(),
        "wood": wood(),
        "leaf": leaf(),
    }


if __name__ == "__main__":
    for name, im in maps().items():
        print(name, im.shape, round(float(im.mean()), 3), round(float(im.std()), 3))
