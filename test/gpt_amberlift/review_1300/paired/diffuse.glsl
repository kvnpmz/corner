#version 330
uniform sampler2D tex;
uniform sampler2DShadow map;
uniform vec3 eye,key;
uniform vec4 feet[40];
uniform float daylight;
uniform mat4 lamp;

in vec3 pos,normal,color;
in vec2 uv;
in float spec;
layout(location=0)out vec4 rendered;
layout(location=1)out vec4 surf;
float pool(vec2 p,vec2 center,vec2 r){
 vec2 d=(p-center)/r;return exp(-dot(d,d));
}
float shadow(vec3 p,vec3 n){
 vec4 clip=lamp*vec4(p+.002*n,1.);
 vec3 c=clip.xyz/clip.w*.5+.5;
 if(any(lessThan(c,vec3(0)))||any(greaterThan(c,vec3(1))))return 1.;
 c.z-=.00034;
 float val=0.;vec2 dir=vec2(.0032,0.);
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
 vec3 alb=raw.rgb*color;
 vec3 v=normalize(eye-pos);vec3 n=normalize(normal);
 if(dot(n,v)<0.)n=-n;
 float dist=length(eye-pos);
 surf=vec4(n,dist);
 vec3 res;
 if(spec<-.5){
  res=alb*(spec < -1.5 ? 1.28 : 1.);
 }else{
  vec3 l=key-pos;float ll=dot(l,l);
  l=normalize(l);
  vec3 h=normalize(l+v);
  float ndl=max(0.,dot(n,l)*.69+.31);
  float vis=shadow(pos,n);
  float strength=(.24+vis*.76)*(.53/(.69+ll));
  vec3 direct=vec3(1.08,.855,.5)*strength*(.24+.86*ndl);
  vec3 ambient=vec3(.432,.372,.358)+vec3(.068,.064,.068)*n.y;
  ambient+=vec3(.176,.142,.116)*max(0.,dot(n,normalize(vec3(-1.,.1,1.))));
  ambient+=vec3(.087,.123,.207)*max(0.,n.x+.14);
  vec3 shine=vec3(1.,.8,.6)*pow(max(0.,dot(n,h)),28.)*strength;
  vec3 r=reflect(-v,n);
  shine+=vec3(.4,.5,.7)*smoothstep(.76,.85,r.x)*.35;
  float height=smoothstep(.03,1.8,pos.y);
  ambient+=vec3(.154,.093,.038)*(.55+.45*height);
  ambient+=vec3(.049,.067,.108)*max(0.,-n.z);
  // Diffuse fill on the opening terrace and bounce from the sky on skin.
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
  }
  if(spec>1.){
    vec3 steel=mix(vec3(.19,.115,.1),vec3(.66,.62,.56),smoothstep(-.35,.48,r.y));
    steel+=vec3(.65,.48,.26)*pow(max(0.,dot(r,l)),10.)+.24*smoothstep(.83,.86,r.x);
    steel*=1.-.63*smoothstep(.0,.065,r.y)*(1.-smoothstep(.2,.29,r.y));
    res=alb*(steel+.22*shine);
  }
 }
 float mist=1.-exp(-max(0.,dist-2.2)*.036);
 res=mix(res,vec3(.40,.378,.49),mist);
  rendered=vec4(res,1.);
}
