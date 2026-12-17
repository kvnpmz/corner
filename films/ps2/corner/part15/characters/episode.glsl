// Open Channel. Fixture, glass, tile and cloth response under three light rigs.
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
    float brow=smoothstep(6.,12.,x)*(1.-smoothstep(47.,58.,x))*(1.-smoothstep(2.3,5.9,abs(y-line)))*smoothstep(50.,70.,z);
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
vec3 wetWindow(vec2 q){
    float h=rand2(vec2(floor(q.x*4.),1.));
    float low=1.-smoothstep(.15,.16,q.y-1.6-h*1.1);
    float lane=rand2(floor(q*vec2(18.,12.)));
    float lamp=step(.73,lane)*step(.4,fract(q.x*18.))*step(.4,fract(q.y*12.));
    float x=floor(q.x*95.-q.y*11.);
    float streak=fract(q.y*2.7+time*(1.9+rand2(vec2(x,5.)))+x*.102);
    vec3 sky=mix(vec3(.045,.126,.26),vec3(.257,.464,.653),smoothstep(.05,3.8,q.y));
    return mix(sky,vec3(.046,.089,.148)+lamp*vec3(.765,.48,.21),low)+
         vec3(.54,.82,1.)*(surge*.94+.24*smoothstep(.86,1.,streak)*step(.64,rand2(vec2(x,14.))));
}
vec3 world(int id,vec3 c,vec3 n,vec3 v) {
    vec2 q=vec2(pos.x+pos.z,pos.y);
    float f=time*30.;
    if(id==-13) return wetWindow(q);
    if(id==-12){
        if(place==0) return c*(mix(1.54,.18+surge*.52,smoothstep(148.,165.,f)));
        return c*1.5;
    }
    if(id==-18){
        vec2 st=vec2(pos.x,pos.y);
        float bar=floor(31.*st.x);
        float vu=.04+.103*abs(sin(bar*1.63+time*5.));
        return c+vec3(.13,.73,.68)*step(.25,fract(31.*st.x))*step(abs(st.y-.88),vu);
    }
    if(id==-17){
        vec2 t=pos.xy;
        float grid=step(.97,fract(t.x*11.))+step(.97,fract(t.y*13.));
        float r=length((t-vec2(-.49,2.38))*vec2(.55,1.));
        float line=step(.95,fract(r*7.));
        float wave=1.-smoothstep(.006,.018,abs(t.y-2.37-.14*sin(t.x*9.+time)-.024*sin(t.x*143.)));
        float spot=step(.985,rand2(floor(t*vec2(21.,60.))))*step(.4,fract(t.x*21.));
        return c*.63+vec3(.087,.68,.71)*(.23*grid+.43*line+.31*wave)+spot*vec3(.97,.28,.13);
    }
    if(id==-16)return c;
    float floorLight=1.;
    if(id==-15 || (place==1 && pos.y<.003)){
        float x=pos.x+.345;
        float reach=pos.z+1.12;
        float lit=(1.-smoothstep(.45,.5,abs(x)))*exp(-2.2*max(0.,reach));
        for(int i=0;i<4;i++){
            float s=float(i);
            float walk=smoothstep(668.+10.*s,687.+10.*s,f);
            float a=-.297+.185*s+.064*floor(s*.5)+.028*sin(3.*s);
            float foot=abs(x-a-(1.-walk)*1.24-.12*reach);
            lit*=.045+.955*smoothstep(.038,.061+.065*abs(reach),foot);
        }
        if(id==-15) return c*(.04+1.65*lit);
        c+=lit*vec3(1.,.51,.18);
        floorLight=1.-.77*zone(pos.xz,vec2(0.,.05),vec2(.31,.38))-.65*zone(pos.xz,vec2(.53,.48),vec2(.29,.27));
    }
    if(id==-14){
        vec2 g=(abs(n.y)>.6?pos.xz:q)*vec2(3.2,3.2);
        vec2 tile=fract(g);
        c*=.81+.28*rand2(floor(g));
        c*=.68+.32*smoothstep(.0,.018,min(tile.x,tile.y));
        c+=.054*sin(q.y*31.+4.*sin(q.x*12.)+3.*sin(q.y*20.+q.x*18.));
    }
    float shine=pow(max(0.,dot(normalize(v+vec3(.8,.41,.42)),n)),18.);
    float up=.77+n.y*.14+n.x*.16;
    float gold=id==-11?1.:0.;
    if(place==0){
        float bright=mix(1.,.24,smoothstep(148.,164.,f));
        return up*c*(vec3(.41,.36,.48)+vec3(1.03,.82,.59)*bright*(.61+.23*sin(pos.z*4.15)+.25*n.y)+surge*vec3(.31,.52,.78))
               +shine*.36*gold*bright;
    }
    if(place==1){
        float streak=.5+.5*cos(6.6*pos.x+3.*pos.y+1.83*pos.z);
        vec3 light=vec3(.28,.45,.69)+vec3(.17,.18,.27)*streak+vec3(.42,.64,.78)*surge;
        light+=vec3(.38,.17,.041)*smoothstep(.36,1.18,-pos.z);
        float warm=zone(q,vec2(-1.07,1.01),vec2(.42,.26));
        light+=vec3(1.1,.55,.13)*warm;
        return c*light*up*max(.15,floorLight)+(.11+.45*gold)*shine*vec3(.64,.89,1.);
    }
    return c*vec3(.63,.83,1.13)*(.53+.33*n.y+.09*sin(pos.x*8.))+.18*shine;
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
    if(artist==2 && id==11){
        c*=vec3(1.54,1.32,1.29);
        float high=zone(vec2(abs(col.x),col.y),vec2(31.,8.),vec2(29.,9.))*smoothstep(55.,72.,col.z);
        c=mix(c,vec3(.31,.143,.204),high*.76);
        float lips=zone(vec2(col.x,col.y),vec2(0.,-69.4),vec2(27.,8.5))*smoothstep(76.,89.,col.z);
        c=mix(c,vec3(.54,.054,.084),lips*1.36);
    }
    if(place==0 && time<5.16){
        c*=vec3(.93,.88,.84)+vec3(.25,.13,.05)*cos(pos.z*4.);
    }else if(place==1 || place==0){
        if(id==28 && pos.y<.95 && pos.z>.088 && pos.y>.23){
            vec2 p=pos.xy;
            float stain=length((p-vec2(-.085,.794))*vec2(8.5,5.1));
            stain=min(stain,length((p-vec2(.064,.84))*vec2(10.,7.53)));
            stain=min(stain,length((p-vec2(-.124,.633))*vec2(20.,6.6)));
            float grain=sin(79.*p.x+sin(28.*p.y)*3.)*.076+sin(144.*p.y-104.*p.x)*.036;
            float spread=smoothstep(14.86,17.33,time);
            float mask=(1.-smoothstep(-.05,.05,stain-spread+grain))*spread;
            mask=max(mask,step(.945,rand2(floor(p*240.)))*spread*(1.-smoothstep(.93,1.65,stain)));
            c*=mix(vec3(1.),vec3(.32,.43,.485),mask);
        }
        float rim=pow(1.-max(0.,dot(n,v)),2.);
        float window=max(0.,dot(n,normalize(vec3(.95,.44,.38))));
        vec3 blue=vec3(.26,.401,.645)+window*vec3(.38,.38,.38);
        blue+=surge*vec3(.265,.33,.41);
        float back=max(0.,dot(n,normalize(vec3(-.92,.1,-.28))));
        if(mat==1 || mat==5)blue+=vec3(.194,.086,.013);
        if(id!=15)c=c*blue+rim*vec3(.13,.21,.34)+vec3(.44,.19,.075)*back;
    }else{
        float screen=max(0.,dot(n,normalize(vec3(.37,-.44,.69))));
        if(id!=15)c=c*(vec3(.72,.81,.997)+vec3(.09,.18,.12)*screen)+vec3(.031,.084,.093)*screen;
    }
    return mat;
}
