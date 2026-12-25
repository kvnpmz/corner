"""Printed shirts for Marv and Gus. Part 26's black and white costumes with adjustable artwork and placement."""

import numpy as np
from PIL import Image, ImageDraw, ImageFont


# Add after actors.glsl. The scene chooses the light on the fabric.
FABRIC = """
vec3 printedShirt() {
    vec3 ink=texture(tex,clamp(uv,.003,.997)).rgb;
    vec3 base=artist==0?vec3(.112,.108,.134):vec3(.948,.947,.916);
    float weave=mapAt(cloth,col.xy*2.3).r;
    float folds=.976+.042*cos(uv.y*36.+cos(uv.x*4.)*4.)+.016*sin(uv.y*115.+uv.x*12.);
    return mix(base,ink,step(.0,col.x))*(.64+.36*weave)*folds*clamp(col.z,.46,1.15)
           *(artist==0?1.16:1.13);
}
"""


def fit(key, man):
    """Use the series collar and cuffs in staging.fit. Leave the actor's weave and trousers alone."""
    from ensemble import suit

    band, cuff = {"M": ("262231", "20202c"), "G": ("f3ecde", "f8eee2")}[key]
    man.design.update(crown=None, tie=None, ring=False, cuffs=suit.cuffs(cuff),
                      band=dict(man.design["band"], colour=band))


def artwork(key, text="NO PLANS\nTODAY", *, size=118):
    """RGB shirt map for scope.plain('jersey' + key, image). Substitute any 2:1 design."""
    cloth, ink = {"M": ("#1e1d29", "#fff4dc"), "G": ("#fffbf0", "#2c2230")}[key]
    image = Image.new("RGB", (768, 384), cloth)
    font = ImageFont.truetype("library/cast/DejaVuSerif-Bold.ttf", size)
    ImageDraw.Draw(image).multiline_text((384, 191), text, font=font, anchor="mm",
                                         align="center", spacing=14, fill=ink)
    return np.asarray(image)


def printed(key, pose, packed, *, width=.296, offset=1.41):
    """Register a 2:1 print on the chest. Width in metres, smaller vertical UV offset lifts the print.

    Pass packed layers after any scene-specific tag shifts. No writes to shared costume vertices.
    """
    if not np.isfinite([width, offset]).all() or width <= 0:
        raise ValueError("choose a positive shirt width and finite offset")
    layers = dict(packed)
    front = layers.pop(key + "front").copy()
    local = (front[:, :3] - pose["S"]) @ pose["C"]
    front[:, 6:8] = local[:, :2] / [width, width / 2] + [.5, offset]
    front[:, 8] = np.where(front[:, 11] < 17.2, local[:, 2] - .074, -.08)
    front[:, 9] = local[:, 1]
    front[:, 11] = -23
    layers["jersey" + key] = front
    return layers
