// The Deluxe. One light for the cabin of the coupe, the bay around it and the old street outside.
uniform float gloom;      // 0 daylight, 1 buried in foam
uniform float sweepZ;     // how far back the returning daylight has reached, car metres
uniform float churn;      // how hard the rollers chop the light
uniform float phase;      // slow angle of that chopping, radians
uniform float dusk;       // 0..1 the gantry stands between the windows and the day
uniform vec4 cover;       // foam on the windscreen, left, right and rear glass
uniform vec4 rinse;       // clean water over the same four
uniform vec4 gapAt;       // the last clear spot on the right window: z, y, radius, on
uniform vec4 knock;       // z, y, strength of a fist on the right window
uniform vec4 bonnet;      // foam on the bonnet from z on, rinse 0..1, gloss 0..1, roller shade
uniform float flow;       // seconds, for foam that creeps
uniform vec3 radio;       // the glow of the radio's dial
const vec3 SUN=vec3(.5,.7,-.45);
const vec3 PINKF=vec3(1.,.56,.75),SKYF=vec3(.50,.80,1.),LEMONF=vec3(1.,.90,.52);

vec3 cabinLight(vec3 p){
    float back=smoothstep(sweepZ-.15,sweepZ+.15,p.z+.10*p.x);
    float g=gloom*(1.-back);
    float a=.5+.5*sin(p.z*6.1+p.y*3.4-p.x*2.1+phase);
    float b=.5+.5*sin(p.y*7.7-p.z*3.6+.37*phase+1.6*sin(p.x*3.1+phase*.21));
    vec3 dye=mix(mix(vec3(1.,.76,.83),vec3(.72,.88,1.),smoothstep(.2,.8,a)),vec3(1.,.94,.74),.42*b*b);
    float chop=1.-churn*.30*smoothstep(.55,.95,.5+.5*sin(p.z*9.+p.y*2.+2.3*phase));
    vec3 day=vec3(1.05,1.02,.97)*(.93+.10*smoothstep(-.6,.6,p.z));
    vec3 under=dye*.74*chop;
    float edge=gloom*back*(1.-smoothstep(sweepZ+.10,sweepZ+.75,p.z+.10*p.x));
    vec3 d=p-vec3(0.,.746,.40);
    return mix(day,under,g)+vec3(.34,.25,.13)*edge+radio*exp(-dot(d,d)*55.);
}
vec3 view(vec2 shift){
    ivec2 top=textureSize(coupeView,0)-1;
    return texelFetch(coupeView,clamp(ivec2(gl_FragCoord.xy+shift),ivec2(0),top),0).rgb;
}
// Painted suds. band runs through pink, blue and lemon, lamp is the light behind them.
vec3 suds(vec2 q,float band,float lamp){
    float big=texture(key,q*.83+vec2(.002,-.006)*flow).r;
    float small=texture(key,q*2.1+vec2(.31,.17)-vec2(.003,.012)*flow).r;
    float patchy=texture(key,q*.37+.19).g;
    float b=fract(band+.55*patchy);
    vec3 dye=mix(PINKF,SKYF,smoothstep(.22,.42,b));
    dye=mix(dye,LEMONF,smoothstep(.55,.74,b));
    dye=mix(dye,PINKF,smoothstep(.90,1.,b));
    dye=mix(dye,vec3(1.,.975,.965),.30+.30*smoothstep(.45,.7,big));
    return dye*(.40+.62*big+.42*small)*lamp;
}
int pane(inout vec3 c,vec3 n,vec3 v){
    int k=pos.x>0.?1:2;
    if(abs(pos.x)<.60 && pos.z<-.62)k=3;
    if(pos.z>.16 && abs(n.x)<.60 && abs(n.y)>.35)k=0;
    vec2 q=vec2(pos.z,pos.y);
    float s=(.53-pos.z)/1.42,fall=(1.275-pos.y)/.30;
    if(k==0){q=vec2(pos.x,1.2*(.95-pos.z));s=(.92-pos.z)/.68;fall=(pos.z-.22)/.70;}
    if(k==3){q=pos.xy;s=(-.78-pos.z)/.88;fall=(1.34-pos.y)/.28;}
    float hit=0.;
    if(k==2 && knock.z>0.){
        vec2 d=q-knock.xy;
        hit=knock.z*exp(-dot(d,d)*95.);
        q+=d*hit*.55;
    }
    float ragged=texture(key,q*.9).b-.5;
    float thread=texture(key,vec2(q.x*1.7+.11,.37)).b-.5+.6*(texture(key,vec2(q.x*4.3,.71)).b-.5);
    float here=smoothstep(0.,.12,cover[k]);
    float front=cover[k]*1.56-s-.24+(.55*ragged+.34*thread*(1.-fall*.4))*here;
    float body=smoothstep(0.,.045,front)*here;
    if(k==2 && gapAt.w>0.){
        float d=length((vec2(pos.z,pos.y)-gapAt.xy)*vec2(1.,1.22))+.16*ragged+.05*thread;
        body*=smoothstep(gapAt.z-.012,gapAt.z+.018,d);
        front=min(front,.02+3.*(d-gapAt.z));
    }
    float clear=smoothstep(0.,.13,rinse[k]*1.75-fall-.28+.95*thread+.3*ragged);
    body*=1.-clear;
    float film=max(smoothstep(.02,.4,cover[k]),0.)*(1.-smoothstep(.93,1.,rinse[k])*.7);
    vec2 wob=(texture(key,q*1.6+vec2(0.,.05)*flow*(1.+3.*clear)).rg-vec2(.42,.5))*film;
    vec3 see=view(wob*vec2(26.,34.));
    float rim=pow(1.-clamp(dot(n,v),0.,1.),3.);
    vec3 clean=see*vec3(.965,.975,.985)+vec3(.030,.034,.040)*(.4+rim);
    float bead=smoothstep(.70,.76,texture(key,q*1.23+.4).r)*film*(1.-body);
    clean+=vec3(.20,.21,.22)*bead*(1.-.6*dusk);
    float lamp=mix(1.14,.84,dusk);
    float bars=.5+.5*sin((k==0?q.x*15.:q.x*21.)+3.1*phase+1.3*sin(q.y*9.+phase));
    lamp*=1.-churn*.32*smoothstep(.45,.85,bars);
    vec3 lather=suds(q,front*.55+.05*flow,lamp*(1.+.8*hit));
    lather*=mix(.80,1.,smoothstep(0.,.10,front));
    c=mix(clean,lather,body*.97);
    return -1;
}
vec3 strokes(vec3 c,vec3 n){
    vec2 u=uv*vec2(30.,104.);
    float brush=mapAt(tex,uv*6.7).r;
    vec2 cell=floor(u+vec2(.67,.94)*brush);
    vec3 p3=fract(vec3(cell.xyx)*vec3(.1031,.103,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    float a=fract((p3.x+p3.y)*p3.z);
    float k=smoothstep(.13,.8,a+.75*(brush-1.));
    c*=mix(vec3(.95,.826,.97),vec3(1.025,1.063,.917),k)*(.765+.235*brush);
    return c+.045*smoothstep(.73,.94,a)*smoothstep(.5,.88,n.y);
}
bool inCabin(){return pos.z<.95 && pos.z>-2.1 && pos.y<1.415 && abs(pos.x)<.875;}

int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    // The printed shirts, in the same light as the men who wear them.
    if(id==-21 || id==-22){
        c=seriesShirt(id==-21);
        float warm=max(0.,dot(n,normalize(vec3(-.92,.49,.44))));
        float rim=pow(1.-clamp(dot(n,v),0.,1.),3.);
        c=c*(vec3(.80,.77,.83)+vec3(.42,.31,.18)*warm)+rim*vec3(.10,.11,.14);
        c*=cabinLight(pos);
        return -1;
    }
    if(id<=-10){
        vec3 sunDir=normalize(SUN);
        float k=max(0.,dot(n,sunDir));
        if(id==-11 || id==-12){
            float lit=smoothstep(-1.1,1.,pos.y*.8+1.3*sin(pos.z*.41+pos.x*.23)+.9);
            float dab=.5+.5*sin(pos.z*15.+pos.y*8.+1.5*sin(pos.y*12.-pos.z*6.+pos.x*5.));
            c*=(vec3(.60,.61,.70)+vec3(.74,.56,.33)*(.22+.95*k)*lit)*(.95+.05*smoothstep(0.,.6,dab));
            if(id==-12 && abs(pos.x)<2.3 && pos.z<7.)c*=vec3(.50,.52,.60);
            c=mix(c,vec3(.92,.80,.68),.40*smoothstep(7.,34.,length(eye-pos)));
            return -1;
        }
        if(id==-13){
            float open=max(0.,-n.x)*.30+max(0.,n.y)*.16+max(0.,-n.z)*.20;
            float deep=1.-.20*smoothstep(1.9,3.1,pos.y);
            c*=(vec3(.68,.71,.80)+vec3(1.,.90,.74)*open)*deep;
            float drip=.5+.5*sin(pos.y*31.+7.*sin(pos.z*4.));
            c*=.965+.035*drip;
            return -1;
        }
        if(id==-14){
            float sheen=pow(max(0.,dot(reflect(-v,n),normalize(vec3(-.55,.75,-.35)))),9.);
            float root=smoothstep(.0,.7,uv.x);
            c*=(vec3(.50,.53,.62)+vec3(.55,.50,.42)*max(0.,dot(n,normalize(vec3(-.6,.6,-.5)))))*(.50+.62*root);
            c+=sheen*vec3(.16,.17,.18);
            return -1;
        }
        if(id==-15){c=texture(tex,uv).rgb*col*(col.r+col.g+col.b>2.9?1.04:1.9);return -1;}
        if(id==-16){c=col*1.05;return -1;}
        return -1;
    }
    if(id==31 || id==32){                       // Terry's cap, whiskers and apron, out in the day
        if(id==32)c=texture(tex,uv).rgb;
        float k=max(0.,dot(n,normalize(vec3(-.35,.75,-.35))));
        float bounce=max(0.,n.x);
        c*=vec3(.74,.73,.79)+vec3(.46,.38,.26)*k+vec3(.14,.12,.10)*bounce;
        return -1;
    }
    if(id==33){                                 // printed paper
        c=texture(tex,uv).rgb*(.90+.10*n.y+.08*dot(n,v));
        c*=cabinLight(pos)*.98;
        return -1;
    }
    if(id==34){c*=(.84+.12*n.y+.10*dot(n,v))*cabinLight(pos);return -1;}
    if(id==35){c=texture(tex,uv).rgb*1.12;return -1;}
    if(id>=40 && id<=59){
        if(id==41)return pane(c,n,v);
        coupePaint(id,c,n,v);
        if(id==40)c=strokes(c,n);
        if(inCabin()){c*=cabinLight(pos);return -1;}
        float shade=bonnet.w*(1.-smoothstep(.2,1.2,abs(pos.z-1.4)));
        c*=mix(vec3(1.03,1.01,.99),vec3(.56,.57,.68),shade);
        float gloss=bonnet.z*pow(max(0.,dot(reflect(-v,n),normalize(vec3(-.25,.62,.74)))),14.);
        c+=vec3(1.,.93,.86)*gloss*.62;
        float edge=texture(key,pos.xz*.8).b-.5,run=texture(key,vec2(pos.x*1.9,.23)).b-.5;
        float on=smoothstep(-.02,.05,pos.z-bonnet.x+.55*edge)*step(.05,n.y+.3);
        on*=1.-smoothstep(0.,.10,bonnet.y*2.1-(2.3-pos.z)/1.4-.35+.9*run);
        c=mix(c,suds(pos.xz*.9,pos.z*.6+.05*flow,mix(1.05,.55,shade)),on*.96);
        if(bonnet.z>0. && id==40){
            float bead=smoothstep(.70,.75,texture(key,pos.xz*1.7).r)*smoothstep(.4,.8,n.y)*(1.-on);
            c+=bonnet.z*bead*vec3(.16,.15,.16);
        }
        return -1;
    }
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==15)return mat;                   // the series paints its eyes unlit
        if(cabin==3){
            c*=vec3(1.10,1.06,1.0);
            return mat<0?-1:mat;
        }
        c*=cabinLight(pos)*(artist==1?1.+.24*gloom:1.);        // a soft bounce for his darker skin
        return mat;
    }
    return 0;
}
