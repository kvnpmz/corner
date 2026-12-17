"""Generate the small test adapter from a copy of Cedar. No edits to either renderer."""
from pathlib import Path
import shutil
dst=Path('probe')
src=Path('fast/src')
for name in ('contact.glsl','model.py'):
    shutil.copyfile(src/name,dst/name)
def cut(s,start,end,repl):
    i=s.index(start)
    j=s.index(end,i)
    return s[:i]+repl+s[j:]
s=(src/'fx.py').read_text()
s=cut(s,'    st = steam(a, t, proj, info)','    # Diffusion','')
(dst/'fx.py').write_text(s)
s=(src/'render.py').read_text().split('def main():')[0]
s=s.replace('import paint\nimport scene','import stage')
s=cut(s,'def camera(t):','def project','')
s=s.replace('def build(w):','def build(w, environment, animate, camera, light):')
s=s.replace('ctx = gl.create_standalone_context(backend="egl")','ctx = stage.ctx')
s=cut(s,'    textures = {}','    shade = ctx.depth_texture', '''    textures = stage.textures
    cv.setNumThreads(int(os.environ.get("CEDAR_THREADS", "6")))
    still = Mesh()
    environment(still)
''')
s=cut(s,'    key = scene.key','    def matrix','')
s=cut(s,'    matrix(program, "lamp"','    program["map"]','')
s=s.replace('    program["key"] = tuple(key)\n','')
s=s.replace('info = scene.animate(dynamic, t)','''info = animate(dynamic, t)
        key,center=light(t)
        lamp,_=view(key,center,115,1,Z,.12,12.)
        matrix(program, "lamp", lamp)
        matrix(shadow, "mvp", lamp)
        program["key"] = tuple(key)''')
s=s.replace('        program["mug"] = tuple(info["cup"])\n','')
s=s.replace('near=0.08, far=80','near=0.03, far=240')
(dst/'backend.py').write_text(s)
# The set is outdoors. Use the production RGBA textures, drop booth-only accents and map
# starlight, tungsten bulbs and the wedding terrace to scene-relative lighting.
s=(src/'diffuse.glsl').read_text().replace('uniform vec3 mug;','')
s=s.replace('raw.rgb*color*2.','raw.rgb*color')
s=cut(s,'  res=alb*(pos.z','  vec3 l=key-pos;', '''  res=alb*(spec < -1.5 ? 1.28 : 1.);
 }else{
''')
s=cut(s,'  // Broad honey','  if(spec>1.)', '''  float height=smoothstep(.03,1.8,pos.y);
  ambient+=vec3(.154,.093,.038)*(.55+.45*height);
  ambient+=vec3(.049,.067,.108)*max(0.,-n.z);
  res=alb*(ambient+direct)+shine*spec;
''')
s=cut(s,' if(pos.z<-.74){','  rendered=', ''' float mist=1.-exp(-max(0.,dist-2.2)*.036);
 res=mix(res,vec3(.40,.378,.49),mist);
''')
(dst/'diffuse.glsl').write_text(s)
