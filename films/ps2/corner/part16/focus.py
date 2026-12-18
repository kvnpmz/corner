"""A restrained low resolution pass beyond the focal plane. Keep silhouette samples separate."""
import numpy as np
import look
class Camera(look.Look):
    def _finishing(self,deliver):
        super()._finishing(deliver)
        self.printed=self.final
        t=self.ctx.texture((self.w,self.h),4,dtype="f1")
        self.screen=(self.ctx.framebuffer([t]),[t])
        fs="""#version 330
        uniform sampler2D src,geo;
        uniform float plane;
        uniform int cell;
        out vec4 rgba;
        float depth(ivec2 p){return texelFetch(geo,p,0).DIST;}
        void main(){
          ivec2 p=ivec2(gl_FragCoord.xy);
          ivec2 q=clamp(p/cell*cell+cell/2,ivec2(0),textureSize(src,0)-1);
          float d=depth(p);
          float a=.78*smoothstep(.15,.67,abs(d-plane));
          a*=1.-smoothstep(.14,.54,abs(depth(q)-d));
          rgba=mix(texelFetch(src,p,0),texelFetch(src,q,0),a);
        }"""
        self.raster=self.ctx.program(vertex_shader=look.PLANE,fragment_shader=fs.replace('DIST','x' if self.samples else 'w'))
        self.raster['src']=2
        self.raster['geo']=3
        self.raster['cell']=max(2,round(self.w/180))
        self.quad=self.ctx.vertex_array(self.raster,[])
    def render(self,layers,camera,*args,**kw):
        self.raster['plane']=float(np.linalg.norm(np.subtract(*camera[:2])))
        return super().render(layers,camera,*args,**kw)
    def finish(self):
        self.final=self.printed
        super().finish()
        self.screen[0].use()
        self.final[1][0].use(2)
        self.depth.use(3)
        self.quad.render(vertices=3)
        self.final=self.screen
