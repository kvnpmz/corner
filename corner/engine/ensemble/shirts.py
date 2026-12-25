"""Marv's and Gus's printed shirts from Part 26, which they wear by default from Part 32."""

import numpy as np
from PIL import Image, ImageDraw, ImageFont


SINCE = 32  # Earlier films dressed the men themselves and must rebuild as they did.
BLACK, WHITE = -901, -902  # The default shirts' materials. light.glsl paints them.

# For a film that dresses a man itself. Add after actors.glsl and paint material -23 with it.
FABRIC = """
vec3 printedShirt() { return seriesShirt(artist==0); }
"""


def fit(key, man):
    """Use the series collar and cuffs in staging.fit. Leave the actor's weave and trousers alone."""
    from ensemble import suit

    band, cuff = {"M": ("262231", "20202c"), "G": ("f3ecde", "f8eee2")}[key]
    man.design.update(crown=None, tie=None, ring=False, cuffs=suit.cuffs(cuff),
                      band=dict(man.design["band"], colour=band))


def artwork(key, text="NO PLANS\nTODAY", *, size=118):
    """RGB shirt map for scope.plain(name, image). Substitute any 2:1 design."""
    cloth, ink = {"M": ("#1e1d29", "#fff4dc"), "G": ("#fffbf0", "#2c2230")}[key]
    image = Image.new("RGB", (768, 384), cloth)
    font = ImageFont.truetype("library/cast/DejaVuSerif-Bold.ttf", size)
    ImageDraw.Draw(image).multiline_text((384, 191), text, font=font, anchor="mm",
                                         align="center", spacing=14, fill=ink)
    return np.asarray(image)


def _print(front, pose, width, offset, material):
    """Lay the print out on the chest of a jacket front, changing the vertices given."""
    local = (front[:, :3] - pose["S"]) @ pose["C"]
    front[:, 6:8] = local[:, :2] / [width, width / 2] + [.5, offset]
    front[:, 8] = np.where(front[:, 11] < 17.2, local[:, 2] - .074, -.08)
    front[:, 9] = local[:, 1]
    front[:, 11] = material
    return front


def printed(key, pose, packed, *, width=.296, offset=1.41):
    """Register a 2:1 print on the chest. Width in metres, smaller vertical UV offset lifts the print.

    Pass packed layers after any scene-specific tag shifts. No writes to shared costume vertices.
    """
    if not np.isfinite([width, offset]).all() or width <= 0:
        raise ValueError("choose a positive shirt width and finite offset")
    layers = dict(packed)
    layers["jersey" + key] = _print(layers.pop(key + "front").copy(), pose, width, offset, -23)
    return layers


def earpiece(batch, pose):
    """Marv's earpiece as Part 26 wired it, with a coiled lead to his shoulder."""
    from ensemble import tux
    from model import mix

    tux.earpiece(batch, pose)
    head = pose["R"]["head"]
    ear = pose["H"] + head @ [-.09, -.027, -.008]
    clip = pose["S"] + pose["C"] @ [-.124, -.006, -.032]
    coil = [mix(ear, clip, t) + head @ [-.006 * np.sin(t * 65), 0, .006 * np.cos(t * 65)]
            for t in np.linspace(0, 1, 66)]
    batch.tube(coil, .0026, "bca98b", "metal", 5, spec=44)
    batch.wired = True  # a film's own tux.earpiece call then adds nothing


class Shirted:
    """Marv or Gus in his series shirt, and Marv with his earpiece, with no code from the film."""

    def __init__(self, module):
        self.module = module

    def __getattr__(self, name):
        return getattr(self.module, name)

    def paint(self, key):
        from ensemble import men

        materials = self.module.paint(key)
        men.PLAIN[key + "front"] = artwork(key)  # men.upload puts this over the painted jacket front
        return materials

    def cast(self, key, materials):
        man = self.module.cast(key, materials)
        fit(key, man)
        return man

    def dress(self, batch, man, pose):
        self.module.dress(batch, man, pose)
        name, material = man.key + "front", BLACK if man.key == "M" else WHITE
        batch.batches[name] = [_print(v.copy(), pose, .296, 1.41, material) for v in batch.batches[name]]
        if man.key == "M":
            earpiece(batch, pose)
