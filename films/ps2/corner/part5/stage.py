from rig import *
import moderngl as gl
from functools import lru_cache
from math import pi,sin,cos,tan,radians
from PIL import ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
ctx=gl.create_standalone_context(backend='egl')
print(ctx.info['GL_RENDERER'])
vs='''#version 330
uniform mat4 vp;
uniform vec3 offset;
in vec3 p,n,c;
in vec2 uv;
out vec3 P,N,C;
out vec2 U;
void main(){P=p+offset; N=n; C=c; U=uv; gl_Position=vp*vec4(P,1);}
'''
fs='''#version 330
in vec3 P,N,C;
in vec2 U;
out vec4 color;
uniform vec3 eye;
uniform sampler2D tex;
uniform int mode;
uniform mat4 sunVP;
uniform int casting;
uniform sampler2DShadow shadowmap;
uniform float glint;
float visibility(vec3 p){
 vec3 uv=(sunVP*vec4(p,1)).xyz*.5+.5;
 if(max(abs(uv.x-.5),abs(uv.y-.5))>.49)return 1.;
 float s=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
 s+=texture(shadowmap,uv+vec3(float(i)*.0015,float(j)*.0015,-.00085));
 return s/9.;
}
uniform float light;
uniform float drive;
void main(){
 if(casting==1){color=vec4(1);return;}
 vec4 texel=texture(tex,U);
 if(texel.a<0.42) discard;
 vec3 base=texel.rgb*C;
 vec3 norm=normalize(N),V=normalize(eye-P);
 vec3 L=normalize(vec3(-.81,.60,.54));
 float sun=max(dot(norm,L),0.);
 float sky=.5+.5*norm.y;
 float back=max(0.,dot(norm,normalize(vec3(1,.45,-.55))));
 float dist=length(P-eye);
 vec3 lit=vec3(.49,.475,.50)+vec3(.24,.23,.22)*sky+vec3(.48,.419,.31)*sun+vec3(.23,.18,.14)*back;
 if(mode==1){
   base=clamp((base-.42)*1.14+.42,0.,1.);
   lit+=vec3(.065,.062,.055);
 }
 if(mode==2)lit=vec3(1.005);
 if(mode==3){
   lit+=vec3(.19,.135,.095)*pow(max(0.,dot(norm,normalize(V+L))),9.);
 }
 if(mode==4)lit*=.82;
 if(mode==5){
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
 if(mode==7){
   lit+=vec3(.9,.84,.75)*pow(max(0.,dot(norm,normalize(V+L))),16.)+.46*pow(1.-abs(dot(V,norm)),2.);
 }
 if(mode==8){
  color=vec4(mix(vec3(1,.81,.62),vec3(.18,.56,.9),smoothstep(-.08,.48,-V.y)),1);
  return;
 }
 if(mode==9)lit*=.6+.4*sky;
 if(mode<=4 || mode==9){
   float vis=visibility(P+norm*.0011);
   float amt=mode==2?.13:mode==1?.13:.30;
   lit*=(1.-amt*(1.-vis));
   lit+=vec3(.24,.145,.043)*pow(max(dot(norm,normalize(vec3(1,.45,-.75))),0.),2.);
   lit+=vec3(.16,.094,.02)*sun*glint;
 }
 if(mode==5 || mode==11){
  float d=sin(P.x*2.8+P.z*1.6+P.y*.7);
  lit*=.91+.09*d;
 }
 if(mode<5 && drive>0.)lit*=1.-.15*drive*(.5+.5*cos(5.*P.z+2.*P.x+drive*9.));
 if(P.x<-.58 && mode<5 && mode!=2 && mode!=4){
   lit+=vec3(.129,.12,.096)*max(0.,dot(norm,normalize(vec3(.81,.33,-.46))));
   lit+=vec3(.041,.042,.052);
 }
 if(mode==11)lit+=vec3(.068,.042,.026);
 if(mode==3){
   float rim=1.-max(0.,dot(norm,V));
   lit+=vec3(.083,.050,.039)*pow(rim,2.);
 }
 vec3 col=base*mix(vec3(1),lit,light);
 col=mix(col,vec3(.88,.75,.655),1.-exp(-.012*max(0.,dist-3.)));
 color=vec4(col,1);
}'''
pr=ctx.program(vertex_shader=vs,fragment_shader=fs)
def tex(im):
 im=im.convert('RGBA');t=ctx.texture(im.size,4,im.tobytes());t.build_mipmaps();t.anisotropy=4;return t
textures={'':tex(Image.new('RGB',(2,2),'white'))}
def register(name,im):
 textures[name]=tex(im)
def gen():
 rng=np.random.default_rng(571)
 v,u=np.mgrid[0:512,0:512]/512
 for w in 'MGD':
  hair=np.zeros_like(u)
  for freq,amp in [(8,.135),(36,.107),(119,.10),(212,.078)]:
   x=u+.019*np.sin(v*3.7+u*5)+.001*np.sin(v*26+u*46)
   hair+=amp*np.interp(x*freq,np.arange(-freq,2*freq),rng.normal(size=3*freq))
  h=1+hair+.135*np.cos(12*v+4*u)+rng.normal(0,.043,u.shape)
  h*=1-.27*np.exp(-((v-.961)/.079)**2)-.067*np.cos(v*21+u*4)
  h+=.035*np.sin(2*pi*201*(u+.002*np.sin(15*v+u*7)))
  xx=u+.025*np.sin(3.5*v+4*u)+.015*np.sin(19*u+6*v)
  h+=.053*np.sin(2*pi*(xx*92+.15*np.cos(v*13+84*u)))+.07*rng.normal(size=xx.shape)
  if w!='D':h*=1-.15*v**2+.08*np.sin(18*v+xx*26)
  col=dict(M=[65,38,26],D=[49,28,27],G=[160,119,73])[w]
  im=Image.fromarray(np.clip(h[:,:,None]*col,0,255).astype('uint8'))
  register(w+'hair',im);im.save('media/cast_part5/'+w+'hair.png')
 for name in ['twill','seat','tee','hide','road']:
  a=rng.normal(size=u.shape)
  t=.9+.05*a+.035*np.cos(1150*(u+v))+.02*np.cos(1450*(u-v))
  if name=='tee':t+=.065*np.cos(49*v+np.cos(u*14)*4)+.024*np.sin(80*v+u*26)+.026*np.cos(v*105+u*5)
  if name=='seat':
   x=(u*9)%1
   t+=.035*np.cos(1507*v)+.03*np.sin(701*u)-.2*np.exp(-((x-.5)/.032)**2)+.05*np.cos(2*pi*x)
  if name=='hide':t=.84+.045*gaussian_filter(a,1.2)+.056*np.sin(v*6)
  if name=='road':t=.74+.16*a+.09*gaussian_filter(a,3)*9
  register(name,Image.fromarray((np.clip(t,0,1)*255).astype('uint8')))
 for w in 'MG':
  im=Image.new('RGBA',(768,384));d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf',118)
  d.multiline_text((384,191),'NO PLANS\nTODAY',font=font,anchor='mm',align='center',spacing=14,fill='#fff4dc' if w=='M' else '#2c2230')
  register(w+'print',im)
gen()
@lru_cache(None)
def indices(h,w):
 i=np.arange(w*h).reshape(h,w)[:-1,:-1].ravel()
 return (i[:,None]+[0,w,1,1,w,w+1]).astype('i').ravel()
def pack(p,n,u,c):
 out=np.empty((len(p),11),'f')
 out[:,:3]=p;out[:,3:6]=n;out[:,6:8]=u;out[:,8:]=c
 return out
class Batch:
 def __init__(s):s.parts={};s.gpu=[]
 def add(s,p,n,uv,f,c=(1,1,1),t='',m=0):
  l=s.parts.setdefault((t,m),[[],[],0])
  l[0].append(pack(p,n,uv,c));l[1].append(np.asarray(f,'i').ravel()+l[2]);l[2]+=len(p)
 def grid(s,q,c,t='',m=0,n=None,uv=None,flip=False):
  h,w,_=q.shape
  if n is None:
   a=np.gradient(q,axis=1);b=np.gradient(q,axis=0);n=unit(np.cross(a,b))
   if flip:n=-n
  if uv is None:uv=np.stack(np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h)),axis=-1)
  s.add(q.reshape(-1,3),n.reshape(-1,3),uv.reshape(-1,2),indices(h,w),A(c).reshape(-1,3),t,m)
 def bake(s):
  for (t,m),(v,f,count) in s.parts.items():
   vbo=ctx.buffer(np.concatenate(v));ibo=ctx.buffer(np.concatenate(f))
   vao=ctx.vertex_array(pr,[(vbo,'3f 3f 2f 3f','p','n','uv','c')],ibo)
   s.gpu.append((t,m,vao,vbo,ibo))
  s.parts={}
 def draw(s,offset=(0,0,0)):
  pr['offset'].value=offset
  if s.parts:s.bake()
  for t,m,vao,vb,ib in s.gpu:
   textures[t].use();pr['mode'].value=m;vao.render()
 def release(s):
  for t,m,vao,vb,ib in s.gpu:vao.release();vb.release();ib.release()
def tube(b,points,r,c,t='',m=0,res=10,axis=None):
 p=A(points);l=len(p);T=unit(np.gradient(p,axis=0))
 if axis is None:axis=np.eye(3)[np.argmin(abs(T).max(0))]
 x=unit(np.cross(T,axis));y=np.cross(T,x)
 a=np.linspace(0,2*pi,res+1)[None,:,None]
 dr=x[:,None]*np.cos(a)+y[:,None]*np.sin(a)
 q=p[:,None]+dr*A(r).reshape(-1,1,1)
 b.grid(q,c,t,m,n=dr)
def ball(b,p,r,c,t='',m=0,res=10,R=np.eye(3)):
 a,v=np.meshgrid(np.linspace(0,2*pi,res+1),np.linspace(-pi/2,pi/2,res//2+1))
 n=np.stack([np.cos(a)*np.cos(v),np.sin(v),np.sin(a)*np.cos(v)],-1)
 b.grid((n*r)@R.T+p,c,t,m,n=unit(n/r)@R.T)
def box(b,p,r,c,t='',m=0,R=np.eye(3),scale=1):
 for i in range(3):
  for d in [-1,1]:
   q=np.roll(A([[[-1,-1,d],[1,-1,d]],[[-1,1,d],[1,1,d]]]),i,axis=2)
   n=np.zeros_like(q);n[:,:,(i+2)%3]=d
   b.grid((q*r)@R.T+p,c,t,m,n=n@R.T,uv=A([[[0,0],[1,0]],[[0,1],[1,1]]])*scale)
def camera(pos,target,fov,asp=.5625):
 z=unit(A(pos)-target);x=unit(np.cross([0,1,0],z));y=np.cross(z,x)
 view=mat(r=A([x,y,z]))@mat(-A(pos));h=1/tan(radians(fov/2))
 vp=A([[h/asp,0,0,0],[0,h,0,0],[0,0,-1.00025,-.060008],[0,0,-1,0]])@view
 pr['vp'].write(vp.T.astype('f').tobytes());pr['eye'].value=pos
 pr['light'].value=float(os.getenv('LIGHT','1'));pr['drive'].value=0
class Screen:
 def __init__(s,w,h,aa=0):
  s.sz=(w,h);s.out=ctx.simple_framebuffer(s.sz);s.fb=ctx.simple_framebuffer(s.sz,samples=aa) if aa else s.out
 def start(s):
  s.fb.use();ctx.enable(gl.DEPTH_TEST);s.fb.clear(.68,.81,.91,1)
 def read(s):
  if s.fb!=s.out:ctx.copy_framebuffer(s.out,s.fb)
  return Image.frombytes('RGB',s.sz,s.out.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
class Shadow:
 def __init__(s):
  s.tex=ctx.depth_texture((1536,1536));s.tex.repeat_x=False;s.tex.repeat_y=False
  s.fb=ctx.framebuffer(depth_attachment=s.tex)
  pr['shadowmap'].value=1
 def cast(s,b,at):
  z=unit(A([-.81,.6,.54]));x=unit(np.cross([0,1,0],z));y=np.cross(z,x)
  vp=np.diag([1.16,1.16,-.48,1])@mat(r=A([x,y,z]))@mat(-A(at))
  s.fb.use();s.fb.clear()
  for k in ['vp','sunVP']:pr[k].write(vp.T.astype('f').tobytes())
  pr['casting'].value=1
  b.draw()
  pr['casting'].value=0
  s.tex.use(1)
shadow=Shadow()
