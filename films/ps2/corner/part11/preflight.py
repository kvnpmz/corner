"""Wedding-specific probes, run by the workspace video checker."""

import numpy as np
from functools import lru_cache
import json, hashlib
from pathlib import Path


def frames(p):
    return [1,5,8,10,21,45,59,60,61,64,68,p.rv-1,p.rv,p.rv+1,124,386,419,p.s,p.w0,p.m,p.b,p.touch-1,p.touch,p.load,p.release-1,p.release,p.release+8,p.ready,p.rest,p.N-9]
def eye_masks():
    y, x = (np.mgrid[:384, :384] - 192) / 192
    r = np.hypot(x, y)
    catch = ((x + 0.115) ** 2 + (y + 0.14) ** 2 < 0.062**2) | ((x - 0.152) ** 2 + (y - 0.081) ** 2 < 0.024**2)
    return r >= 0.35, (r >= 0.193) & (r < 0.35) & ~catch


@lru_cache(None)
def contract():
    from PIL import Image
    return np.asarray(Image.open("part11/reference/control-M.png")), json.load(open("part11/reference/irises.json"))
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


def contacts(p, w, f, arms):
    parcel, bag, double, bouquet = p.positions(f, p.rows_at(f))
    assert np.isfinite(arms).all()
    assert np.linalg.norm(arms[:, 2] - arms[:, 0], axis=1).max() < 0.645, (w, f, arms)
    assert np.max(np.linalg.norm(np.diff(arms, axis=1), axis=2)) < 0.34
    if w == "M":
        np.testing.assert_allclose(arms[1, 2], bag + [0.118, -0.041, -0.049], atol=0.0002)
    if w == "G":
        np.testing.assert_allclose(arms[0, 2], p.gus_palm(f,double)[0]+[-.091,-.041,-.011], atol=0.0002)
    if w == "D":
        np.testing.assert_allclose(arms[0, 2], bouquet + [0.052, -0.041, -0.049], atol=0.0002)
    if w=="X":np.testing.assert_allclose(arms[0,2],p.tanner_palm(f,double)[0]+[.129,-.042,-.059],atol=.0002)
    if w in "MD" and w in p.owners(f)["single"]:
        sign = 1 if w == "M" else -1
        wrist = arms[0 if sign == 1 else 1, 2]
        assert np.linalg.norm(wrist - (parcel + [sign * 0.099, -0.041, -0.049])) < 0.017, (
            w,
            f,
            wrist,
            parcel,
        )


def costume(p, w, f):
    b = p.Batch()
    arms = p.person(b, w, f)
    if w in "MGDXS":contacts(p, w, f, arms)
    count = sum(i.size // 3 for _, indices, _ in b.parts.values() for i in indices)
    assert 5900 < count < 8300, (w, f, count)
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
        assert np.linalg.norm(p.footprints(w, f, r) - r[:3], axis=1).max() < 1.77
    if w in p.women:
        dress = np.concatenate(b.parts["silk", 23][0])
        assert dress[:, 1].min() > 0.002 and dress[:, 1].min() < 0.28, (w, f, dress[:, 1].min())


def blocking(p,f):
    own=p.owners(f)
    double='G' if f<p.touch else 'GX' if f<p.release else 'X'
    assert own==dict(bag='M',bagSingles=2,single='D',double=double,load='G' if f<p.load else 'X',bouquet='D',receipt='M',ring='trunk',navy='trunk')
    assert own['load'] in double
    for w in "MGXS":
        r=p.curves[w][f]
        x,z=p.seats[w]
        hip=r[:3]+p.rot(*r[3:6])@[0,-.608,-.026]
        assert abs(hip[0]-x)<.145 and abs(hip[2]-z)<.086 and .552<hip[1]<.645,(w,f,hip)
        feet=p.footprints(w,f,r)
        assert np.allclose(feet[:,1],0) and min(feet[:,2])>z+.3 and r[18]==1
    if f<p.rv:assert all(not np.any(v[f,9:13]) for k,v in p.curves.items() if k!='G')
    if f>=p.rest:assert np.allclose(p.gus_palm(f,p.parcel(f))[0],p.gus_palm(p.rest,p.parcel(p.rest))[0])
    if p.touch<=f<p.release:assert set('GX')<=set(p.cut[f]['visible'])
def clock(p):
    opening=[e for e in p.events if e['startSample']<96000]
    assert len(opening)==1 and (opening[0]['speaker'],opening[0]['text'],opening[0]['startSample'])==('G','SEDUCTION!',0)
    assert 1500<=p.N<=1800
    assert p.registry.lookup('T') and p.registry.lookup('X') and p.registry.lookup('G') is None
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
    return {'aisle':(st.integers(0,p.N-1),lambda f:blocking(p,f)),
        'tailoring':(st.tuples(st.sampled_from(list("MGDTXSW")),st.integers(0,p.N-1)),lambda z:costume(p,*z))}
def check_frame(p,f,image):
    blocking(p,f)
    assert np.asarray(image).std()>12
