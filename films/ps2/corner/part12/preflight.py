"""Wedding-specific probes, run by the workspace video checker."""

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
    return np.asarray(Image.open("part12/reference/control-M.png")), json.load(open("part12/reference/irises.json"))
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



def costume(p,w,f):
    b = p.Batch()
    arms = p.person(b, w, f)
    if w in "MGDXSYQH":contacts(p,w,f,arms)
    count = sum(i.size // 3 for _, indices, _ in b.parts.values() for i in indices)
    assert 5650 < count < 8500, (w, f, count)
    assert not any(t.endswith("print") for t, m in b.parts)
    for k in "23":
        a = np.concatenate(b.parts[w + k, 2][0])
        assert np.isfinite(a).all() and a[:, 8].min() >= 0.99
    if w in "MG":
        blade = np.concatenate(b.parts["letters", 0][0])
        r = p.curves[w][f]
        local = (blade[:, :3] - r[:3]) @ p.rot(*r[3:6])
        assert blade.shape == (60, 11)
        uv = blade[:, 6:8]
        assert np.allclose(uv[:, 0].reshape(12, 5), np.linspace(0, 1, 5), atol=1e-6)
        assert np.allclose(uv[:, 1], (-local[:, 1] - 0.108) / 0.328, atol=3e-6)
        xx = local[:, 0].reshape(12, 5)
        widths = np.array(
            [0.016, 0.023, 0.033, 0.041, 0.047, 0.058, 0.061, 0.063, 0.064, 0.064, 0.064, 0.064]
        )
        assert np.allclose((xx[:, 4] - xx[:, 0]) / 2, widths, atol=3e-6)
        assert all(np.corrcoef(x, np.arange(5))[0, 1] > 0.999 for x in xx)
        assert local[:, 2].min() > 0.085
def frames(p):return [1,6,14,34,47,51,59,60,61,63,97,115,116,132,153,213,286,347,380,533,614,784,855,990,1003,1085,1197,1218,1287,1345,1413,1424,1441,1457,1463,1620,1755,1769]
def contacts(p,w,f,arms):
    assert np.isfinite(arms).all()
    assert np.max(np.linalg.norm(arms[:,2]-arms[:,0],axis=1))<=.633
    assert np.max(np.linalg.norm(np.diff(arms,axis=1),axis=2))<.34
def duration(N):
    assert 1500 <= N <= 1800, N
def blocking(p,f):
    own=p.owners(f)
    assert own['bagSingles']==2 and own['receipt']==own['bag']=='M' and own['single']==own['bouquet']=='D'
    assert own['double']=='X' and own['navy']==own['ring']=='trunk'
    assert own['glasses']==('G' if f>=1003 else 'Q')
    if f<60:assert all(not np.any(v[f,9:13]) for k,v in p.curves.items() if k!='M')
    if 47<=f<=63:assert np.linalg.norm(p.lip(p.curves['B'][f],'B')-p.lip(p.curves['H'][f],'H'))<.001
    if 155<=f<1045:
        hip=p.local(p.curves['D'][f],[0,-.61,0])
        assert abs(hip[1]-.605)<.01 and np.linalg.norm((hip-p.chair_at(f))[[0,2]])<.06
    if 1218<=f<=1393:assert p.held(f)==1
    if 1457<=f:assert np.linalg.norm(p.tier(f,2)[0]-p.dish(f))<.019
def clock(p):
    duration(p.N)
    assert p.N==1770 and len(p.events)==28
    assert p.N==p.B['frames']==len(p.cut)
    op=[e for e in p.events if e['startSample']<96000]
    assert len(op)==1 and (op[0]['speaker'],op[0]['text'],op[0]['startSample'])==('M','KISS!',0)
    assert set(p.registry._registered)==set('XTQHY')
    assert set(p.cast)==set('MGDEIORXBSPCJVLKNAFTWYQH')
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
    return {'reception':(st.integers(0,p.N-1),lambda f:blocking(p,f)),
        'tailoring':(st.tuples(st.sampled_from(list("MGDTXSWYQHB")),st.integers(0,p.N-1)),lambda z:costume(p,*z))}
def check_frame(p,f,image):
    blocking(p,f)
    assert np.asarray(image).std()>12
