"""Tiny expression builder: write scalar maths in Python, get Cycles SVM nodes.

    E = Ex(node_tree)
    x = E.sep(E.coord("Object"), 0)
    a = (x * 3.0 + 1.0).floor()
    E.link_to(a, some_socket)
"""
import bpy


class V:
    def __init__(self, E, sock):
        self.E, self.s = E, sock

    def _b(self, op, o, rev=False):
        return self.E.math(op, o, self) if rev else self.E.math(op, self, o)

    __add__ = lambda s, o: s._b("ADD", o)
    __radd__ = lambda s, o: s._b("ADD", o, True)
    __sub__ = lambda s, o: s._b("SUBTRACT", o)
    __rsub__ = lambda s, o: s._b("SUBTRACT", o, True)
    __mul__ = lambda s, o: s._b("MULTIPLY", o)
    __rmul__ = lambda s, o: s._b("MULTIPLY", o, True)
    __truediv__ = lambda s, o: s._b("DIVIDE", o)
    __rtruediv__ = lambda s, o: s._b("DIVIDE", o, True)
    __pow__ = lambda s, o: s._b("POWER", o)
    __lt__ = lambda s, o: s._b("LESS_THAN", o)
    __gt__ = lambda s, o: s._b("GREATER_THAN", o)
    __neg__ = lambda s: s._b("MULTIPLY", -1.0)

    def floor(self): return self.E.math("FLOOR", self)
    def fract(self): return self.E.math("FRACT", self)
    def abs(self): return self.E.math("ABSOLUTE", self)
    def sin(self): return self.E.math("SINE", self)
    def exp(self): return self.E.math("EXPONENT", self)
    def clamp(self): return self.E.math("MINIMUM", self.E.math("MAXIMUM", self, 0.0), 1.0)
    def min(self, o): return self.E.math("MINIMUM", self, o)
    def max(self, o): return self.E.math("MAXIMUM", self, o)


class Ex:
    def __init__(self, nt):
        self.nt = nt
        self.y = 0

    def _n(self, kind):
        n = self.nt.nodes.new(kind)
        n.location = (-200 - (self.y // 40) * 180, -(self.y % 40) * 60)
        self.y += 1
        return n

    def _in(self, sock, v):
        if isinstance(v, V):
            self.nt.links.new(v.s, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=None):
        n = self._n("ShaderNodeMath")
        n.operation = op
        self._in(n.inputs[0], a)
        if b is not None:
            self._in(n.inputs[1], b)
        return V(self, n.outputs[0])

    def smoothstep(self, e0, e1, x):
        n = self._n("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        n.inputs["From Min"].default_value = e0
        n.inputs["From Max"].default_value = e1
        self._in(n.inputs["Value"], x)
        return V(self, n.outputs[0])

    def coord(self, kind="Object"):
        n = self._n("ShaderNodeTexCoord")
        return n.outputs[kind]

    def sep(self, vec_sock, i):
        n = self._n("ShaderNodeSeparateXYZ")
        self.nt.links.new(vec_sock if not isinstance(vec_sock, V) else vec_sock.s, n.inputs[0])
        return V(self, n.outputs[i])

    def comb(self, x, y, z):
        n = self._n("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            self._in(n.inputs[i], v)
        return n.outputs[0]

    def white(self, x, y, z):
        n = self._n("ShaderNodeTexWhiteNoise")
        n.noise_dimensions = "3D"
        self.nt.links.new(self.comb(x, y, z), n.inputs["Vector"])
        return V(self, n.outputs["Value"])

    def noise(self, x, y, z, scale=1.0, detail=2.0, rough=0.5):
        n = self._n("ShaderNodeTexNoise")
        n.noise_dimensions = "3D"
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        self.nt.links.new(self.comb(x, y, z), n.inputs["Vector"])
        return V(self, n.outputs["Fac"])

    def value(self, v):
        n = self._n("ShaderNodeValue")
        n.outputs[0].default_value = v
        return V(self, n.outputs[0])

    def link_to(self, v, sock):
        self._in(sock, v)
