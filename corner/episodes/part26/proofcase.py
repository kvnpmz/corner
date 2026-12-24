"""Side by side insert tests in the show renderer. Writes to work only."""
import numpy as np
import look, pink_coupe as car, cases as c
from model import A, Mesh
from PIL import Image
from pathlib import Path

ROOT=Path(__file__).parent
def test():
    scope=look.Look(252, samples=0,samplers=car.SAMPLERS,episode=(car.HERE/'actors.glsl').read_text()+(car.HERE/'coupe.glsl').read_text()+(ROOT/'street.glsl').read_text())
    car.upload(scope)
    c.ink(scope)
    def image(f,eye,aim,angle,label=True,press=False):
        m=Mesh()
        if f<1200:
            c.luggage(m,f,label=label,press=press)
            c.luggage(m,f,True)
        layers=car.layers(cast='')+[dict(mesh=m.pack(),uniforms=dict(cabin=0))]
        return scope.render(layers,(A(eye),A(aim),angle),dict(brake=1.,casesOn=1.))
    kit=([.665,1.55,2.129],[.703,.905,1.82],36)
    wheel=([.54,1.05,2.57],[.702,.874,1.985],59)
    out=[image(654,*kit,label=False),image(654,*kit),image(1030,*kit),image(1030,*kit,press=True),
         image(441,*wheel),image(494,*wheel),image(922,[1.45,.97,1.89],[.924,.873,1.812],35),
         image(1220,[0,.67,-3.82],[0,.505,-2.3],42)]
    Image.fromarray(np.vstack((np.hstack(out[:4]),np.hstack(out[4:])))).save(ROOT/'work/proof.png')

if __name__=='__main__':
    test()
