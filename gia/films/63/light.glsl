uniform float place;
uniform float noon;
uniform vec4 lampAt;
uniform vec4 lampWay;
uniform float flash;
uniform float beams;
uniform float glow;
uniform vec3 beamAt;

const vec3 MUZZLE=vec3(-1.05,1.46,.34);
const vec3 DESK=vec3(0.,1.92,-.62);

float wrapped(vec3 n,vec3 l,float k){
    return clamp((dot(n,l)+k)/(1.+k),0.,1.);
}

float slats(vec2 q,vec4 pane,float tilt){
    vec2 a=smoothstep(pane.xy-.05,pane.xy+.05,q)*(1.-smoothstep(pane.zw-.05,pane.zw+.05,q));
    float f=fract((q.y+tilt*q.x)/.118);
    return a.x*a.y*smoothstep(.06,.20,f)*(1.-smoothstep(.60,.74,f));
}

float stripes(vec3 p,vec3 n){
    float back=slats(p.xy,vec4(-1.95,.30,.20,2.62),.16)*step(.7,n.z);
    float side=slats(p.zy,vec4(-1.75,.30,1.62,2.52),-.20)*step(.7,n.x);
    float low=slats(p.xz,vec4(-1.60,-1.95,1.10,1.50),.22)*step(.8,n.y);
    return back+side+.8*low;
}

vec3 spot(vec3 p,vec3 n,float soft){
    if(lampAt.w<=0.) return vec3(0.);
    vec3 d=p-lampAt.xyz;
    float l=max(length(d),.001);
    d/=l;
    float a=dot(d,lampWay.xyz);
    float cone=smoothstep(lampWay.w-.012,lampWay.w+.045,a);
    float halo=.20*smoothstep(lampWay.w-.30,lampWay.w,a);
    return lampAt.w*vec3(1.,.90,.66)*(cone+halo)*wrapped(n,-d,soft)/(1.+.22*l*l);
}

vec3 headlamps(vec3 p,vec3 n){
    float sum=0.;
    for(int i=-1;i<=1;i+=2){
        vec3 d=p-(beamAt+vec3(.671*float(i),0.,0.));
        if(d.z<.03) continue;
        vec2 r=vec2(d.x*.70,(d.y+.16*d.z)*1.05)/d.z;
        sum+=smoothstep(.80,.10,length(r))*(.35+.65*max(0.,dot(n,-normalize(d))))/(1.+d.z*d.z/14.);
    }
    return beams*sum*vec3(1.05,.90,.62);
}

vec3 flare(vec3 p){
    vec3 way=normalize(p-eye);
    float far=length(p-eye);
    vec3 sum=vec3(0.);
    for(int i=-1;i<=1;i+=2){
        vec3 q=beamAt+vec3(.671*float(i),0.,.02)-eye;
        float t=dot(q,way);
        if(far<t-.45) continue;
        float r=length(q-way*t);
        sum+=vec3(1.,.86,.58)*(.62*exp(-r*r/.030)+.20*exp(-r*r/.32));
    }
    return beams*sum;
}

vec3 mirror(vec3 n,vec3 v){
    vec3 r=reflect(-v,n);
    vec3 c=vec3(.52,.40,.24);
    float t=(-2.02-pos.x)/min(r.x,-.001);
    vec3 q=pos+r*t;
    if(q.z<-2.45){ t=(-2.45-pos.z)/min(r.z,-.001); q=pos+r*t; c=vec3(.60,.47,.29); }
    else{
        c+=.22*slats(q.zy,vec4(-1.75,.30,1.62,2.52),-.20);
        if(q.z>.44 && q.z<1.38 && q.y<2.12) c=vec3(.12,.30,.30);
        if(length(q.zy-vec2(.58,1.10))<.06) c=vec3(.95,.66,.20);
    }
    if(q.y<.92) c=vec3(.33,.20,.13);
    return mix(c*.62,vec3(.13,.17,.18),.45)+.05*smoothstep(.0,.35,fract(pos.z*.8+pos.y*.6)-.55);
}

int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    vec3 raw=c;
    if(id==80){
        c*=vec3(1.09,1.04,.98)+.06*max(0.,dot(n,stageSun));
        return -1;
    }
    if(id==63 || id==60 || id==65){
        float sun=stripes(pos,n);
        if(id==63) c*=contactShade(pos)*.94;
        vec3 l=stageCool+stageWarm*max(0.,dot(n,stageSun))+vec3(.42,.31,.13)*sun;
        if(id==65) l=l*.92+.06;
        c=c*l+raw*spot(pos,n,.10)+raw*flash*vec3(.85,.60,.28)/(1.+2.5*dot(pos-MUZZLE,pos-MUZZLE));
        return -1;
    }
    if(id==64){c=mirror(n,v);return -1;}
    if(id==67){c*=vec3(1.02,.99,.90);return -1;}
    if(id==61 || id==62 || id==66 || id==70 || id==72){
        float k=max(0.,dot(n,stageSun));
        vec3 l=stageCool*1.02+stageWarm*(.25+.75*k)+.05*n.y;
        if(place>.5 && place<1.5) l=vec3(.20,.19,.25)+vec3(2.10,1.72,1.18)*wrapped(n,normalize(DESK-pos),.25)/(1.+1.1*dot(pos-DESK,pos-DESK));
        l+=noon*vec3(.14,.18,.23);
        if(id==61) l=mix(l,min(l,vec3(.99,.97,.935)),noon);
        c*=l;
        float shine=pow(max(0.,dot(reflect(-v,n),normalize(stageSun+vec3(0.,.35,.25)))),id==66?10.:22.);
        if(id==62) c+=vec3(.24,.22,.18)*shine;
        if(id==66) c=c*1.18+vec3(.62,.46,.18)*shine+raw*vec3(.20,.13,.03);
        if(place<.5) c+=raw*spot(pos,n,.15)+raw*flash*vec3(.8,.55,.25)/(1.+2.5*dot(pos-MUZZLE,pos-MUZZLE));
        return -1;
    }
    if(id==73 || id==74){
        vec3 q=DESK-pos;
        float near=1./(1.+1.25*dot(q,q));
        float sash=fract(.95*pos.x+.57*pos.y-.42*pos.z);
        float sun=.43+.42*smoothstep(.13,.19,sash)*(1.-smoothstep(.85,.92,sash));
        c*=vec3(.24,.22,.30)+vec3(2.10,1.60,1.02)*wrapped(n,normalize(q),.20)*near+noon*vec3(1.24,1.19,.95)*sun;
        c+=noon*sun*vec3(.13,.122,.105);
        return -1;
    }
    if(id==76){
        vec2 q=(pos.xy-vec2(-.06,3.02))/vec2(.93,.99);
        float r=dot(q*vec2(.85,.75)-vec2(0.,-.10),q*vec2(.85,.75)-vec2(0.,-.10));
        c=mix(vec3(1.02,.74,.36),vec3(.74,.40,.17),smoothstep(.05,1.15,r));
        c*=.97+.03*sin(pos.x*52.);
        c=mix(c,c*vec3(.96,.90,.86)+.04,step(2.5,place));
        return -1;
    }
    if(id==77){
        vec3 way=normalize(pos-eye);
        float h=way.y;
        float cloud=mapAt(tex,vec2(way.x*1.3,h*5.)).r;
        if(place<2.5){
            c=mix(vec3(.10,.115,.27),vec3(.028,.040,.125),smoothstep(.16,.52,h));
            vec2 g=way.xy*46.,cell=floor(g);
            float luck=fract(sin(dot(cell,vec2(12.9898,78.233)))*43758.5453);
            vec2 at=vec2(fract(luck*17.),fract(luck*29.))*.6+.2;
            c+=vec3(.75,.80,.95)*step(.80,luck)*(1.-smoothstep(.03,.10,length(fract(g)-at)));
        }else{
            c=mix(vec3(1.04,.77,.42),vec3(.62,.73,.86),smoothstep(.33,.56,h));
            c+=vec3(.22,.23,.11)*exp(-36.*dot(way.xy-vec2(.07,.325),way.xy-vec2(.07,.325)));
            c+=vec3(.15,.17,.16)*(1.-smoothstep(.026,.028,length(way.xy-vec2(.07,.343))));
        }
        return -1;
    }
    if(id==75 || id==78 || id==79){
        c*=stageCool+stageWarm*max(0.,dot(n,stageSun));
        if(id==78) c*=contactShade(pos)*carShade(pos);
        c+=raw*headlamps(pos,n);
        vec2 w=pos.xy-vec2(-.06,3.02);
        if(id==75) c+=raw*vec3(.95,.55,.20)*glow*.34*exp(-dot(w,w)/2.6)*step(.5,n.y+n.z);
        if(id==78) c+=raw*vec3(.95,.55,.20)*glow*.55*exp(-pow((pos.x+.06)/1.1,2.)-pow((pos.z+3.4)/2.2,2.));
        c=stageFar(c);
        return -1;
    }
    return stagePaint(id,c,n,v,loc);
}

void paintedMain();

void main(){
    paintedMain();
    int id=int(round(tag));
    vec3 n=normalize(nor);
    if(dot(n,eye-pos)<0.) n=-n;
    if(cabin==2){
        if(id==3 && artist>=2){
            float k=dot(result,vec3(.30,.59,.11));
            result=vec3(.60,.47,.33)*(.06+2.5*k);
        }
        vec3 l=vec3(1.);
        if(place<.5){
            l=vec3(1.02,1.00,.97)+spot(pos,n,.35);
            if(artist==1) l*=mix(1.36,.98,smoothstep(.22,.60,dot(result,vec3(.30,.59,.11))));
            l+=flash*vec3(.9,.6,.28)*wrapped(n,normalize(MUZZLE-pos),.2)/(1.+3.*dot(MUZZLE-pos,MUZZLE-pos));
        }else if(place<1.5){
            vec3 q=DESK-pos;
            l=vec3(.52,.50,.60)+vec3(1.45,1.12,.72)*wrapped(n,normalize(q),.45)/(1.+.8*dot(q,q));
            l+=noon*vec3(.25,.32,.35);
        }else if(place<2.5){
            l=vec3(1.38,1.25,1.21)+vec3(.66,.49,.28)*wrapped(n,normalize(vec3(-.25,-.55,.80)),.4);
        }else l=vec3(1.46,1.28,1.01);
        if(id==15) l=mix(l,vec3(1.22,1.02,1.08),.85);
        if(id==-4 && place<.5) l=vec3(.91,.87,.86);
        result*=l;
    }
    if(place<.5 && id!=15){
        vec3 high=max(result-.74,0.);
        result=min(result,vec3(.74))+.27*(1.-exp(-high/.34));
    }
    if(place>1.5) result+=flare(pos)*(place>2.5?.55:1.);
}
#define main paintedMain
