// Part 15 materials for the V4 light pass (see engine/light.glsl).
//   11   Gus's face and throat: the study's fit and blend with his own paint
//   15   the series eye: the Part 14 texture as painted, unlit
//   17   a suit: weave on the cloth chart, painted front over it by the key map
//   18   tie      19   paper crown and stones      -10   the room
uniform sampler2D key;
uniform vec3 mugA,mugB;
uniform vec4 restA,restB,restC,restD;

const vec3 TAN=vec3(.47,.50,.55);
const float TOP=TABLE_TOP;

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

int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id==-10){
        // The study's saloon light: slatted warmth across the walls, soft pools under things.
        float stripe=smoothstep(-.8,.65,sin(3.82*(pos.x+.28*pos.z-.32*pos.y)+.65));
        float wall=.77+.12*stripe+.095*n.y-.074*n.x+.095*n.z;
        c*=mix(vec3(.81,.8,.89),vec3(1.22,1.08,.94),stripe)*wall;
        if(abs(pos.y)<.002){
            float shadow=.62*zone(pos.xz,vec2(0.,TABLE_Z),vec2(TABLE_HALF*1.05,.52))
                        +.46*zone(pos.xz,vec2(0.,BENCH_Z),vec2(TABLE_HALF*.9,.34));
            c*=max(.22,1.-shadow);
        }
        if(abs(pos.y-TOP)<.001){
            float shadow=.53*zone(pos.xz,mugA.xz+vec2(.026,0.),vec2(.086,.061))
                        +.53*zone(pos.xz,mugB.xz+vec2(.026,0.),vec2(.086,.061));
            shadow+=restA.w*zone(pos.xz,restA.xz+vec2(.02,-.01),vec2(.085,.095))*exp(-14.*max(0.,restA.y-TOP-.03));
            shadow+=restB.w*zone(pos.xz,restB.xz+vec2(.02,-.01),vec2(.085,.095))*exp(-14.*max(0.,restB.y-TOP-.03));
            shadow+=restC.w*zone(pos.xz,restC.xz+vec2(.02,-.01),vec2(.085,.095))*exp(-14.*max(0.,restC.y-TOP-.03));
            shadow+=restD.w*zone(pos.xz,restD.xz+vec2(.02,-.01),vec2(.085,.095))*exp(-14.*max(0.,restD.y-TOP-.03));
            c*=max(.4,1.-shadow);
        }
        return -1;
    }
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
    if(id==18) return 2;
    if(id==19){
        // Paper: a soft sheen outside, the shade of its own hollow inside.  Stones keep theirs.
        vec3 l=normalize(vec3(-.5,.84,.64));
        c*=.92+.5*pow(max(0.,dot(normalize(l+v),n)),9.);
        if(tag<19.2 && !gl_FrontFacing) c*=vec3(.58,.5,.44);
        return 8;
    }
    return 0;
}
