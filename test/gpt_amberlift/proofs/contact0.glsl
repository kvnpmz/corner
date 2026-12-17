#version 330
uniform sampler2D src,geo;
uniform vec3 eye,dx,dy,front;
in vec2 uv;
out vec4 rgba;
vec3 ray(vec2 q){return normalize(front+(q.x-.5)*dx+(q.y-.5)*dy);}
void main(){
 vec3 color=texture(src,uv).rgb;
 vec4 g=texture(geo,uv);vec3 p=g.w*ray(uv);
 if(g.w>0. && g.w<3.7){
  float occ=0.;float w=0.;
  vec2 delta=vec2(.009,0.);
  for(int i=0;i<36;i++){
   vec2 q=uv+delta*pow(1.+float(i)*.26,1.4)/vec2(length(dx),length(dy))/g.w;
   delta=mat2(-.73737,.67549,-.67549,-.73737)*delta;
   vec3 d=texture(geo,q).w*ray(q)-p;
   float len=length(d);
   float dw=1.-smoothstep(.035,.21,len);
   occ+=dw*clamp((dot(g.xyz,d)-.0018)/max(.001,len)-.08,0.,1.);
   w+=1.;
  }
  color*=max(.44,1.-occ/w*1.67);
 }
 rgba=vec4(color,1.);
}
