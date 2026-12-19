// Hard Boiled. One light for three places: 0 the road seen from the coupe, 1 inside the moving
// bus, 2 the curb. The road, the trees and the late light are Part 17's. The bus, the curb, the
// eggs and the stranger's face are new here.
uniform float travel;
uniform float washScale;
uniform int place;
uniform vec3 sunDir;      // unit vector toward the sun in the frame being drawn
uniform mat3 castTurn;    // turns a normal so the series key light comes from that sun
uniform mat3 carTurn;     // the same for the coupe's paint
uniform float lamp;       // hazard lamps, 0 dark to 1 lit
uniform float shadeFlicker;
uniform vec4 blob0,blob1,blob2,blob3;  // xz and radius of the soft shadow under each figure, w its weight
uniform vec4 slab0,slab1;  // xz centre and half extents (z, x) of the bus and the coupe on the curb
uniform float slabTurn;   // heading of the coupe's slab in radians

float dapple(vec3 p){
    float lane=travel+p.z-1.6*p.x+.76*p.y;
    return smoothstep(-.48,.67,sin(.342*lane)+.43*sin(.967*lane)+.23*sin(.107*lane));
}
// Tree shadow through the bus windows. Broad crowns slide slowly, the leaves flicker fast.
float canopy(vec3 p){
    float lane=p.z+.55*p.y-.3*p.x;
    float crown=sin(.9*(lane+.19*travel))+.55*sin(2.3*(lane+.23*travel)+1.3)+.3*sin(.31*(lane+.27*travel));
    float leaves=sin(7.1*lane+1.9*travel)*sin(5.3*p.y+2.3*p.x-.83*travel);
    return smoothstep(-.55,.5,crown+shadeFlicker*.38*leaves);
}
// 1 where the sun comes in through a left-hand window of the bus and lands on p.
float windowSun(vec3 p){
    float t=(1.26-p.x)/max(sunDir.x,.08);
    vec3 h=p+sunDir*t;
    float bay=abs(fract((h.z+.40)/1.5)-.5)*1.5;
    float glass=smoothstep(.0,.07,.69-bay)*smoothstep(.90,.96,h.y)*(1.-smoothstep(1.72,1.79,h.y));
    return glass*step(p.x,1.2);
}
vec3 sky(vec3 d){
    float k=smoothstep(-.08,.44,d.y);
    vec3 glow=place==0?normalize(vec3(-.6,.24,-.7)):normalize(vec3(sunDir.x,.5*sunDir.y,sunDir.z));
    float sunlight=pow(max(0.,dot(d,glow)),6.);
    return mix(vec3(1.,.795,.635),vec3(.317,.569,.809),k)+sunlight*vec3(.48,.269,.085);
}
float under(vec2 p,vec4 slab,float turn){
    vec2 q=p-slab.xy;
    q=vec2(cos(turn)*q.x-sin(turn)*q.y,sin(turn)*q.x+cos(turn)*q.y);
    vec2 d=abs(q)-slab.wz;
    float edge=max(d.x,d.y);
    return 1.-smoothstep(-.25,.55,edge);
}
float ground(vec3 p){
    float s=0.;
    vec4 blobs[4]=vec4[4](blob0,blob1,blob2,blob3);
    vec2 lay=-normalize(sunDir.xz)*.16;
    for(int i=0;i<4;i++){
        vec2 d=(p.xz-blobs[i].xy-lay)/max(blobs[i].z,.01);
        s=max(s,blobs[i].w*exp(-dot(d,d)));
    }
    // The bus and the coupe throw their shade to the far side of the sun.
    vec2 away=-normalize(sunDir.xz)*.9;
    s=max(s,.62*under(p.xz-away,slab0,0.));
    s=max(s,.58*under(p.xz-.45*away,slab1,slabTurn));
    return s;
}
vec3 eggFace(vec3 base,vec3 rest) {
    // The study's landmark fit under a pale, clean-shaven, entirely bald painting.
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
    w*=1.-smoothstep(34.,56.,y);
    w*=1.-smoothstep(101.,121.,-y);
    w*=1.-smoothstep(450.,498.,v)*smoothstep(30.,54.,x);
    float lid=zone(vec2(x,y),vec2(30.,-3.),vec2(16.,4.7));
    w*=1.-smoothstep(.16,.62,lid);
    base*=vec3(1.015,1.006,.98);
    // One even skin over the whole scalp, in place of the painted hair and hairline.
    const vec3 PALE=vec3(.89,.665,.51);
    vec3 pores0=mix(vec3(1.),mapAt(skin,(rest.xy+vec2(.32,-.24)*rest.z)*.011),.3);
    vec3 bare=pores0*PALE;
    float crown=max(smoothstep(22.,46.,y),1.-smoothstep(4.,30.,z));
    crown=max(crown,smoothstep(50.,64.,x)*smoothstep(-52.,-34.,y));
    base=mix(base,bare,crown);
    // The painted brow gives way to the forehead above it, then a faint fair brow goes back.
    float line=arch+1.1-.075*(x-28.);
    float band=smoothstep(2.,8.,x)*(1.-smoothstep(62.,74.,x))*(1.-smoothstep(6.,11.5,abs(y-line-1.)))*smoothstep(30.,56.,z);
    vec3 above=mapAt(portrait,coord+vec2(0.,.058));
    art=mix(art,above,band);
    vec3 tone=mix(base,art*vec3(1.045,1.176,1.16),.94*w);
    // Keep the painting's light and shade, in his own pale colour.
    float lum=dot(tone,vec3(.3,.59,.11));
    tone=mix(tone,PALE*clamp(lum/.40,.5,1.22),.72);
    float brow=smoothstep(8.,14.,x)*(1.-smoothstep(43.,54.,x))*(1.-smoothstep(1.2,3.6,abs(y-line)))*smoothstep(50.,70.,z);
    tone=mix(tone,tone*.62+.38*vec3(.50,.36,.24),brow*.5);
    float cheek=zone(vec2(x,y),vec2(42.,-19.),vec2(19.,16.))*smoothstep(31.,57.,z);
    tone+=vec3(.085,.012,.008)*cheek;
    float temple=smoothstep(46.,72.,x)*smoothstep(6.,38.,z);
    tone*=mix(vec3(1.02,.99,.98),vec3(.86,.84,.86),temple);
    tone+=vec3(.056,.039,.011)*zone(vec2(x,y),vec2(3.,-75.),vec2(21.,4.))*smoothstep(70.,88.,z);
    tone*=1.-.27*zone(vec2(x,y),vec2(9.,-49.),vec2(6.,2.4))*smoothstep(72.,92.,z);
    float jaw=smoothstep(10.,70.,-y)*(1.-smoothstep(5.,50.,z));
    tone=mix(tone,tone*vec3(.88,.86,.87),jaw);
    float below=smoothstep(92.,115.,-y+max(0.,x-19.)*.82)*smoothstep(4.,34.,z);
    tone*=1.-.14*below;
    tone*=1.-.26*smoothstep(87.,114.,-y)*(1.-smoothstep(60.,91.,z));
    // The dome catches the light like a shell.
    float dome=smoothstep(40.,95.,y+.35*z);
    tone+=vec3(.045,.042,.038)*dome;
    float fraction=clamp((tag-31.)*2.5,0.,1.);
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
    vec3 neck=mapAt(skin,(rest.xy+vec2(.32,-.24)*rest.z)*.009);
    vec2 pores=vec2(rest.x*1.04+rest.z*.43,rest.y*.54-fraction*50.);
    neck=mix(neck,mapAt(skin,pores*.011),.62*throat);
    vec3 skinTint=mix(vec3(1.),neck,.3)*PALE;
    skinTint*=vec3(.96,.93,.96) + vec3(.154,.123,.103)*strap;
    skinTint*=1.-.054*side-.12*falloff;
    skinTint*=mix(vec3(1.),vec3(.80,.77,.79),jawShade);
    return mix(tone,skinTint,throat)*vec3(.86,.86,.87);
}
int stranger(int id,inout vec3 c,vec3 n,vec3 v) {
    c=eggFace(mapAt(tex,uv),col);
    float inside=(1.-smoothstep(95.,97.3,col.z))*(1.-smoothstep(2.4,4.,abs(col.y+69.8)))
                *(1.-smoothstep(15.,23.,abs(col.x)))*smoothstep(75.,86.,col.z);
    c=mix(c,vec3(.155,.056,.046),inside*smoothstep(.03,.24,speech));
    float warm=max(0.,dot(n,normalize(vec3(-.92,.49,.44))));
    float rim=pow(1.-clamp(dot(n,v),0.,1.),3.);
    float cold=max(0.,dot(n,vec3(.6,.39,-.69)));
    c=c*(vec3(.82,.77,.82)+vec3(.45,.32,.175)*warm)+rim*vec3(.116,.13,.17)+cold*c*vec3(.17,.26,.37);
    return 1;
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    float d=place==1?canopy(pos):(place==2?1.:dapple(pos));
    float sun=place==1?windowSun(pos)*d:d;
    if(id==-19){
        c=sky(-v)+.068*(c-.6);
        return -1;
    }
    if(id==-15){
        vec4 leaf=texture(tex,uv);
        if(leaf.a<.5) discard;
        c=col*leaf.rgb*(vec3(.77,.83,.88)+vec3(.51,.42,.29)*uv.y);
    }
    if(id==-11){
        c*=vec3(.70,.71,.83)+vec3(.39,.31,.2)*(place==0?d:.82);
        if(place==0){
            float occlusion=exp(-pow(abs(pos.x*.86),4.)-pow(abs(pos.z*.438),6.));
            c*=1.-.78*occlusion;
            vec2 tyre=vec2(abs(pos.x)-.865,min(abs(pos.z-1.17),abs(pos.z+1.255)));
            c*=1.-.63*exp(-dot(tyre*vec2(4.,2.8),tyre*vec2(4.,2.8)));
        }
        if(place==2)c*=1.-.72*ground(pos);
        c+=.06*smoothstep(.04,.3,-v.y)*vec3(1.,.77,.4);
    }
    if(id==-12)c*=(.88+.22*n.y-.19*n.x)*(.93+.12*d);
    if(id==-13){
        // Paving and kerb in late sun, with every figure and both vehicles grounded.
        c*=(vec3(.74,.75,.86)+vec3(.40,.32,.2)*max(0.,.35+.65*dot(n,sunDir)))*(1.-.66*ground(pos));
    }
    if(id==-21||id==-22){
        // Inside the bus: cool daylight from both sides, strip lamps overhead, sun on the left.
        float facing=max(0.,dot(n,sunDir));
        vec3 room=vec3(.60,.64,.73)*(.80+.2*n.y)+vec3(.13,.12,.10)*smoothstep(1.2,2.05,pos.y);
        room+=vec3(.07,.08,.10)*abs(n.x);
        // From the curb the cabin is a shaded room seen through its open doors.
        if(place==2){sun=0.;room*=.62;}
        c*=room+sun*(.25+.75*facing)*vec3(1.02,.80,.52);
        if(id==-22)c+=.05*sun*vec3(1.,.8,.5);
        // Worn floor under the seats and feet.
        if(pos.y<.02){
            float seats=smoothstep(.34,.5,abs(pos.x))*(1.-smoothstep(-.1,.5,abs(fract(pos.z/.75+.5)-.5)*.75-.1));
            c*=1.-.3*seats;
        }
        return -1;
    }
    if(id==-23){c=col*1.22;return -1;}
    if(id==-24||id==-25){
        // Coachwork and its dark glass, standing at the kerb.
        float facing=max(0.,dot(n,sunDir));
        if(id==-24){
            c*=vec3(.66,.69,.80)+vec3(.52,.43,.28)*facing+.10*n.y;
            c*=1.-.32*(1.-smoothstep(-.1,.75,pos.y));
            float rimLight=pow(1.-clamp(dot(n,v),0.,1.),3.);
            c+=vec3(.05,.06,.09)*rimLight;
        }else{
            vec3 R=reflect(-v,n);
            vec3 env=sky(normalize(vec3(R.x,abs(R.y)*.6+.08,R.z)));
            float fres=.18+.6*pow(1.-clamp(dot(n,v),0.,1.),2.);
            c=col*(.30+.25*facing)+env*fres;
        }
    }
    if(id==-26){
        c=col*(.22+1.5*lamp);
        return -1;
    }
    if(id==-27){
        vec4 sign=texture(tex,uv);
        c=col*sign.rgb*1.5+vec3(.012,.01,.008);
        return -1;
    }
    if(id==-28){
        // Eggs, paper and other small things: matte, soft, lit by the place.
        float facing=dot(n,sunDir);
        vec3 key=place==1?vec3(1.02,.80,.52)*sun:vec3(.50,.40,.25);
        vec3 room=place==1?vec3(.66,.69,.78):vec3(.76,.77,.86);
        c=col*mapAt(tex,uv)*(room*(.84+.16*n.y)+key*(.22+.78*smoothstep(-.35,.85,facing)));
        if(place==1 && col.b>.8 && col.g>.85)c=max(c,col*(.77+.12*n.y));
        c+=vec3(.05,.045,.04)*pow(max(0.,dot(n,normalize(sunDir+v))),14.);
        return -1;
    }
    if(id==-29){c=col;return -1;}
    if(id<=-10) {
        c=mix(c,sky(-v),smoothstep(29.,81.,length(eye-pos)));
        if(place==1)c=c*1.12+vec3(.035,.03,.02);
        return -1;
    }
    if(id>=40 && id<=59){
        coupePaint(id,c,carTurn*n,carTurn*v);
        if(id==41){
            float reflection=.5+.5*sin(pos.x*6.+travel*.216+pos.y*12.);
            c+=vec3(.032,.04,.067)*reflection;
        }else{
            c*=mix(vec3(.79,.80,.94),vec3(1.13,1.07,1.01),d);
            if(id==40)c+=vec3(.1,.085,.047)*smoothstep(.85,1.,sin(travel*.43+4.*pos.z+pos.x*3.))*max(n.y,0.);
        }
        return -1;
    }
    if(id==31||(id>=10 && id<30)){
        vec3 tn=castTurn*n,tv=castTurn*v;
        int kind=id==31?stranger(id,c,tn,tv):seated(id,c,tn,tv,loc);
        if(id==11 && artist==1){float mark=mapAt(skin,(col.xy+.43*col.z)*.013).r-1.;c*=(1.+.65*washScale*mark)/(1.+.65*mark);}
        if(id==15)return kind;
        if(id==31 && place==2)c*=vec3(.81,.845,.87);
        float w=artist==1?1.18:1.0;
        if(place==1){
            c*=w*mix(vec3(.80,.83,.95),vec3(1.14,1.07,.99),sun);
            if(id==17||id==22)c+=sun*vec3(.05,.034,.012);
        }else{
            float beam=smoothstep(.39,.92,sin(.51*travel+pos.x*6.2-pos.y*5.));
            c*=w*mix(vec3(.934,.947,1.01),vec3(1.061,1.03,1.014),d);
            if(place==0&&(id==17||id==22))c+=beam*vec3(.091,.061,.021);
        }
        return kind;
    }
    return 0;
}
