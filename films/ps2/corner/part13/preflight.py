"""Brunch-specific probes, run by the workspace video checker."""

import numpy as np
from functools import lru_cache
import json, hashlib
from pathlib import Path


def eye_masks():
    y, x = (np.mgrid[:384, :384] - 192) / 192
    r = np.hypot(x, y)
    catch = ((x + 0.115) ** 2 + (y + 0.14) ** 2 < 0.062**2) | ((x - 0.152) ** 2 + (y - 0.081) ** 2 < 0.024**2)
    return r >= 0.35, (r >= 0.193) & (r < 0.35) & ~catch


@lru_cache(None)
def contract():
    from PIL import Image
    return np.asarray(Image.open("part13/reference/control-M.png")), json.load(open("part13/reference/irises.json"))
def eye_colour(rgb, w):
    import paint

    assert rgb.shape == (384, 384, 3)
    assert rgb[192, 192].max() < 30, "lost pupil"
    assert rgb[165, 170].min() >= 190 and rgb[208, 221, 0] > 133, "lost catchlight"
    shell, iris = eye_masks()
    ref, scheme = contract()
    assert list(paint.IRIS[w]) == scheme[w]
    assert np.array_equal(rgb[shell], ref[shell]), "changed or pale sclera"
    assert np.array_equal(rgb[~(shell | iris)], ref[~(shell | iris)]), "pupil or reflections"
    assert np.array_equal(rgb[iris], np.asarray(paint.eyes(w))[iris]), "wrong iris"
    assert np.array_equal(rgb[iris], ref[iris]) if w == "M" else not np.array_equal(rgb[iris], ref[iris])
    r, g, b = rgb[iris].mean(0)
    assert g / r > 0.53 and b / r > 0.28, "red iris"
    if w == "D":
        assert g > r > b
    if w == "G":
        assert b > g > r
    if w == "M":
        assert r > g > b


def cast_eyes(w):
    from stage import textures

    pair = []
    for k in ("2", "3"):
        t = textures[w + k]
        pixels = np.frombuffer(t.read(), dtype=np.uint8).reshape(384, 384, 4)[:, :, :3]
        eye_colour(pixels, w)
        pair.append(pixels)
    assert np.array_equal(*pair), "unequal eye textures"
    return pair[0]


def duration(N):
    assert 1500 <= N <= 1800, N
def frames(p):return [1,4,12,15,42,59,60,62,154,182,242,271,506,518,565,815,831,848,899,965,992,1168,1333,1366,1387,1436,1458,1475,1554,1594,1606,1609,1639,1699,1717,1763]
def blocking(p,f):
    if f<60:assert all(not np.any(v[f,9:13]) for k,v in p.curves.items() if k!='M')
    assert p.owners(f)['glasses']==('G' if f<1606 else 'Q' if f>1609 else 'shared')
    if f>=859:assert abs(p.turn(f)+90)<1.e-8
    points=p.corners(f)
    assert points.shape==(4,3) and np.isfinite(points).all()
    assert np.min(points[:,1])>=(1.019 if f>=953 else .85)
    if f>=1464:assert np.ptp(points[:,0])<=.341
    if 1388<=f<=1392:assert max(np.linalg.norm(points[:2]-points[2:],axis=1))<.061
def clock(p):
    duration(p.N)
    assert p.N==1794 and len(p.events)==25
    assert p.N==p.B['frames']==len(p.cut)
    op=[e for e in p.events if e['startSample']<96000]
    assert len(op)==1 and (op[0]['speaker'],op[0]['text'],op[0]['startSample'])==('M','GUS!',0)
    assert set(p.registry._registered)==set('QY')
    assert set(p.cast)==set('MGDICRFVSKWYQ')
    def compare(path,data):
        assert Path(path).read_text()==json.dumps(data,indent=1)+'\n',path
    old=p.dump
    try:
        p.dump=compare
        p.log()
    finally:p.dump=old
def properties(p,st):
    clock(p)
    for w in p.cast:cast_eyes(w)
    return {'turntable':(st.integers(0,p.N-1),lambda f:blocking(p,f)),
        'pockets':(st.integers(955,1465),lambda f:blocking(p,f))}
def check_frame(p,f,image):
    blocking(p,f)
    assert np.asarray(image).std()>9
