// Half a Mile. Copper lamps over the quad.
uniform sampler2D key;
uniform int place,artist;
uniform float surge;
const vec3 TAN=vec3(.47,.50,.55);
vec3 gusFace(vec3 base,vec3 rest) {
    // The study's landmark fit, unchanged: his portrait was painted over the study's.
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
    vec3 tone=mix(base,art*vec3(1.045,1.176,1.16),.94*w);
    // Keep the brow dark and neutral through the warm key light.
    float line=arch+1.1-.075*(x-28.);
    float brow=(artist>=2?.64:1.)*smoothstep(6.,12.,x)*(1.-smoothstep(47.,58.,x))*(1.-smoothstep(2.3,5.9,abs(y-line)))*smoothstep(50.,70.,z);
    tone=mix(tone,tone*.21+.79*vec3(.125,.104,.09),brow*.93);
    float cheek=zone(vec2(x,y),vec2(42.,-19.),vec2(19.,16.))*smoothstep(31.,57.,z);
    tone+=vec3(.086,.013,.004)*cheek;
    // Preserve the warm lit planes and deepen the turn towards the ear.
    float temple=smoothstep(42.,69.,x)*smoothstep(6.,38.,z);
    tone*=mix(vec3(1.046,.985,.97),vec3(.715,.708,.73),temple);
    tone+=vec3(.056,.039,.011)*zone(vec2(x,y),vec2(3.,-75.),vec2(21.,4.))*smoothstep(70.,88.,z);
    tone*=1.-.24*smoothstep(44.,66.,y);
    tone*=1.-.27*zone(vec2(x,y),vec2(9.,-49.),vec2(6.,2.4))*smoothstep(72.,92.,z);
    // Clean shaven: the jaw turns away in shade alone, and the cleft is a soft mark.
    float jaw=smoothstep(25.,51.,-y)*(1.-smoothstep(11.,40.,z));
    tone=mix(tone,tone*vec3(.70,.69,.70),jaw);
    tone*=1.-.16*zone(vec2(x,y),vec2(0.,-104.),vec2(2.6,9.))*smoothstep(80.,95.,z);
    float sideburn=smoothstep(55.,66.,x)*(1.-smoothstep(22.,34.,z))*smoothstep(4.,14.,z)*smoothstep(-22.,-6.,y);
    tone=mix(tone,vec3(.56,.36,.17),sideburn*.3);
    float under=smoothstep(92.,115.,-y+max(0.,x-19.)*.82)*smoothstep(4.,34.,z);
    tone*=1.-.20*under;
    tone*=1.-.34*smoothstep(87.,114.,-y)*(1.-smoothstep(60.,91.,z));
    // The study's blend onto the throat and down to the collar.
    float fraction=clamp((tag-11.)*2.5,0.,1.);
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
    vec3 below=mapAt(skin,(rest.xy+vec2(.32,-.24)*rest.z)*.009);
    vec2 pores=vec2(rest.x*1.04+rest.z*.43,rest.y*.54-fraction*50.);
    below=mix(below,mapAt(skin,pores*.011),.62*throat);
    vec3 skinTint=below*vec3(.69,.405,.233);
    skinTint*=vec3(.96,.93,.96) + vec3(.154,.123,.103)*strap;
    skinTint*=1.-.054*side-.12*falloff;
    skinTint*=mix(vec3(1.),vec3(.73,.695,.72),jawShade);
    float back=zone(vec2(z,y),vec2(-5.,-63.),vec2(18.,18.))*smoothstep(39.,54.,x);
    skinTint*=1.-.26*back;
    tone*=mix(vec3(1.),vec3(.76,.67,.61),back);
    return mix(tone,skinTint*vec3(.73,.72,.66),throat)*TAN;
}


float rand2(vec2 xy){return fract(sin(dot(xy,vec2(12.9898,78.233)))*4375.545);}
vec3 world(int id,vec3 c,vec3 n,vec3 v) {
    vec2 q=vec2(abs(n.x)>.6?pos.z:pos.x,pos.y);
    float dist=length(eye-pos);
    vec3 haze=vec3(.123,.207,.331);
    if(id==-18)return mix(vec3(.032,.062,.172),vec3(.363,.332,.46),smoothstep(-.54,.04,v.y));
    if(id==-12)return c*1.84;
    vec2 cell=vec2(abs(n.x)>.6?pos.z:pos.x,pos.y);
    float portico=exp(-.35*dot(pos.xz-vec2(-1.8,.4),pos.xz-vec2(-1.8,.4)));
    float nearLamp=mod(pos.z-.53*sign(pos.x)+42.,6.)-3.;
    float light=exp(-.215*(nearLamp*nearLamp+pow(abs(abs(pos.x)-2.42),2.)));
    float shade=.86+.19*n.y-.15*n.x+.07*n.z;
    vec3 lum=vec3(.27,.382,.603)+vec3(.84,.421,.122)*(light*.98+.95*portico);
    if(id==-13){
        vec2 brick=cell*vec2(3.,8.);
        brick.x+=.5*mod(floor(brick.y),2.);
        vec2 b=fract(brick);
        c*=.63+.61*rand2(floor(brick));
        c+=vec3(.127,.091,.095)*(1.-smoothstep(.009,.075,min(b.x,b.y)));
    }
    if(id==-17){
        vec2 panes=cell*vec2(2.4,2.8);
        float sill=step(.091,fract(panes.x))*step(.106,fract(panes.y));
        vec3 amber=c*(.79+.26*rand2(floor(panes))+.25*cos(pos.y*3.7));
        return mix(vec3(.183,.109,.12),amber*(pos.z< -36.? .78:1.),sill);
    }
    if(id==-19){
        float stripe=step(.418,abs(pos.y-2.069));
        float a=abs(abs(pos.x)-2.86);
        float badge=(1.-smoothstep(.019,.032,min(abs(a-(pos.y-1.953)*.193-.095),abs(a+(pos.y-1.953)*.223-.095))))*(1.-step(.18,abs(pos.y-2.115)));
        return mix(c,vec3(.97,.716,.418),max(stripe,badge))*.9;
    }
    if(id==-16)return c*vec3(1.24,1.,.87);
    if(id==-15){
        vec2 t=pos.xz+vec2(pos.y*.8,-pos.y*.56);
        float leaf=rand2(floor(t*14.));
        c*=.43+.64*leaf+.57*rand2(floor(t*4.));
        c+=vec3(.24,.125,.035)*step(.88,leaf);
        shade*=.74+.51*max(0.,n.y);
    }
    if(id==-14){
        vec2 paved=pos.xz*vec2(1.41,1.23);
        paved.x+=.5*mod(floor(paved.y),2.);
        vec2 joint=fract(paved);
        c*=.69+.21*rand2(floor(paved));
        c*=.67+.33*smoothstep(.0,.026,min(joint.x,joint.y));
        vec2 g=pos.xz-vec2(0.,surge);
        float sh=zone(g,vec2(.0,.0),vec2(.44,.49))+.91*zone(g,vec2(.982,-.24),vec2(.38,.42));
        sh+=.94*zone(g,vec2(-.99,-.37),vec2(.44,.48))*(1.-smoothstep(38.,40.,time));
        sh+=.86*zone(g,vec2(-.68-.78*max(0.,time-54.87),.23),vec2(.4,.39))*smoothstep(42.,43.,time)*(1.-smoothstep(56.2,56.9,time));
        shade*=1.-.84*min(sh,1.);
        shade+=.17*pow(max(0.,n.y),3.)*light;
    }
    float gold=id==-11?.44*pow(max(0.,dot(n,normalize(v+vec3(-.4,.6,.6)))),9.):0.;
    return mix(c*lum*shade+vec3(.92,.623,.39)*gold,haze,smoothstep(4.,30.,dist)*.73);
}
int fabric(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id==11){
        c=gusFace(mapAt(tex,uv),col);
        float inside=(1.-smoothstep(95.,97.3,col.z))*(1.-smoothstep(2.4,4.,abs(col.y+69.8)))
                    *(1.-smoothstep(15.,23.,abs(col.x)))*smoothstep(75.,86.,col.z);
        c=mix(c,vec3(.155,.056,.046),inside*smoothstep(.03,.24,speech));
        return 1;
    }
    if(id==15){
        c=texture(tex,clamp(uv,.002,.998)).rgb*col*1.005;
        return -1;
    }
    if(id==17){
        float chest=1.-smoothstep(0.,1.,(tag-17.)*2.5);
        float low=smoothstep(.013,.14,uv.y);
        vec3 mark=mapAt(key,uv);
        float cover=clamp(mark.r,0.,1.)*chest*low;
        float shade=mix(1.,mark.g,chest*low);
        // Below the button the fronts overlap: a crease and a lit edge down to the hem.
        float edge=uv.x-.488+.004*sin(uv.y*13.);
        float lap=1.-.33*exp(-pow(abs(edge+.014)*115.,2.))+.14*exp(-pow(abs(edge)*70.,2.));
        shade*=mix(1.,lap,chest*(1.-smoothstep(.15,.2,uv.y)));
        shade*=1.-.18*smoothstep(.525,.634,-uv.y);
        c=col.z*mix(mapAt(cloth,col.xy)*shade,mapAt(tex,uv),cover);
        return 2;
    }

    if(id==21){
        c=portrait21(mapAt(tex,uv),col);
        float inside=(1.-smoothstep(95.,97.3,col.z))*(1.-smoothstep(2.4,4.,abs(col.y+69.8)))
                    *(1.-smoothstep(15.,23.,abs(col.x)))*smoothstep(75.,86.,col.z);
        c=mix(c,vec3(.155,.056,.046),inside*smoothstep(.03,.24,speech));
        return 1;
    }
    return id>=20?id-20:id;
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id<=-10){c=world(id,c,n,v);return -1;}
    int mat=fabric(id,c,n,v,loc);
    // Keep the authored red sclera, irises and highlights as in Open Channel.
    if(id==15)return mat;
    if(artist>=2 && id==11){
        float ax=abs(col.x);
        float y=col.y;
        float lid=2.8-.018*(ax-31.)*(ax-31.)+.191*(ax-29.);
        float lash=(1.-smoothstep(.6,1.9,abs(y-lid)))*smoothstep(14.,26.,ax)*(1.-smoothstep(41.,52.,ax))*smoothstep(60.,77.,col.z);
        c*=artist==2?vec3(2.14,1.84,1.79):vec3(1.48,1.45,1.29);
        float high=zone(vec2(abs(col.x),col.y),vec2(31.,8.),vec2(29.,9.))*smoothstep(55.,72.,col.z);
        c=mix(c,vec3(.31,.143,.204),high*.37);
        float lips=zone(vec2(col.x,col.y),vec2(0.,-69.4),vec2(27.,8.5))*smoothstep(76.,89.,col.z);
        c=mix(c,vec3(.54,.054,.084),lips*1.16);
        c=mix(c,vec3(.037,.013,.021),lash*.86);
    }
    if(artist>=2 && id==28){
        float seam=sin(uv.x*24.+.54*sin(uv.y*5.4));
        c*=.971+.064*seam+.048*pow(abs(sin(uv.x*14.1+uv.y*4.3)),9.);
    }
    float rim=pow(1.-max(0.,dot(n,v)),3.);
    float warm=max(0.,dot(n,normalize(vec3(-.92,.49,.44))));
    float pool=.5+.5*cos(1.0472*(pos.z-3.));
    float door=smoothstep(-3.,-.33,pos.z);
    float cold=max(0.,dot(n,vec3(.6,.39,-.69)));
    if(id==11 && artist==1) {
        float grain=mapAt(skin,(col.xy+.43*col.z)*.013).r;
        c*=vec3(1.19,1.135,1.09)*(.35+.65*grain);
    }
    c=c*(vec3(.636,.63,.768)+vec3(.52,.34,.153)*warm+vec3(.183,.137,.04)*pool+vec3(.13,.059,.025)*door)
          +rim*vec3(.126,.159,.218)+cold*c*vec3(.17,.33,.48);
    return mat;
}
