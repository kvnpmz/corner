#version 330
uniform sampler2D tex;
uniform sampler2DShadow map;
uniform vec3 eye,key;
uniform mat4 lamp;
uniform float tm;
in vec3 pos,normal,color;
in vec2 uv;
in float spec;
layout(location=0)out vec4 rendered;
layout(location=1)out vec4 surf;
float shadow(vec3 p,vec3 n){
 vec4 clip=lamp*vec4(p+.002*n,1.);
 vec3 c=clip.xyz/clip.w*.5+.5;
 if(any(lessThan(c,vec3(0)))||any(greaterThan(c,vec3(1))))return 1.;
 c.z-=.00034;
 float val=0.;vec2 dir=vec2(.00135,0.);
 for(int i=0;i<20;i++){
   val+=texture(map,vec3(c.xy+dir*sqrt(float(i)),c.z));
   dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
 }
 return mix(1.,val*.05, smoothstep(0.,.065,min(min(c.x,c.y),min(1.-c.x,1.-c.y))));
}
void main(){
 vec2 size=vec2(textureSize(tex,0));vec2 a=uv*size-.5;
 vec2 uv2=(floor(a)+smoothstep(.15,.85,fract(a))+.5)/size;
 vec4 raw=textureGrad(tex,uv2,dFdx(uv),dFdy(uv));
 if(raw.a<.4)discard;
 vec3 alb=raw.rgb*color*2.;
 vec3 v=normalize(eye-pos);vec3 n=normalize(normal);
 if(dot(n,v)<0.)n=-n;
 float dist=length(eye-pos);
 surf=vec4(n,dist);
 vec3 res;
 if(spec<-.5){
  res=alb;
 }else if(pos.z<-.74){
  float mist=1.-exp(-max(0.,dist-3.)*.055);
  res=alb*(.84+n.y*.16+.05*n.x);
  res=mix(res,vec3(.39,.435,.64),mist);
 }else{
  vec3 l=key-pos;float ll=dot(l,l);
  l=normalize(l);
  vec3 h=normalize(l+v);
  float ndl=max(0.,dot(n,l)*.75+.25);
  float vis=shadow(pos,n);
  float strength=(.35+vis*.65)*(.82/(.70+ll));
  vec3 direct=vec3(1.07,.82,.53)*strength*(.24+.86*ndl);
  vec3 ambient=vec3(.47,.392,.365)+vec3(.095,.089,.101)*n.y;
  ambient+=vec3(.13,.092,.08)*max(0.,dot(n,normalize(vec3(-1.,.1,1.))));
  ambient+=vec3(.095,.135,.24)*max(0.,n.x+.14);
  vec3 shine=vec3(1.,.8,.6)*pow(max(0.,dot(n,h)),28.)*strength;
  vec3 r=reflect(-v,n);
  shine+=vec3(.4,.5,.7)*smoothstep(.76,.85,r.x)*.35;
  res=alb*(ambient+direct)+shine*spec;
  if(spec>1.){
    vec3 steel=mix(vec3(.19,.115,.1),vec3(.66,.62,.56),smoothstep(-.35,.48,r.y));
    steel+=vec3(.65,.48,.26)*pow(max(0.,dot(r,l)),10.)+.24*smoothstep(.83,.86,r.x);
    steel*=1.-.63*smoothstep(.0,.065,r.y)*smoothstep(.29,.2,r.y);
    res=alb*(steel+.22*shine);
  }
 }
 rendered=vec4(res,1.);
}
