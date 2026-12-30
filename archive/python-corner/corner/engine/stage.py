"""The first renderer, kept for the early films. New films draw with ensemble.studio.scene, the ready-made stage."""

from rig import *
import moderngl as gl
from functools import lru_cache
from math import pi, sin, cos, tan, radians
from PIL import ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

ctx = gl.create_standalone_context(backend="egl")
print(ctx.info["GL_RENDERER"])
vs = """#version 330
uniform mat4 vp; uniform float breeze; uniform int mode;
uniform vec3 offset; uniform float bend;
in vec3 p,n,c;
in vec2 uv;
out vec3 P,N,C;
out vec2 U;
void main(){float a=cos(bend),b=sin(bend); mat3 turn=mat3(a,0,b,0,1,0,-b,0,a); P=turn*(p+offset); if(mode==27)P.x+=.012*sin(breeze+P.z*3.+P.x)*uv.y;
 N=turn*n; C=c; U=uv; gl_Position=vp*vec4(P,1);}
"""
fs = """#version 330
in vec3 P,N,C;
in vec2 U;
out vec4 color;
uniform vec3 eye;
uniform sampler2D tex;
uniform int mode;
uniform mat4 sunVP;
uniform mat4 gardenVP;
uniform sampler2DShadow gardenMap;
uniform int casting;
uniform sampler2DShadow shadowmap;
uniform vec3 ambient;
uniform vec3 keycolor;
uniform float warmth;
uniform int interior;
uniform float phase;
uniform vec4 feet[40];
float visibility(vec3 p){
 vec3 uv=(sunVP*vec4(p,1)).xyz*.5+.5;
 if(max(abs(uv.x-.5),abs(uv.y-.5))>.49)return 1.;
 float s=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
 s+=texture(shadowmap,uv+vec3(float(i)*.0015,float(j)*.0015,-.00085));
 return s/9.;
}
uniform float light;
uniform vec3 key;
void main(){
 if(casting==1){color=vec4(1);return;}
 vec4 texel=texture(tex,U);
 if(texel.a<0.42) discard;
 vec3 base=texel.rgb*C;
 vec3 norm=normalize(N),V=normalize(eye-P);
 vec3 L=normalize(key);
 float sun=max(dot(norm,L),0.);
 float sky=.5+.5*norm.y;
 float back=max(0.,dot(norm,normalize(vec3(1,.45,-.55))));
 float dist=length(P-eye);
 vec3 lit=ambient+vec3(.255,.228,.195)*sky+keycolor*sun+vec3(.23,.193,.146)*back;
 if(mode==1){
   base=clamp((base-.42)*1.14+.42,0.,1.);
   lit+=vec3(.079,.064,.049)+vec3(.039,.036,.031)*pow(max(dot(norm,normalize(V+L)),0.),13.);
 }
 if(mode==2)lit=vec3(1.005);
 if(mode==3){
   lit+=vec3(.159,.119,.09)*pow(max(0.,dot(norm,normalize(V+L))),9.);
 }
 if(mode==4)lit*=.82;
 if(mode==5 || mode==27){
   lit+=vec3(.35,.23,.15)*sun;
   lit*=.73+.27*smoothstep(.0,2.,P.y);
 }
 if(mode==6)lit=vec3(1.);
 if(mode==10)lit=vec3(1.1,.99,.9);
 if(mode==11)lit*=vec3(.96,.91,.88);
 if(mode==12)lit=vec3(1);
 if(mode==13)lit+=vec3(.32,.24,.16);
 if(mode==14)lit=vec3(.78,.75,.68);
 if(mode==15)lit=vec3(.1);
 if(mode==16)lit=vec3(.64,.61,.6);
 if(mode==17)lit=vec3(.87,.82,.8);
 if(mode==18)lit=vec3(.62,.59,.525)+vec3(.13,.11,.08)*sky;
 if(mode==20)lit=vec3(.42,.388,.358)+vec3(.37,.352,.321)*sky+vec3(.115,.085,.049)*sun;
 if(mode==21){
   lit*=vec3(.84,.82,.8);
   lit+=vec3(.35,.31,.27)*pow(max(dot(norm,normalize(V+L)),0.),27.);
 }
 if(mode==22){
  float a=dot(norm,V)*dot(norm,V);
  lit=vec3(.6,.602,.627)+vec3(.25,.22,.17)*cos(18.*norm.y+1.1)+vec3(.28,.28,.22)*pow(1.-a,3.);
 }
 if(mode==23){
  lit*=.87+.13*cos(17.*U.x);
  lit+=vec3(.29,.213,.14)*pow(max(0.,dot(norm,normalize(V+L))),15.);
 }
 if(mode==26)lit=vec3(.87,.89,.935)+.29*sun;
 if(mode==24)lit=vec3(.92,.91,.87);
 if(mode==25)lit+=vec3(.18,.14,.096)*pow(max(0.,dot(norm,normalize(V+L))),12.);

 if(mode==19)lit=vec3(.38,.34,.312)+vec3(.468,.422,.386)*sky;
 if(mode==7){
   lit+=vec3(.5,.44,.39)*pow(max(0.,dot(norm,normalize(V+L))),16.)+.22*pow(1.-abs(dot(V,norm)),2.);
 }
 if(mode==8){
  color=vec4(mix(vec3(1,.81,.62),vec3(.18,.56,.9),smoothstep(-.08,.48,-V.y)),1);
  return;
 }
 if(mode==9)lit*=.6+.4*sky;
 if(mode<=4 || mode==9 || mode==21 || mode==25 || mode==23){
   float vis=visibility(P+norm*.0011);
   float amt=mode==2?.13:mode==1?.207:.39;
   lit*=(1.-amt*(1.-vis));
   lit+=vec3(.125,.105,.088)*pow(max(dot(norm,normalize(vec3(1,.45,-.75))),0.),2.);
   lit+=vec3(.085,.047,.014)*sun*warmth;
 }
 if(mode==5 || mode==11){
  float d=sin(P.x*2.8+P.z*1.6+P.y*.7);
  lit*=.91+.09*d;
 }
 if(mode==11)lit+=vec3(.068,.042,.026);
 if(mode==3){
   float rim=1.-max(0.,dot(norm,V));
   lit+=vec3(.083,.050,.039)*pow(rim,2.);
 }
 if (mode!=6 && mode!=2 && mode!=10 && light>.5){
   if(interior==1 && dist<2.25) {
     float canopy=smoothstep(5.1,7.83,phase);
     float bounce=smoothstep(-.21,.41,P.x);
     float sill=smoothstep(.52,.92,P.y-.092*P.x);
     lit*=mix(vec3(.63,.61,.63),vec3(.985,1.,1.02),sill);
     lit+=vec3(.109,.064,.035)*sill*bounce*max(0.,-norm.x);
     if(mode==1){
       lit*=1.-.135*(1.-bounce);
       lit+=bounce*(vec3(.136,.121,.105)+vec3(.075,.072,.085)*canopy);
     }
     if(mode==3)lit+=vec3(.09,.067,.049)*sky;
     // alternating pool of light from the side windows
     float crossbar=P.z+P.x*.41+P.y*.33+phase;
     float shade=smoothstep(-.65,.29,sin(crossbar*.82)+.36*cos(crossbar*2.21));
     float window=smoothstep(.72,.95,P.y+.12*P.x);
     lit*=vec3(.903,.94,.964)+vec3(.139,.112,.086)*shade;
     lit+=window*shade*vec3(.19,.144,.089)*pow(abs(norm.x),1.3);
   }
   if(interior==2) {
     float beam=P.y+.42*P.z-.64*P.x;
     float jamb=smoothstep(.12,.19,abs(fract(beam*.724)-.5));
     float attenuation=smoothstep(.41,1.51,abs(P.x)-.24*P.z);
     lit*=1.-.27*attenuation;
     lit+=vec3(.43,.38,.25)*attenuation*jamb;
     lit+=vec3(.17,.215,.26)*pow(max(dot(norm,normalize(vec3(.97,.34,-.32))),0.),3.);
     if(mode==7)lit*=.77;
   }
   if(interior==3){
     lit*=.87+.13*smoothstep(.058,.164,abs(fract(4.8*(P.x+.53*P.z-.15*P.y))-.5));
   }
 }
 vec3 col=base*mix(vec3(1),lit,light);
 if(light>.5 && (mode==24 || mode==25 || mode==26)){
   for(int j=0;j<40;j++){
    vec4 a=feet[j];if(a.w<.001)break;
    vec3 d=(P-a.xyz)/max(.001,a.w);
    d.y*=2.;
    col*=1.-.41*(1.-smoothstep(.27,1.32,dot(d,d)));
   }
 }
 if(light>.5){
   if(mode==26 || mode==5 || mode==11){
    vec3 q=(gardenVP*vec4(P,1)).xyz*.5+.5;
    if(max(abs(q.x-.5),abs(q.y-.5))<.49){
     float litArea=0.;
     for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
        litArea+=texture(gardenMap,q+vec3(.00058*i,.00058*j,-.00099));
     col*=mix(vec3(.643,.69,.777),vec3(1.092,1.046,1.01),litArea/9.);
    }
   }
   vec2 garden=P.xz-P.y*vec2(.77,.57);
   float fringe=sin(garden.x*9.+garden.y*5.)*.23+cos(garden.x*4.-garden.y*8.)*.32+cos(garden.y*15.+garden.x*10.)*.21+sin(garden.x*25.+garden.y*32.)*.17;
   float shade=smoothstep(.22,.52,fringe+.42*smoothstep(1.2,4.1,abs(garden.x)));
   if(mode==26 || mode==5 || mode==11)
    col*=mix(vec3(1.046,1.02,.975),vec3(.627,.68,.765),shade);
   if(mode==1 || mode==3 || mode==0 || mode==23){
    col+=base*vec3(.192,.178,.167)*max(0.,-norm.z);
    if(mode==1){
     float fill=1.-smoothstep(.19,.74,dot(base,vec3(.32,.55,.13)));
     col+=base*vec3(.198,.206,.244)*fill + vec3(.032,.028,.026)*fill;
    }
    if(mode==3)col+=base*.12;
    col+=base*vec3(.198,.14,.09)*pow(1.-abs(dot(V,norm)),3.);
   }
   col *= 1.-.15*smoothstep(1.6,4.6,dist);
   col = mix(col,vec3(dot(col,vec3(.28,.58,.14))),.058);
   col = min(col, vec3(.86) + .14*(1.-exp(-max(col-.86,vec3(0.))*6.)));
 }
 col=mix(col,vec3(.956,.824,.681),1.-exp(-.026*max(0.,dist-2.2)));
 color=vec4(col,1);
}"""
pr = ctx.program(vertex_shader=vs, fragment_shader=fs)


def tex(im):
    im = im.convert("RGBA")
    t = ctx.texture(im.size, 4, im.tobytes())
    t.build_mipmaps()
    t.anisotropy = 4
    return t


textures = {"": tex(Image.new("RGB", (2, 2), "white"))}


def register(name, im):
    textures[name] = tex(im)


def gen():
    rng = np.random.default_rng(571)
    v, u = np.mgrid[0:512, 0:512] / 512
    for w in "MGD":
        hair = np.zeros_like(u)
        for freq, amp in [(8, 0.135), (36, 0.107), (119, 0.10), (212, 0.078)]:
            x = u + 0.019 * np.sin(v * 3.7 + u * 5) + 0.001 * np.sin(v * 26 + u * 46)
            hair += amp * np.interp(x * freq, np.arange(-freq, 2 * freq), rng.normal(size=3 * freq))
        h = 1 + hair + 0.135 * np.cos(12 * v + 4 * u) + rng.normal(0, 0.043, u.shape)
        h *= 1 - 0.27 * np.exp(-(((v - 0.961) / 0.079) ** 2)) - 0.067 * np.cos(v * 21 + u * 4)
        h += 0.035 * np.sin(2 * pi * 201 * (u + 0.002 * np.sin(15 * v + u * 7)))
        xx = u + 0.025 * np.sin(3.5 * v + 4 * u) + 0.015 * np.sin(19 * u + 6 * v)
        h += 0.053 * np.sin(2 * pi * (xx * 92 + 0.15 * np.cos(v * 13 + 84 * u))) + 0.07 * rng.normal(
            size=xx.shape
        )
        if w == "M":
            h = (
                1
                + 0.91 * hair
                + 0.21 * gaussian_filter(rng.normal(size=u.shape), [7, 0.7]) * 3
                + 0.082 * np.cos(24 * v + 4 * u)
                + 0.162 * np.sin(590 * u + 22 * v + np.sin(78 * u))
            )
        if w != "D":
            h *= 1 - 0.15 * v**2 + 0.08 * np.sin(18 * v + xx * 26)
        col = dict(M=[67, 45, 32], D=[49, 28, 27], G=[160, 119, 73])[w]
        im = Image.fromarray(np.clip(h[:, :, None] * col, 0, 255).astype("uint8"))
        if w == "M":
            from locks import sable

            im = sable()
        register(w + "hair", im)
    for name in ["twill", "seat", "tee", "hide", "road"]:
        a = rng.normal(size=u.shape)
        t = 0.9 + 0.05 * a + 0.035 * np.cos(1150 * (u + v)) + 0.02 * np.cos(1450 * (u - v))
        if name == "tee":
            t += (
                0.065 * np.cos(49 * v + np.cos(u * 14) * 4)
                + 0.024 * np.sin(80 * v + u * 26)
                + 0.026 * np.cos(v * 105 + u * 5)
            )
        if name == "seat":
            x = (u * 9) % 1
            t += (
                0.035 * np.cos(1507 * v)
                + 0.03 * np.sin(701 * u)
                - 0.2 * np.exp(-(((x - 0.5) / 0.032) ** 2))
                + 0.05 * np.cos(2 * pi * x)
            )
        if name == "hide":
            t = 0.84 + 0.045 * gaussian_filter(a, 1.2) + 0.056 * np.sin(v * 6)
        if name == "road":
            t = 0.74 + 0.16 * a + 0.09 * gaussian_filter(a, 3) * 9
        register(name, Image.fromarray((np.clip(t, 0, 1) * 255).astype("uint8")))
    for w in "MG":
        im = Image.new("RGBA", (768, 384))
        d = ImageDraw.Draw(im)
        font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf", 118)
        d.multiline_text(
            (384, 191),
            "NO PLANS\nTODAY",
            font=font,
            anchor="mm",
            align="center",
            spacing=14,
            fill="#fff4dc" if w == "M" else "#2c2230",
        )
        register(w + "print", im)


gen()


@lru_cache(None)
def indices(h, w):
    i = np.arange(w * h).reshape(h, w)[:-1, :-1].ravel()
    return (i[:, None] + [0, w, 1, 1, w, w + 1]).astype("i").ravel()


def pack(p, n, u, c):
    out = np.empty((len(p), 11), "f")
    out[:, :3] = p
    out[:, 3:6] = n
    out[:, 6:8] = u
    out[:, 8:] = c
    return out


class Batch:
    def __init__(s):
        s.parts = {}
        s.gpu = []

    def add(s, p, n, uv, f, c=(1, 1, 1), t="", m=0):
        l = s.parts.setdefault((t, m), [[], [], 0])
        l[0].append(pack(p, n, uv, c))
        l[1].append(np.asarray(f, "i").ravel() + l[2])
        l[2] += len(p)

    def grid(s, q, c, t="", m=0, n=None, uv=None, flip=False):
        h, w, _ = q.shape
        if n is None:
            a = np.gradient(q, axis=1)
            b = np.gradient(q, axis=0)
            n = unit(np.cross(a, b))
            if flip:
                n = -n
        if uv is None:
            uv = np.stack(np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)), axis=-1)
        s.add(q.reshape(-1, 3), n.reshape(-1, 3), uv.reshape(-1, 2), indices(h, w), A(c).reshape(-1, 3), t, m)

    def bake(s):
        for (t, m), (v, f, count) in s.parts.items():
            vbo = ctx.buffer(np.concatenate(v))
            ibo = ctx.buffer(np.concatenate(f))
            vao = ctx.vertex_array(pr, [(vbo, "3f 3f 2f 3f", "p", "n", "uv", "c")], ibo)
            s.gpu.append((t, m, vao, vbo, ibo))
        s.parts = {}

    def draw(s, offset=(0, 0, 0)):
        pr["offset"].value = offset
        if s.parts:
            s.bake()
        for t, m, vao, vb, ib in s.gpu:
            textures[t].use()
            pr["mode"].value = m
            vao.render()

    def release(s):
        for t, m, vao, vb, ib in s.gpu:
            vao.release()
            vb.release()
            ib.release()


def tube(b, points, r, c, t="", m=0, res=10, axis=None):
    p = A(points)
    l = len(p)
    T = unit(np.gradient(p, axis=0))
    if axis is None:
        axis = np.eye(3)[np.argmin(abs(T).max(0))]
    x = unit(np.cross(T, axis))
    y = np.cross(T, x)
    a = np.linspace(0, 2 * pi, res + 1)[None, :, None]
    dr = x[:, None] * np.cos(a) + y[:, None] * np.sin(a)
    q = p[:, None] + dr * A(r).reshape(-1, 1, 1)
    b.grid(q, c, t, m, n=dr)


def ball(b, p, r, c, t="", m=0, res=10, R=np.eye(3)):
    a, v = np.meshgrid(np.linspace(0, 2 * pi, res + 1), np.linspace(-pi / 2, pi / 2, res // 2 + 1))
    n = np.stack([np.cos(a) * np.cos(v), np.sin(v), np.sin(a) * np.cos(v)], -1)
    b.grid((n * r) @ R.T + p, c, t, m, n=unit(n / r) @ R.T)


def box(b, p, r, c, t="", m=0, R=np.eye(3), scale=1):
    for i in range(3):
        for d in [-1, 1]:
            q = np.roll(A([[[-1, -1, d], [1, -1, d]], [[-1, 1, d], [1, 1, d]]]), i, axis=2)
            n = np.zeros_like(q)
            n[:, :, (i + 2) % 3] = d
            b.grid((q * r) @ R.T + p, c, t, m, n=n @ R.T, uv=A([[[0, 0], [1, 0]], [[0, 1], [1, 1]]]) * scale)


def camera(pos, target, fov, asp=0.5625):
    z = unit(A(pos) - target)
    x = unit(np.cross([0, 1, 0], z))
    y = np.cross(z, x)
    view = mat(r=A([x, y, z])) @ mat(-A(pos))
    h = 1 / tan(radians(fov / 2))
    vp = A([[h / asp, 0, 0, 0], [0, h, 0, 0], [0, 0, -1.00025, -0.060008], [0, 0, -1, 0]]) @ view
    pr["vp"].write(vp.T.astype("f").tobytes())
    pr["eye"].value = pos
    pr["light"].value = float(os.getenv("LIGHT", "1"))
    pr["key"].value = direction
    pr["ambient"].value = ambient
    pr["keycolor"].value = keycolor
    pr["warmth"].value = warmth


class Screen:
    def __init__(s, w, h, aa=0):
        s.sz = (w, h)
        s.out = ctx.simple_framebuffer(s.sz)
        s.fb = ctx.simple_framebuffer(s.sz, samples=aa) if aa else s.out

    def start(s):
        s.fb.use()
        ctx.enable(gl.DEPTH_TEST)
        s.fb.clear(0.68, 0.81, 0.91, 1)

    def read(s):
        if s.fb != s.out:
            ctx.copy_framebuffer(s.out, s.fb)
        return Image.frombytes("RGB", s.sz, s.out.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM)


direction = (-0.75, 0.77, 0.65)
ambient = (0.46, 0.475, 0.515)
keycolor = (0.485, 0.443, 0.37)
warmth = 0.0


class Shadow:
    def __init__(s):
        s.tex = ctx.depth_texture((1536, 1536))
        s.tex.repeat_x = False
        s.tex.repeat_y = False
        s.fb = ctx.framebuffer(depth_attachment=s.tex)
        pr["shadowmap"].value = 1

    def cast(s, b, at):
        z = unit(A(direction))
        x = unit(np.cross([0, 1, 0], z))
        y = np.cross(z, x)
        vp = np.diag([1.16, 1.16, -0.48, 1]) @ mat(r=A([x, y, z])) @ mat(-A(at))
        s.fb.use()
        s.fb.clear()
        for k in ["vp", "sunVP"]:
            pr[k].write(vp.T.astype("f").tobytes())
        pr["casting"].value = 1
        for batch in b if isinstance(b, list) else [b]:
            if isinstance(batch, tuple):
                batch[0].draw(batch[1])
            else:
                batch.draw()
        pr["casting"].value = 0
        s.tex.use(1)


shadow = Shadow()


class TerraceLight:
    """Sun projection for paving and architecture, apart from close facial shadows."""

    def __init__(self):
        self.depth = ctx.depth_texture((2048, 2048))
        self.depth.repeat_x = False
        self.depth.repeat_y = False
        self.fb = ctx.framebuffer(depth_attachment=self.depth)
        pr["gardenMap"].value = 2
        pr["gardenVP"].write(mat([4.0, 0, 0], np.zeros((3, 3))).astype("f").tobytes())
        self.depth.use(2)

    def cast(self, batches):
        z = unit(A(direction))
        x = unit(np.cross([0, 1, 0], z))
        vp = np.diag([0.076, 0.086, -0.049, 1]) @ mat(r=A([x, np.cross(z, x), z])) @ mat(-A([0, 1, 4]))
        self.fb.use()
        self.fb.clear()
        for name in ("gardenVP", "vp"):
            pr[name].write(vp.T.astype("f").tobytes())
        pr["casting"].value = 1
        for b in batches:
            if isinstance(b, tuple):
                b[0].draw(b[1])
            else:
                b.draw()
        pr["casting"].value = 0
        self.depth.use(2)


terrace = TerraceLight()


class Focus:
    """Resolve only the background layers. Keep the depth buffer for the actors."""

    def __init__(self, screen):
        self.screen = screen
        self.color = ctx.texture(screen.sz, 3)
        self.color.repeat_x = False
        self.color.repeat_y = False
        self.buf = ctx.framebuffer([self.color])
        self.program = ctx.program(
            vertex_shader="""#version 330
        out vec2 uv;
        void main(){
          uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
          gl_Position=vec4(uv*2.-1.,0.,1.);
        }""",
            fragment_shader="""#version 330
        uniform sampler2D pic;
        uniform float radius;
        in vec2 uv;
        out vec4 color;
        void main(){
         vec3 c=texture(pic,uv).rgb;
         for(int i=0;i<12;i++){
           float a=float(i)*2.39996;
           vec2 p=vec2(cos(a),sin(a)*.5625)*radius*sqrt(float(i+1)/12.);
           vec3 sampleCol=texture(pic,uv+p).rgb;
           c+=sampleCol*(1.+.135*smoothstep(.76,1.,sampleCol.r));
         }
         color=vec4(c/13.*(1.-.26*dot(uv-.5,uv-.5)),1.);
        }""",
        )
        self.vao = ctx.vertex_array(self.program, [])

    def soften(self, r):
        ctx.copy_framebuffer(self.buf, self.screen.fb)
        self.screen.fb.use()
        ctx.disable(gl.DEPTH_TEST)
        self.program["radius"].value = r
        self.color.use()
        self.vao.render(vertices=3)
        ctx.enable(gl.DEPTH_TEST)
