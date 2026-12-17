from model import *
import moderngl as gl,cv2 as cv,time,sys,subprocess
import paint,scene
GL=Path(__file__).parent
def view(eye,aim,fovy,ratio,up=Y,near=.08,far=80):
 z=norm(eye-aim);x=norm(np.cross(up,z));y=np.cross(z,x)
 m=np.eye(4);m[:3,:3]=A([x,y,z]);m[:3,3]=-m[:3,:3]@eye
 s=np.tan(rad(fovy/2))
 pr=A([[1/(s*ratio),0,0,0],[0,1/s,0,0],[0,0,-(far+near)/(far-near),-2*near*far/(far-near)],[0,0,-1,0]])
 return pr@m,(x*2*s*ratio,y*2*s,-z)
def camera(t):
 s=t/5
 return A([-.98,.544,1.49])+A([.09,-.014,-.134])*s,A([.038-.012*s,.235+.004*s,.156]),53.6
def project(m,p):
 a=p@m[:,:3].T+m[:,3];return a[...,:2]/a[...,3:]*[.5,-.5]+.5
def build(w):
 h=w*16//9
 ctx=gl.create_standalone_context(backend='egl')
 program=ctx.program(vertex_shader="""#version 330
 in vec3 P,N,C;in vec2 T; in float S;
 out vec3 pos,normal,color;out vec2 uv;out float spec;
 uniform mat4 mvp;
 void main(){pos=P;normal=N;color=C;uv=T;spec=S;gl_Position=mvp*vec4(P,1.);}
 """,fragment_shader=(GL/'diffuse.glsl').read_text())
 shadow=ctx.program(vertex_shader="""#version 330
 in vec3 p; uniform mat4 mvp;void main(){gl_Position=mvp*vec4(p,1.);}
 """,fragment_shader="""#version 330
 void main(){}
 """)
 contact=ctx.program(vertex_shader="""#version 330
 out vec2 uv;
 void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}
 """,fragment_shader=(GL/'contact.glsl').read_text())
 plane=ctx.vertex_array(contact,[])
 textures={}
 art=paint.make()
 still=Mesh();scene.environment(still,art)
 for name,a in art.items():
  rgb=np.uint8(sat(a[:,:,:3]*.5)*255+.5)
  if a.shape[2]==4:rgb=np.dstack([rgb,np.uint8(a[:,:,3]*255)])
  tex=ctx.texture(a.shape[1::-1],rgb.shape[2],rgb[::-1].copy().tobytes())
  tex.build_mipmaps();tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
  textures[name]=tex
 shade=ctx.depth_texture((1536,1536));shade.repeat_x=False;shade.repeat_y=False
 shf=ctx.framebuffer(depth_attachment=shade)
 raw=ctx.texture((w,h),4,dtype='f2');geo=ctx.texture((w,h),4,dtype='f4')
 geo.filter=(gl.NEAREST,gl.NEAREST)
 fb=ctx.framebuffer([raw,geo],ctx.depth_renderbuffer((w,h)))
 final=ctx.framebuffer(ctx.texture((w,h),4,dtype='f2'))
 key=scene.key
 lamp,_=view(key,A([0,.14,.15]),112,1,Z,.16,4.)
 def matrix(prog,k,m):prog[k].write(m.T.astype('f').tobytes())
 matrix(program,'lamp',lamp);matrix(shadow,'mvp',lamp)
 program['map']=1;program['tex']=0;program['key']=tuple(key)
 contact['src']=0;contact['geo']=1
 def upload(mesh):
  result=[]
  for name,v in mesh.pack().items():
   buf=ctx.buffer(v)
   vao=ctx.vertex_array(program,[(buf,'3f 3f 2f 3f 1f','P','N','T','C','S')])
   cast=ctx.vertex_array(shadow,[(buf,'3f 36x','p')])
   result.append((textures[name],vao,cast,buf))
  return result
 fixed=upload(still)
 def draw(t):
  eye,aim,fov=camera(t)
  m,rays=view(eye,aim,fov,w/h)
  dynamic=Mesh();info=scene.animate(dynamic,t)
  moving=upload(dynamic)
  ctx.enable(gl.DEPTH_TEST)
  shf.use();shf.clear()
  for tex,vao,cast,b in fixed+moving:cast.render()
  fb.use();fb.clear()
  matrix(program,'mvp',m);program['eye']=tuple(eye)
  program['mug']=tuple(info['cup'])
  shade.use(1)
  for tex,vao,cast,b in fixed+moving:tex.use(0);vao.render()
  ctx.disable(gl.DEPTH_TEST)
  final.use();raw.use(0);geo.use(1)
  for k,r in zip(['dx','dy','front'],rays):contact[k]=tuple(r)
  plane.render(vertices=3)
  a=np.frombuffer(final.read(components=3,dtype='f4'),dtype='f').reshape(h,w,3)[::-1].copy()
  for tex,vao,cast,b in moving:vao.release();cast.release();b.release()
  return finish(a,t,lambda p:project(m,A(p)),info)
 return draw
def finish(a,t,proj,info):
 h,w=a.shape[:2]
 from fx import grade
 return grade(a,t,proj,info)
 glow=cv.resize(np.maximum(0,a-.8),(180,320),interpolation=cv.INTER_AREA)
 a+=cv.resize(cv.GaussianBlur(glow,(0,0),4),(w,h))*.5
 a=cv.GaussianBlur(a,(0,0),.74*w/720)
 return np.uint8(sat(a)*255+.5)
if __name__=='__main__':
 start=time.time();w=int(sys.argv[1]);draw=build(w)
 for f in sys.argv[2:]:
  img=draw(int(f)/30.)
  cv.imwrite('proofs/%s.png'%f,img[:,:,::-1])
  print(f,round(time.time()-start,2),flush=True)
