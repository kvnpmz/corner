"""Same authored curves, same set, cameras, light, screen and actor source in each run."""

from play import *
import players

print(players.__file__)
setup(270, 4)
data()
strip = Image.new("RGB", (1350, 960))
for j, (name, first) in enumerate([("change", -15), ("yeah", 9)]):
    for i in range(5):
        f = T(name, first + i * 6)
        cx = -0.414 if not j else -0.285
        aim = A([cx, 1.116 if not j else 1.656, -0.16 if not j else 0.008])
        pic = render(f, (aim + [0.136, 0.038, 0.556], aim, 39))
        strip.paste(pic, (i * 270, j * 480))
strip.save("out/part7/comparisons/" + sys.argv[1] + ".jpg", quality=97)
