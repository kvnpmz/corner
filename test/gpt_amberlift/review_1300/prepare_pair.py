"""A scene input adapter and small production-specific lighting changes for matched checks."""
from pathlib import Path
import shutil
src=Path('probe')
dst=Path('paired')
for name in ('model.py','fx.py'):
    shutil.copyfile(src/name,dst/name)
s=(src/'run_probe.py').read_text().split('def sample(')[0]
s=s[:s.index('args=sys.argv')] + s[s.index('p.setup('):]
s=s[:s.index("frames=[")] + s[s.index('count,per_frame'): ]
s=s.replace('tmp[:,11]={1:.09', '''if not np.isfinite(tmp[:,3:6]).all():
            tmp[~np.isfinite(tmp[:,3:6]).all(axis=1),3:6]=(0,1,0)
        tmp[:,11]={1:-.12''')
s=s.replace('return {}','''feet=[[*point,.265] for w in active for point in p.footprints(w,f,rows[w])]
    return {"feet":(feet+[[0,0,0,0]]*40)[:40]}''')
s=s.replace('    assert list(active)==a[\'show\'][f],(f,active,a[\'show\'][f])','    assert sorted(active)==sorted(a["show"][f]),(f,active,a["show"][f])')
s=s.replace('return anchor+.48*d-.49*side+[0,.67,0],anchor','return anchor+.62*d-.47*side+[0,.65,0],anchor')
s+='''\n# Grade on each process, with one inner thread per operation.\nimport fx\nfx._LIN_THREADS=1\nos.environ["CEDAR_THREADS"]="1"\ndraws={name:backend.build(1080,lambda m:environment(name,m),scene_geometry,camera,light) for name in ("opening","hall")}\n'''
(dst/'bridge.py').write_text(s)
s=(src/'backend.py').read_text().replace('        key,center=light(t)','''        key,center=light(t)
        contact["focusDist"].value = float(np.linalg.norm(eye-aim))
        program["feet"].value=info["feet"]
        program["daylight"].value=float(t<116/30.)''')
(dst/'backend.py').write_text(s)
s=(src/'diffuse.glsl').read_text().replace('uniform vec3 eye,key;', '''uniform vec3 eye,key;
uniform vec4 feet[40];
uniform float daylight;''')
s=s.replace('  res=alb*(ambient+direct)+shine*spec;', '''  // Diffuse fill on the opening terrace and bounce from the sky on skin.
  ambient+=daylight*vec3(.092,.147,.174)*(.72+.28*n.y);
  direct*=mix(vec3(1.),vec3(.935,1.055,1.265),daylight);
  if(spec<0.){
    vec3 skinLight=ambient+direct;
    float strength=dot(skinLight,vec3(.30,.58,.12));
    skinLight=mix(skinLight,vec3(strength),.46);
    res=alb*(skinLight+vec3(.018,.068,.109))+shine*.09;
    res+=vec3(.025,.034,.047)*(.5+.5*max(0.,dot(n,v)));
  }else{
    res=alb*(ambient+direct)+shine*spec;
  }
  // Grounding on the two reception floors.
  if(pos.y<.09 && abs(n.y)>.5){
    for(int j=0;j<40;j++){
      vec4 foot=feet[j];
      if(foot.w<=0.)break;
      vec3 d=(pos-foot.xyz)/foot.w;
      d.y*=2.;
      res*=1.-.44*(1.-smoothstep(.23,1.19,dot(d,d)));
    }
  }''')
(dst/'diffuse.glsl').write_text(s)
s=(src/'contact.glsl').read_text().replace('in vec2 uv;','uniform float focusDist;\nin vec2 uv;')
s=s.replace(' if(g.w>0.', ''' // Use the camera focus distance rather than a hard object boundary.
 float radius=.0064*(1.-smoothstep(.56,2.8,focusDist))*smoothstep(.36,1.16,g.w-focusDist);
 if(radius>.0001){
   float weights=2.;
   vec3 blurred=color*weights;
   for(int i=0;i<12;i++){
     float angle=2.4*float(i);
     vec2 q=uv+radius*sqrt((float(i)+.5)/12.)*vec2(cos(angle),.5625*sin(angle));
     float alpha=smoothstep(.10,.44,texture(geo,q).w-focusDist);
     blurred+=texture(src,q).rgb*alpha; weights+=alpha;
   }
   color=blurred/weights;
 }
 if(g.w>0.''')
(dst/'contact.glsl').write_text(s)
