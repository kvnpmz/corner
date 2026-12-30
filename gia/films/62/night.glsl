uniform float lamp,flash,screen,dial,beams,scope,open;
uniform vec3 scopeAim;

const vec3 LANTERN=vec3(-.94,2.29,-.165);
const vec3 HALL=vec3(6.75,1.75,2.6);
const vec3 PHONE=vec3(0.,1.03,.64);
const vec3 DIAL=vec3(0.,.78,.33);

float turned(vec3 n,vec3 l,float wrap){
    return clamp((dot(n,l)+wrap)/(1.+wrap),0.,1.);
}

float near(vec3 p,vec3 from,float reach){
    vec3 d=from-p;
    return 1./(1.+dot(d,d)/(reach*reach));
}

vec3 headlights(vec3 p,vec3 n){
    float sum=0.;
    for(int i=-1;i<=1;i+=2){
        vec3 d=p-vec3(.61*float(i),.66,2.16);
        if(d.z<.02)continue;
        vec2 r=vec2(d.x*.82,(d.y-.10*d.z)*.72)/d.z;
        float cone=smoothstep(.74,.16,length(r));
        sum+=cone*turned(n,-normalize(d),.35)/(1.+d.z*d.z/90.);
    }
    return beams*sum*vec3(.80,.72,.56);
}


vec3 onPeople(vec3 p,vec3 n,bool skin,bool eyes){
    if(p.z>3.)return vec3(.19,.23,.38)*mix(.4,1.,beams)+headlights(p,n)*.92;
    vec3 lit=vec3(.50,.53,.70)+vec3(.66,.48,.24)*turned(n,normalize(vec3(-.55,.62,.56)),.35);
    vec3 dark=vec3(.31,.35,.53)+vec3(.05,.06,.08)*n.y;
    vec3 l=mix(dark,lit,lamp);
    float away=1.-.62*lamp;
    l+=away*screen*vec3(.80,.92,1.06)*turned(n,normalize(PHONE-p),.42)*near(p,PHONE,.95);
    l+=away*dial*vec3(.62,.31,.10)*turned(n,normalize(DIAL-p),.30)*near(p,DIAL,.55);
    l+=beams*vec3(.74,.65,.50)*turned(n,normalize(vec3(0.,.05,1.)),.40);
    l+=flash*vec3(.95,.62,.28)*turned(n,normalize(vec3(-.94,1.62,-.16)-p),.3);
    float well=max(lamp,.85*beams);
    if(eyes)return min((l+.10*(1.-lamp)*vec3(1.,.6,.3))*mix(vec3(1.70,1.32,1.12),vec3(1.42,1.18,1.04),well),vec3(1.28,1.10,1.08)+flash);
    if(skin){
        l+=(1.-well)*vec3(.09,.05,.005);
        l*=artist==1?mix(1.52,1.12,well):mix(1.36,1.,well);
        l=min(l,vec3(1.20,1.16,1.22)+flash);
    }
    return l;
}

vec3 onThings(vec3 p,vec3 n){
    vec3 l=vec3(.19,.23,.39)*(.86+.14*n.y);
    vec3 d=LANTERN-p;
    float far=dot(d,d);
    l+=lamp*vec3(1.50,1.17,.74)*turned(n,normalize(d),.22)/(1.+far/8.5);
    l+=screen*vec3(.42,.50,.62)*turned(n,normalize(PHONE-p),.35)*near(p,PHONE,.26);
    l+=dial*vec3(.70,.34,.10)*turned(n,normalize(DIAL-p),.35)*near(p,DIAL,.20);
    l+=headlights(p,n);
    if(p.z<2.1)l+=beams*vec3(.42,.35,.26)*turned(n,normalize(vec3(0.,.15,1.)),.35)*near(p,vec3(0.,1.,.6),1.3);
    l+=flash*vec3(.86,.54,.25)*turned(n,normalize(vec3(-.94,1.66,-.16)-p),.3)*near(p,vec3(-.94,1.66,-.16),1.1);
    l+=vec3(.52,.32,.13)*turned(n,normalize(vec3(6.2,2.3,2.6)-p),.5)*near(p,vec3(6.4,2.3,2.6),.9);
    l+=open*vec3(1.05,.68,.30)*turned(n,normalize(HALL-p),.30)*near(p,HALL,.85);
    return l;
}

float glasses(){
    vec3 ahead=normalize(scopeAim-eye);
    vec3 right=normalize(cross(ahead,vec3(0.,1.,0.)));
    vec3 above=cross(right,ahead);
    vec3 d=pos-eye;
    vec2 q=vec2(dot(d,right),dot(d,above))/dot(d,ahead);
    float a=length(q-vec2(-.0235,0.)),b=length(q-vec2(.0235,0.));
    float r=min(a,b);
    return (1.-smoothstep(.0560,.0585,r))*(1.-.42*smoothstep(.030,.058,r));
}

int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id==60){c=mix(vec3(.10,.12,.18),vec3(1.65,1.30,.74),lamp);return -1;}
    if(id==61){c*=vec3(.86,.80,.74);return -1;}
    if(id==62){c*=vec3(.62,.70,.86);return -1;}
    if(id==63){c*=.10+1.02*screen;return -1;}
    if(id==64){c*=1.3;return -1;}
    if(id==68){c*=vec3(1.02,.94,.84);return -1;}
    if(id==70){c*=.16+1.05*dial;return -1;}
    if(id==69){
        float shine=pow(max(0.,dot(reflect(-v,n),normalize(vec3(-.55,.55,-.62)))),18.);
        c=c*1.25+.34*shine*vec3(1.,.86,.60);
        return -1;
    }
    if(id==65 || id==66 || id==67 || id==71) return -1;
    return stagePaint(id,c,n,v,loc);
}

void paintedMain();

void main(){
    paintedMain();
    int id=int(round(tag));
    vec3 n=normalize(nor);
    if(dot(n,eye-pos)<0.)n=-n;
    bool glows=id==60 || id==61 || id==63 || id==64 || id==68 || id==70 || id==-1;
    bool folk=cabin!=2 && pos.z>3.8 && pos.z<9.6 && pos.x>-3.1 && pos.x<4.6 && pos.y>.14;
    float way=length(pos-eye);
    if(id==71 || id==65 || id==66){
        vec3 daylight=vec3(1.03,.97,.87);
        vec3 shade=vec3(.85,.87,.99);
        result*=mix(shade,daylight,max(lamp,beams))*(.93+.07*abs(n.z));
    }else if(cabin==2){
        result*=onPeople(pos,n,id==11 || id==1 || id==5,id==15);
    }else if(id==41){
        vec3 through=vec3(0.);
#ifdef COUPE
        if(coupeTransmission>0.){
            float rim=pow(1.-clamp(dot(n,normalize(eye-pos)),0.,1.),3.);
            through=texelFetch(coupeView,ivec2(gl_FragCoord.xy),0).rgb*vec3(.96,.969,1.)*coupeTransmission*(1.-.55*rim);
        }
#endif
        result=(result-through)*mix(.20,.48,lamp)+through;
    }else if(!glows){
        result*=onThings(pos,n);
        if(folk)result*=mix(.24,1.,beams);
        if(id==67)result=mix(vec3(.030,.037,.078),result,beams);
    }
    if(cabin!=2 && id!=-1)result=mix(result,vec3(.045,.058,.125),.66*smoothstep(9.,48.,way));
    if(scope>.5)result=mix(vec3(.040,.036,.052),result,glasses());
}
#define main paintedMain
