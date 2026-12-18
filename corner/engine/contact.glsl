uniform sampler2D src,geo;
#ifdef MSAA
uniform sampler2DMS surface;
#endif
uniform vec3 eye,dx,dy,front;
in vec2 uv;
out vec4 rgba;
vec3 ray(vec2 q){return normalize(front+(q.x-.5)*dx+(q.y-.5)*dy);}
#ifdef STEPS
// One row of 36 pixels: how far each tap reaches before the division by distance.  That depends
// on the tap and the lens alone, so the multisampled look works it out here once a frame, with
// the loop's own expressions, and every pixel reads it back instead of repeating it 36 times.
uniform int taps;
void main(){
 int wanted=int(gl_FragCoord.x);
 vec2 delta=vec2(.009,0.);
 vec2 found=vec2(0.);
 for(int i=0;i<taps;i++){
  vec2 reach=delta*pow(1.+float(i)*.26,1.4)/vec2(length(dx),length(dy));
  delta=mat2(-.73737,.67549,-.67549,-.73737)*delta;
  if(i==wanted)found=reach;
 }
 rgba=vec4(found,0.,1.);
}
#else
#ifdef MSAA
uniform sampler2D steps;
#endif
void main(){
 vec3 color=texture(src,uv).rgb;
#ifdef MSAA
 vec4 g=texelFetch(surface,ivec2(gl_FragCoord.xy),0);
#else
 vec4 g=texture(geo,uv);
#endif
 vec3 p=g.w*ray(uv);
 if(g.w>0. && g.w<3.7){
  float occ=0.;float w=0.;
  vec2 delta=vec2(.009,0.);
  for(int i=0;i<36;i++){
#ifdef MSAA
   vec2 q=uv+texelFetch(steps,ivec2(i,0),0).xy/g.w;
   float distance0=texture(geo,q).r;
#else
   vec2 q=uv+delta*pow(1.+float(i)*.26,1.4)/vec2(length(dx),length(dy))/g.w;
   delta=mat2(-.73737,.67549,-.67549,-.73737)*delta;
   float distance0=texture(geo,q).w;
#endif
   vec3 d=distance0*ray(q)-p;
   float len=length(d);
   float dw=1.-smoothstep(.035,.21,len);
   occ+=dw*clamp((dot(g.xyz,d)-.0018)/max(.001,len)-.08,0.,1.);
   w+=1.;
  }
  color*=max(.6,1.-occ/w*1.84);
 }
 rgba=vec4(color,1.);
}
#endif
