#version 330
uniform sampler2D tex;
uniform sampler2DShadow map;
uniform vec3 eye,key;
uniform mat4 lamp;
uniform vec3 mug;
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
 vec3 alb=raw.rgb*color*2.;
 vec3 v=normalize(eye-pos);vec3 n=normalize(normal);
 if(dot(n,v)<0.)n=-n;
 float dist=length(eye-pos);
 surf=vec4(n,dist);
 vec3 res;
 if(spec<-.5){
  res=alb*(pos.z<-.74?1.:.91);
 }else if(pos.z<-.74){
  float mist=1.-exp(-max(0.,dist-3.)*.055);
  res=alb*(.84+n.y*.16+.05*n.x);
  res=mix(res,vec3(.39,.46,.663),mist);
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
  // Broad honey-coloured bounce from the booth, with a cool window edge.
  float wall=1.-smoothstep(-.43,-.31,pos.z);
  float bounce=pool(pos.xy,vec2(.079,.55),vec2(.237,.25));
  ambient+=wall*bounce*vec3(.81,.362,.065);
  ambient*=1.-wall*.398;
  ambient+=vec3(.124,.08,.029)*pool(pos.xy,vec2(.07,.437),vec2(.241,.28));
  float poolLight=pool(pos.xy,vec2(.314,.312),vec2(.38,.232));
  ambient+=vec3(.395,.195,.034)*poolLight*smoothstep(-.38,-.18,pos.z)*(1.-smoothstep(.06,.26,pos.z));
  ambient+=vec3(.109,.057,.006)*pool(pos.xy,vec2(.03,.16),vec2(.2,.245))*smoothstep(.29,.38,pos.z)*(1.-smoothstep(.49,.7,pos.z));
  ambient*=1.-.11*smoothstep(.55,.87,pos.z);
  res=alb*(ambient+direct)+shine*spec;
  if(pos.y<.0004 && pos.z>.18){
    float ao=.75*pool(pos.xz,vec2(-.337,.683),vec2(.118));
    ao+=.78*pool(pos.xz,vec2(-.07,.744),vec2(.055));
    ao+=.73*pool(pos.xz,mug.xz,vec2(.055)) *exp(-mug.y*18.);
    ao+=.52*pool(pos.xz,vec2(.145,.433),vec2(.113,.065));
    ao+=.53*pool(pos.xz,vec2(-.213,.329),vec2(.124,.095))*exp(-mug.y*9.);
    ao+=.55*pool(pos.xz,vec2(-.305,.162+mug.y*.41),vec2(.09,.115))*(1.-smoothstep(.2,.35,mug.y));
    res*=1.-min(.78,ao);
    res+=vec3(.298,.152,.022)*pool(pos.xz,vec2(.028,.459),vec2(.247,.24));
  }
  if(spec>1.){
    vec3 steel=mix(vec3(.19,.115,.1),vec3(.66,.62,.56),smoothstep(-.35,.48,r.y));
    steel+=vec3(.65,.48,.26)*pow(max(0.,dot(r,l)),10.)+.24*smoothstep(.83,.86,r.x);
    steel*=1.-.63*smoothstep(.0,.065,r.y)*(1.-smoothstep(.2,.29,r.y));
    res=alb*(steel+.22*shine);
  }
 }
 if(pos.z<-.74){
   // A thin, dusty window pane.
   vec2 glass=(eye+(pos-eye)*((-.483-eye.z)/(pos.z-eye.z))).xy;
   float sheen=pool(glass,vec2(.61,.71),vec2(.28,.35));
   res=res*.81+vec3(.038,.045,.067)+vec3(.094,.052,.017)*sheen;
  }
  rendered=vec4(res,1.);
}
