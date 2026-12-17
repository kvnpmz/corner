#version 330
uniform sampler2D tex,portrait,cloth,skin;
uniform vec3 eye;
uniform float time;
uniform int mode;
in vec3 pos,nor,col;
in vec2 uv;
in float tag;
layout(location=0)out vec3 result;
layout(location=1)out vec4 geom;

vec3 mapAt(sampler2D t,vec2 coord) {
    vec2 res=vec2(textureSize(t,0));
    vec2 a=coord*res-.5;
    vec2 at=(floor(a)+smoothstep(.105,.895,fract(a))+.5)/res;
    return textureGrad(t,at,dFdx(coord),dFdy(coord)).rgb*2.;
}
float zone(vec2 a,vec2 b,vec2 w) {
    vec2 d=(a-b)/w;
    return exp(-dot(d,d));
}
vec3 face(vec3 base,vec3 rest) {
    // Fit the painted landmarks in the neutral pose. The inner eye and the
    // ear remain on the anatomical UV layout. Lids deform with the mesh.
    float x=abs(rest.x),y=rest.y,z=rest.z;
    float k=clamp((x-37.)/32.,0.,1.);
    float u=325.+rest.x*(2.81-.26*k+.13*smoothstep(40.,70.,-y));
    float v=226.-2.39*y;
    float arch=13.5+1.94*sin((x-22.)*.109)+.42*sin(x*.53);
    v-=clamp((y-arch)*1.58,-7.5,7.5)*smoothstep(4.,11.,y)*(1.-smoothstep(16.,32.,y));
    v+=3.8*smoothstep(6.,15.,y);
    v+=smoothstep(49.,70.,-y)*22.+smoothstep(70.,113.,-y)*19.;
    v+=.10*max(0.,y);
    vec2 coord=vec2(u/627.,1.-clamp(v,80.,555.)/627.);
    vec3 art=mapAt(portrait,coord);
    float w=smoothstep(19.,64.,z);
    w*=1.-smoothstep(48.,70.,y);
    w*=1.-smoothstep(101.,121.,-y);
    w*=1.-smoothstep(450.,498.,v)*smoothstep(30.,54.,x);
    float lid=zone(vec2(x,y),vec2(30.,-3.),vec2(16.,4.7));
    w*=1.-smoothstep(.16,.62,lid);
    base*=vec3(1.015,1.006,.98);
    if(mode==1 || mode==3) return base;
    vec3 tone=mix(base,art*vec3(1.045,1.176,1.16),.94*w);
    float brow=smoothstep(7.,13.,x)*(1.-smoothstep(44.,54.,x))*(1.-smoothstep(1.55,4.7,abs(y-arch)))*smoothstep(52.,72.,z);
    tone=mix(tone,tone*.22+.78*vec3(.103,.063,.037),brow*.71);
    float cheek=zone(vec2(x,y),vec2(42.,-19.),vec2(19.,16.))*smoothstep(31.,57.,z);
    tone+=vec3(.003,.035,.024)*cheek;
    float whisker=smoothstep(2.,8.,x)*(1.-smoothstep(20.,28.,x))*smoothstep(87.,94.,z);
    tone*=1.-.33*whisker*(1.-smoothstep(.48,3.2,abs(y+61.+.31*max(0.,x-10.))));
    tone+=vec3(.056,.039,.011)*zone(vec2(x,y),vec2(3.,-75.),vec2(21.,4.))*smoothstep(70.,88.,z);
    tone*=1.-.30*smoothstep(41.,66.,y);
    tone*=1.-.27*zone(vec2(x,y),vec2(9.,-49.),vec2(6.,2.4))*smoothstep(72.,92.,z);
    float jaw=smoothstep(25.,51.,-y)*(1.-smoothstep(11.,40.,z));
    float scruff=zone(vec2(z,y),vec2(17.,-54.),vec2(18.,19.));
    tone=mix(tone,tone*vec3(.65,.72,.76),jaw);
    tone=mix(tone,vec3(.215,.173,.11)+.39*tone,.59*scruff);
    float sideburn=smoothstep(53.,65.,x)*(1.-smoothstep(22.,36.,z))*smoothstep(2.,14.,z)*smoothstep(-46.,-24.,y);
    tone=mix(tone,vec3(.149,.084,.062),sideburn*.85);
    float darkjaw=smoothstep(92.,115.,-y+max(0.,x-19.)*.82)*smoothstep(4.,34.,z);
    tone=mix(tone,vec3(.122,.083,.063)+.32*tone,darkjaw*.605);
    tone*=1.-.34*smoothstep(87.,114.,-y)*(1.-smoothstep(60.,91.,z));
    // Blend out of the painted beard onto the throat. The broad shade
    // under the jaw is anchored to the turn, the other end to the wool.
    float fraction=clamp((tag-1.)*2.5,0.,1.);
    float throat=smoothstep(54.,85.,-y-.51*z);
    throat*=1.-smoothstep(42.+8.*fraction,72.,z);
    throat=max(throat,smoothstep(0.,.05,fraction));
    float side=rest.x/67.;
    float front=smoothstep(-32.,29.,z);
    float sweep=fraction+.34*max(0.,-side)-.235*front;
    float jawShade=1.-smoothstep(.015,.55,sweep);
    float scm=(x-53.+fraction*31.)*.11;
    float strap=exp(-scm*scm)*smoothstep(-22.,11.,z);
    float falloff=smoothstep(.84,1.,fraction);
    vec3 under=mapAt(skin,(rest.xy+vec2(.32,-.24)*rest.z)*.009);
    vec2 pores=vec2(rest.x*1.04+rest.z*.43,rest.y*.54-fraction*50.);
    under=mix(under,mapAt(skin,pores*.011),.62*throat);
    vec3 skinTint=under*vec3(.69,.405,.233);
    skinTint*=vec3(.96,.93,.96) + vec3(.154,.123,.103)*strap;
    skinTint*=1.-.054*side-.12*falloff;
    skinTint*=mix(vec3(1.),vec3(.73,.695,.72),jawShade);
    // The back edge of the jaw turns in behind the ear.
    float back=zone(vec2(z,y),vec2(-5.,-63.),vec2(18.,18.))*smoothstep(39.,54.,x);
    skinTint*=1.-.26*back;
    tone*=mix(vec3(1.),vec3(.76,.67,.61),back);
    return mix(tone,skinTint,throat);
}

void main() {
    int id=int(round(tag));
    vec2 st=uv;
    vec3 c=mapAt(tex,st)*col;
    vec3 v=normalize(eye-pos),n=normalize(nor);
    if(dot(n,v)<0.) n=-n;
    geom=vec4(n,length(eye-pos));
    if(id==-2) {
        float sea=1.-smoothstep(.251,.263,uv.y);
        float beacon=pow(.5+.5*cos(time*1.8-2.2),12.);
        vec2 center=vec2(.835,.527);
        vec3 amber=vec3(1.,.65,.22);
        float core=zone(uv,center,vec2(.012,.013));
        float halo=zone(uv,center,vec2(.034,.048));
        float flare=zone(uv,center,vec2(.104,.003));
        c+=amber*beacon*(.54*core+.18*halo+.19*flare);
        float glint=sin(uv.y*757.+sin(uv.x*63.+time*3.)*6.-4.*time)*sin(uv.x*189.+uv.y*91.+time*2.);
        c+=sea*glint*(.043+max(c.r-.29,.0)*.43);
        result=c*vec3(.944,.932,.975);

        return;
    }
    if(id<0) {result=c;return;}
    bool natural=(mode==1 || mode==2);
    if(id==1) c=face(mapAt(tex,uv),col);
    if(id==7){
        vec3 sleeve=mapAt(cloth,col.xy)*vec3(1.02,1.09,1.13);
        vec3 coat=mapAt(tex,uv)*vec3(1.12,1.18,1.22);
        c=col.z*mix(coat,sleeve,smoothstep(0.,1.,(tag-7.)*2.5));
        if(mode==1 || mode==3)c=mapAt(tex,col.xy)*col.z;
        id=2;
    }
    if(id==2 || id==3){
        if(mode==1 || mode==3){
            if(id==2)c*=vec3(.736,.295,.165);
        }
    }
    if(natural && id>0){
        vec3 l=normalize(vec3(-.5,.84,.64)-pos);
        float lambert=max(.0,dot(n,l));
        float shine=pow(max(0.,dot(normalize(l+v),n)),17.);
        result=c*(vec3(.56,.55,.6)+lambert*vec3(.69,.575,.418)+.09*n.y)+.051*shine;
        return;
    }
    vec3 light=vec3(.94,.921,.936)+dot(n,vec3(-.063,.075,.068));
    light+=vec3(.139,.091,.042)*smoothstep(.19,.61,pos.y);
    light+=vec3(.115,.062,.004)*smoothstep(-.15,.32,-pos.x);
    if(id==1) light=mix(light,vec3(1.065,1.05,1.03),.49);
    if(id==2) light*=1.-.16*smoothstep(-.23,.03,-pos.y);
    if(id==5) light*=1.-.16*smoothstep(-.13,.02,-pos.y);
    if(id==6) light*=vec3(1.07,1.19,1.07)*(1.-.11*zone(pos.xy,vec2(.0,.417),vec2(.092,.025)));
    if(id==4) light*=.86+.33*smoothstep(.301,.371,pos.y);
    if(id==2) {
        // Thumb and palm occlusion on wool.
        vec2 rel=pos.xy-vec2(-.116,.127);
        light*=1.-.48*zone(vec2(rel.x-.66*rel.y,rel.y),vec2(.0,-.025),vec2(.048,.087))*smoothstep(.05,.124,pos.z);
    }
    if(id==0 && abs(pos.y)<.002){
        float shadow=.54*zone(pos.xz,vec2(-.129,.056),vec2(.19,.096))+.5*zone(pos.xz,vec2(.177,.04),vec2(.106,.086));
        light*=1.-shadow;
    }
    // Lamp stain flows over the post and the screen-left edge of the jacket.
    if(id==0){
        float wall=1.-smoothstep(-.53,-.3,pos.z);
        float throwLamp=zone(pos.xy,vec2(-.36,.74),vec2(.41,.331));
        light*=mix(vec3(.828,.803,.829),vec3(.457,.42,.485),wall);
        light+=vec3(.97,.445,.107)*wall*throwLamp;
        light+=vec3(.54,.297,.094)*zone(pos.xy,vec2(-.299,.025),vec2(.27,.23))*(1.-wall);
        light*=1.-.37*zone(pos.xy,vec2(.43,-.317),vec2(.264,.31))*(1.-smoothstep(.16,.19,pos.z));
        if(pos.z>.22) light*=1.-.12*smoothstep(.153,.35,pos.z);
    }else{
        light*=vec3(.948,.942,.971);
        light+=vec3(.33,.135,.02)*zone(pos.xy,vec2(-.276,.454),vec2(.224,.241));
        light+=vec3(.096,.082,.018)*zone(pos.xy,vec2(.078,.473),vec2(.108,.15));
    }
    result=c*light;
}
