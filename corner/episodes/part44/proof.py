from pathlib import Path
import sys, time
import play
from PIL import Image


def sheet(frames, w=270):
    play.data()
    play.setup(w, 4 if w >= 360 else 0)
    folder = play.HERE / "work/detail"
    start = time.monotonic()
    out = []
    for f in frames or [(s["start"] + s["end"]) // 2 for s in play.shots]:
        im = play.render(f)
        im.save(folder / f"fit{f}.jpg", quality=96)
        out.append(im)
    print("PASS", len(out), "frames", round(time.monotonic() - start, 2))
    h = out[0].height
    composite = Image.new("RGB", (w * 5, h * ((len(out) + 4) // 5)))
    for i, img in enumerate(out):
        composite.paste(img, (i % 5 * w, i // 5 * h))
    composite.save(folder / "board.jpg", quality=92)


def embrace():
    import staging as st
    import registry
    play.make_cast()
    light=st.lighting(216,0)
    out=Image.new("RGB",(1080,768))
    for i,t in enumerate([0,10,15,23,36]):
        layers=[]
        for k in "AB":
            m=st.Mesh()
            p=st.rescue(k,t)
            person=play.cast[k]
            mod=registry.lookup(k)
            mod.build(m,person,p)
            mod.dress(m,person,p)
            layers.append(st.actor(k,p,m))
            if "call" in p:
                with (extra:=st.Mesh()).at(*p["call"]):
                    st.phone(extra,t)
                layers.append(dict(mesh=extra.pack(),uniforms=dict(cabin=0)))
            if t==36:
                print(k,p["H"],p["S"],p["P"]["wrist.R"],p["P"]["wrist.L"])
        for j,eye in enumerate([[-.61,1.71,1.31],[1.47,1.9,-.21]]):
            lens=(st.A(eye),st.A([0,1.472,0]),47)
            im=Image.fromarray(light.render(layers,lens,dict(time=t/30,coupeTransmission=0.)))
            out.paste(im,(216*i,384*j))
    out.save(play.HERE/"work/tmp/hug.jpg",quality=95)


if __name__ == "__main__":
    sheet(list(map(int, sys.argv[2:])), int(sys.argv[1]) if len(sys.argv) > 1 else 270)
