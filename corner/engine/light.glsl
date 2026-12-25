#version 330
uniform sampler2D tex,portrait,cloth,skin;
uniform vec3 eye;
uniform float time;
uniform int mode,cabin;
uniform vec3 anchor,leftBoot,rightBoot,cup;
uniform float speech;
#ifdef ONCE
#define AT centroid
#else
#define AT
#endif
AT in vec3 pos,nor,col;
AT in vec2 uv;
AT in float tag;
layout(location=0)out vec3 result;
layout(location=1)out vec4 geom;

#ifdef ONCE
// Shaded once per pixel, a map is still read at the pixel's four sample points, as it was
// when the shader ran per sample.  One snapped read per pixel moves in steps under a slow drift.
const vec2 spots[4]=vec2[4](SPOTS);
vec3 mapAt(sampler2D t,vec2 coord) {
    vec2 res=vec2(textureSize(t,0));
    vec2 dx=dFdx(coord),dy=dFdy(coord);
    vec3 sum=vec3(0.);
    for(int i=0;i<4;i++){
        vec2 a=(coord+dx*spots[i].x+dy*spots[i].y)*res-.5;
        vec2 at=(floor(a)+smoothstep(.105,.895,fract(a))+.5)/res;
        sum+=textureGrad(t,at,dx,dy).rgb;
    }
    return sum*.5; // mean of four reads with the same 2x gain as the single read below
}
#else
vec3 mapAt(sampler2D t,vec2 coord) {
    vec2 res=vec2(textureSize(t,0));
    vec2 a=coord*res-.5;
    vec2 at=(floor(a)+smoothstep(.105,.895,fract(a))+.5)/res;
    return textureGrad(t,at,dFdx(coord),dFdy(coord)).rgb*2.;
}
#endif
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

// The printed cotton of Marv's and Gus's series shirts. `tex` holds the artwork, col.x how far a
// point stands in front of the chest and col.z the jacket's own shade. See ensemble/shirts.py.
vec3 seriesShirt(bool black) {
    vec3 ink=texture(tex,clamp(uv,.003,.997)).rgb;
    vec3 base=black?vec3(.112,.108,.134):vec3(.948,.947,.916);
    float weave=mapAt(cloth,col.xy*2.3).r;
    float folds=.976+.042*cos(uv.y*36.+cos(uv.x*4.)*4.)+.016*sin(uv.y*115.+uv.x*12.);
    return mix(base,ink,step(.0,col.x))*(.64+.36*weave)*folds*clamp(col.z,.46,1.15)
           *(black?1.16:1.13);
}

// An episode may paint materials of its own: tags of 10 and above, or -10 and below.  look.py
// puts its source here and defines EPISODE.  It supplies
//     int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc)
// which paints c and returns the light class (0 to 8) that takes it on, or below zero when c
// is already final.  Without an episode this file is the Afterrain V4 light pass unchanged.
// EPISODE

void main() {
    int id=int(round(tag));
    vec2 st=uv;
    vec3 c=mapAt(tex,st)*col;
    vec3 v=normalize(eye-pos),n=normalize(nor);
    if(dot(n,v)<0.) n=-n;
#ifdef COMPACT_SURFACE
    geom=gl_SampleID==0 ? vec4(n,length(eye-pos)) : vec4(0.);
#else
    geom=vec4(n,length(eye-pos));
#endif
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
    if(id==-3){
        float stripe = smoothstep(-.8,.65,sin(3.82*(pos.x+.28*pos.z-.32*pos.y)+.65));
        float wall = .77+.12*stripe+.095*n.y-.074*n.x+.095*n.z;
        c*=mix(vec3(.81,.8,.89), vec3(1.22,1.08,.94), stripe)*wall;
        if(abs(pos.y)<.002){
            vec2 L=pos.xz-leftBoot.xz-vec2(0.,.061);
            vec2 R=pos.xz-rightBoot.xz-vec2(0.,.061);
            float feet=zone(L,vec2(0),vec2(.079,.174))*exp(-12.*abs(leftBoot.y-.092))
                      +zone(R,vec2(0),vec2(.079,.174))*exp(-12.*abs(rightBoot.y-.092));
            float shadow=.42*zone(pos.xz,anchor.xz+vec2(.16,-.18),vec2(.51,.42))+.66*feet;
            if(cabin==2)shadow+=.57*zone(pos.xz,vec2(.71,.03),vec2(.67,.64))
                        +.46*zone(pos.xz,vec2(0.,-.36),vec2(.39,.39));
            c*=max(.22,1.-shadow);
        }
        if(cabin==2 && abs(pos.y-.766)<.001){
            c*=1.-.53*zone(pos.xz,cup.xz+vec2(.026,0.),vec2(.086,.061));
        }
        result=c;
        return;
    }
    vec3 loc = pos;
    if(cabin!=0) loc = pos-anchor+vec3(-.026,.278,-.146);
    // The default series shirts, black -901 and white -902, take the cloth light in every film.
    if(id==-901 || id==-902) {c=seriesShirt(id==-901);id=2;}
#ifdef EPISODE
    if(id<=-10){id=episode(id,c,n,v,loc);if(id<0){result=c;return;}}
#endif
    if(id==-4) c=mix(vec3(.24,.119,.078),c,smoothstep(.04,.3,speech));
    if(id<0) {result=c;return;}
    bool natural=(mode==1 || mode==2);
    if(id==1){
        c=face(mapAt(tex,uv),col);
        float inside=(1.-smoothstep(95.,97.3,col.z))*(1.-smoothstep(2.4,4.,abs(col.y+69.8)))
                    *(1.-smoothstep(15.,23.,abs(col.x)))*smoothstep(75.,86.,col.z);
        c=mix(c,vec3(.155,.056,.046),inside*smoothstep(.03,.24,speech));
    }
    if(id==7){
        vec3 sleeve=mapAt(cloth,col.xy)*vec3(1.02,1.09,1.13);
        vec3 coat=mapAt(tex,uv)*vec3(1.12,1.18,1.22);
        if(cabin!=0 && uv.y<.14){
            // Continue the painted fabric below the pocket flaps, carrying
            // the placket and brass down to the folded hem.
            vec2 q=vec2(uv.x,uv.y*1.14);
            vec3 lower=mapAt(cloth,q+vec2(.18,.22))*vec3(1.22,1.15,1.18);
            float edge=q.x-.498+.004*sin(q.y*13.);
            lower*=1.-.33*exp(-pow(abs(edge+.029)*115.,2.))+.16*exp(-pow(abs(edge+.016)*70.,2.));
            float fastener=length(vec2(edge-.008,mod(uv.y+.145,.268)-.134));
            lower=mix(lower,vec3(.65,.431,.223),.76*(1.-smoothstep(.007,.023,fastener)));
            lower*=1.-.18*smoothstep(.525,.634,-uv.y);
            coat=mix(lower,coat,smoothstep(.013,.14,uv.y));
        }
        c=col.z*mix(coat,sleeve,smoothstep(0.,1.,(tag-7.)*2.5));
        if(mode==1 || mode==3)c=mapAt(tex,col.xy)*col.z;
        id=2;
    }
#ifdef EPISODE
    if(id>=10){id=episode(id,c,n,v,loc);if(id<0){result=c;return;}}
#endif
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
    light+=vec3(.139,.091,.042)*smoothstep(.19,.61,loc.y);
    light+=vec3(.115,.062,.004)*smoothstep(-.15,.32,-loc.x);
    if(id==1) light=mix(light,vec3(1.065,1.05,1.03),.49);
    if(id==2) light*=1.-.16*smoothstep(-.23,.03,-loc.y);
    if(id==5) light*=1.-.16*smoothstep(-.13,.02,-loc.y);
    if(id==6) light*=vec3(1.07,1.19,1.07)*(1.-.11*zone(loc.xy,vec2(.0,.417),vec2(.092,.025)));
    if(id==4) light*=.86+.33*smoothstep(.301,.371,loc.y);
    if(id==2 && cabin==0) {
        // Thumb and palm occlusion on wool.
        vec2 rel=loc.xy-vec2(-.116,.127);
        light*=1.-.48*zone(vec2(rel.x-.66*rel.y,rel.y),vec2(.0,-.025),vec2(.048,.087))*smoothstep(.05,.124,loc.z);
    }
    if(id==0 && abs(loc.y)<.002){
        float shadow=.54*zone(loc.xz,vec2(-.129,.056),vec2(.19,.096))+.5*zone(loc.xz,vec2(.177,.04),vec2(.106,.086));
        light*=1.-shadow;
    }
    // Lamp stain flows over the post and the screen-left edge of the jacket.
    if(id==0){
        float wall=1.-smoothstep(-.53,-.3,loc.z);
        float throwLamp=zone(loc.xy,vec2(-.36,.74),vec2(.41,.331));
        light*=mix(vec3(.828,.803,.829),vec3(.457,.42,.485),wall);
        light+=vec3(.97,.445,.107)*wall*throwLamp;
        light+=vec3(.54,.297,.094)*zone(loc.xy,vec2(-.299,.025),vec2(.27,.23))*(1.-wall);
        light*=1.-.37*zone(loc.xy,vec2(.43,-.317),vec2(.264,.31))*(1.-smoothstep(.16,.19,loc.z));
        if(loc.z>.22) light*=1.-.12*smoothstep(.153,.35,loc.z);
    }else{
        light*=vec3(.948,.942,.971);
        light+=vec3(.33,.135,.02)*zone(loc.xy,vec2(-.276,.454),vec2(.224,.241));
        light+=vec3(.096,.082,.018)*zone(loc.xy,vec2(.078,.473),vec2(.108,.15));
    }
    result=c*light;
}
