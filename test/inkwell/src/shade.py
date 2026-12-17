"""Procedural Blender materials for the set. Only their baked result is ever shown."""
import bpy


class G:
    """Tiny node-graph builder."""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.bsdf = self.nt.nodes["Principled BSDF"]
        self.out = self.nt.nodes["Material Output"]

    def node(self, kind, **inputs):
        n = self.nt.nodes.new(kind)
        for k, v in inputs.items():
            if hasattr(n, k) and not isinstance(getattr(n, k), bpy.types.bpy_struct):
                setattr(n, k, v)
            else:
                n.inputs[k].default_value = v
        return n

    def link(self, a, b):
        self.nt.links.new(a, b)

    def coord(self, kind="Object", scale=(1, 1, 1)):
        tc = self.node("ShaderNodeTexCoord")
        mp = self.node("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = scale
        self.link(tc.outputs[kind], mp.inputs["Vector"])
        return mp.outputs["Vector"]

    def ramp(self, fac, stops):
        r = self.node("ShaderNodeValToRGB")
        cr = r.color_ramp
        while len(cr.elements) < len(stops):
            cr.elements.new(0.5)
        for el, (pos, col) in zip(cr.elements, stops):
            el.position = pos
            el.color = (*col, 1)
        self.link(fac, r.inputs["Fac"])
        return r.outputs["Color"]

    def mix(self, a, b, fac, blend="MIX"):
        n = self.node("ShaderNodeMix")
        n.data_type = "RGBA"
        n.blend_type = blend
        if isinstance(fac, float):
            n.inputs[0].default_value = fac
        else:
            self.link(fac, n.inputs[0])
        for i, x in ((6, a), (7, b)):
            if isinstance(x, tuple):
                n.inputs[i].default_value = (*x, 1)
            else:
                self.link(x, n.inputs[i])
        return n.outputs[2]

    def noise(self, vec, scale, detail=4, rough=0.55, distortion=0.0):
        n = self.node("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        n.inputs["Distortion"].default_value = distortion
        self.link(vec, n.inputs["Vector"])
        return n.outputs["Fac"]

    def wave(self, vec, scale, distortion=4.0, detail=3.0, direction="X", kind="BANDS", profile="SIN"):
        """kind BANDS/RINGS; a SAW or TRI kind is taken as the band profile."""
        n = self.node("ShaderNodeTexWave")
        if kind in ("SAW", "TRI", "SIN"):
            kind, profile = "BANDS", kind
        n.wave_type = kind
        n.wave_profile = profile
        if kind == "BANDS":
            n.bands_direction = direction
        n.inputs["Scale"].default_value = scale
        n.inputs["Distortion"].default_value = distortion
        n.inputs["Detail"].default_value = detail
        self.link(vec, n.inputs["Vector"])
        return n.outputs["Fac"]

    def color(self, col, rough=0.8, bump=None, bump_strength=0.15):
        if isinstance(col, tuple):
            self.bsdf.inputs["Base Color"].default_value = (*col, 1)
        else:
            self.link(col, self.bsdf.inputs["Base Color"])
        self.bsdf.inputs["Roughness"].default_value = rough
        if bump is not None:
            b = self.node("ShaderNodeBump")
            b.inputs["Strength"].default_value = bump_strength
            self.link(bump, b.inputs["Height"])
            self.link(b.outputs["Normal"], self.bsdf.inputs["Normal"])
        return self.m


def flat(name, col, rough=0.8):
    g = G(name)
    return g.color(col, rough)


def wood(name, light, dark, scale=3.0, stretch=(1, 1, 8), rough=0.55, planks=0.0):
    g = G(name)
    v = g.coord("Object", stretch)
    grain = g.wave(v, scale, distortion=6.0, detail=4.0, direction="X")
    n = g.noise(v, scale * 2, 3)
    fac = g.mix(grain, n, 0.35)
    col = g.ramp(fac, [(0.15, dark), (0.85, light)])
    if planks:
        v2 = g.coord("Object", (planks, 1, 1))
        seam = g.wave(v2, 1.0, distortion=0.0, detail=0.0, direction="X", kind="SAW")
        sm = g.ramp(seam, [(0.0, (0.55, 0.55, 0.55)), (0.04, (1, 1, 1)), (0.96, (1, 1, 1)), (1.0, (0.6, 0.6, 0.6))])
        col = g.mix(col, sm, 1.0, "MULTIPLY")
    return g.color(col, rough, bump=n, bump_strength=0.05)


def plaster(name, base, var=0.08, scale=6.0):
    g = G(name)
    v = g.coord("Object")
    n = g.noise(v, scale, 6, 0.6)
    lo = tuple(max(0, c * (1 - var * 2)) for c in base)
    hi = tuple(min(1, c * (1 + var)) for c in base)
    col = g.ramp(n, [(0.3, lo), (0.7, hi)])
    return g.color(col, 0.9, bump=n, bump_strength=0.08)


def wallpaper(name, base, stripe, scale=26.0):
    g = G(name)
    v = g.coord("Object")
    w = g.wave(v, scale, distortion=0.2, detail=0.0, direction="X")
    stripes = g.ramp(w, [(0.0, base), (0.55, base), (0.62, stripe), (0.9, stripe), (0.97, base)])
    n = g.noise(v, 4.0, 5, 0.6)
    age = g.ramp(n, [(0.25, (0.82, 0.78, 0.72)), (0.75, (1.0, 1.0, 1.0))])
    col = g.mix(stripes, age, 1.0, "MULTIPLY")
    return g.color(col, 0.85)


def checks(name, a, b, scale=10.0):
    g = G(name)
    v = g.coord("Object")
    c = g.node("ShaderNodeTexChecker")
    c.inputs["Scale"].default_value = scale
    c.inputs["Color1"].default_value = (*a, 1)
    c.inputs["Color2"].default_value = (*b, 1)
    g.link(v, c.inputs["Vector"])
    n = g.noise(v, 30.0, 3)
    weave = g.ramp(n, [(0.3, (0.85, 0.85, 0.85)), (0.7, (1, 1, 1))])
    col = g.mix(c.outputs["Color"], weave, 1.0, "MULTIPLY")
    return g.color(col, 0.9)


def ceramic(name, col, rough=0.3):
    g = G(name)
    v = g.coord("Object")
    n = g.noise(v, 18.0, 3)
    c = g.ramp(n, [(0.3, tuple(x * 0.92 for x in col)), (0.7, col)])
    return g.color(c, rough)


def image_mat(name, img, rough=0.8, interp="Linear"):
    g = G(name)
    t = g.node("ShaderNodeTexImage")
    t.image = img
    t.interpolation = interp
    return g.color(t.outputs["Color"], rough)


def emit(name, col, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m
