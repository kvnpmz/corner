"""One daylight still of Marv's eyes. Compare materials with the same head and light."""

import argparse
from pathlib import Path

from PIL import Image
import paint
import stage
from players import Actor
from rig import A, rot
from stage import Batch, Screen, camera, shadow
from storage import ROOT, output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", action="store_true", help="Stack Parts 7, 8 and 9 top to bottom")
    compare = parser.parse_args().compare
    path = Path("out/part9/comparisons/marv-gaze.png")
    dest = output(path)
    if dest != ROOT / path or dest.exists() or path.is_symlink():
        raise FileExistsError(f"Preserve the previous still or remove the path redirect first: {path}")
    dest.parent.mkdir(parents=True, exist_ok=True)

    width, height = 1620, 378
    screen = Screen(width, height, 4)
    stage.direction = (0.94, 0.56, 0.82)
    stage.ambient = (0.49, 0.482, 0.49)
    stage.keycolor = (0.538, 0.479, 0.39)
    head = Batch()
    anchor = A([0, 1, 0])
    # Level the two globe centres and place the glints just below the upper lids.
    Actor("M").head(head, anchor + [0, 0.027, 0], rot(0, 0, 2.6), blink=0, brow=0.15, gaze=(-1.3, -7))
    shadow.cast(head, anchor)
    at = A([-0.00035, 1.07165, 0])

    def read_eyes():
        screen.start()
        camera(at + [0, 0, 0.60], at, 2.62, width / height)
        head.draw()
        return screen.read()

    still = read_eyes()
    if compare:
        # Both controls are pixel-identical to the M2 and M3 maps in the historical GLBs.
        gap = 8
        panel = Image.new("RGB", (width, height * 3 + 2 * gap), "#171617")
        panel.paste(still, (0, 2 * (height + gap)))
        for row, pixels in enumerate((paint.control_texture(), paint.midpoint_texture())):
            tex = stage.tex(Image.fromarray(pixels.astype("uint8")))
            original = {key: stage.textures[key] for key in ("M2", "M3")}
            try:
                stage.textures.update(dict.fromkeys(original, tex))
                panel.paste(read_eyes(), (0, row * (height + gap)))
            finally:
                stage.textures.update(original)
                tex.release()
        still = panel
    head.release()
    with dest.open("xb") as stream:
        still.save(stream, format="PNG")


if __name__ == "__main__":
    main()
