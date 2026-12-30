uniform vec4 hunt;
uniform float morning;
uniform float lamp;
uniform float bang;
uniform vec3 carBody;
uniform vec3 fugitives;

float glowAt(vec3 p,vec3 o,float w) {
    vec3 v=(p-o)/w;
    return 1./(1.+dot(v,v));
}
vec3 warmAt(vec3 p,vec3 n) {
    vec3 d=vec3(.074,1.012,-.038)-p;
    float k=.4+.6*max(0.,dot(normalize(d),n));
    return lamp*vec3(1.44,.76,.305)*k/(1.+4.1*dot(d,d));
}
float pool(vec3 p) {
    if(hunt.w>.5) {
        vec2 q=vec2(p.x-hunt.x,(p.z-hunt.y)*.76);
        return hunt.z*(1.-smoothstep(.75,.97,length(q)));
    }
    float x=(p.x-hunt.x)+.25*(p.y-1.2)+.28*p.z;
    float r=length(vec2(x,(p.y-1.31)*.29));
    return hunt.z*(1.-smoothstep(.54,.68,r)+.13*exp(-r*r*.7));
}
vec3 searchlight(vec3 p,vec3 n) {
    return vec3(.47,.63,.82)*pool(p)*(.8+.2*n.y);
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id==60 || id==61) {
        if (morning>.5) c*=vec3(1.07,1.02,.945);
        else {
            c*=vec3(.54,.57,.72)+lamp*vec3(.445,.332,.171)+.45*searchlight(pos,n);
            if(id==61) c*=vec3(.85,.84,.77);
        }
        return -1;
    }
    if(id==65) { c=mix(c*vec3(.31,.39,.59),c*vec3(.93,.77,.67),step(.55,c.r));return -1; }
    if(id==66) { c*=vec3(1.,.80,.68)*(.42+.89*lamp);return -1; }
    if(id==64) { c*=vec3(.64,.64,.69)+.36*max(0.,n.y)+.37*max(0.,n.z);return -1; }
    if(id==68) {
        float fold=.95+.031*cos(pos.y*234.+2.*cos(pos.x*10.));
        c=vec3(.948,.947,.916)*(.64+.36*mapAt(cloth,pos.xy*2.3).r)*fold;
        return 2;
    }
    if(id==67) { c*=vec3(.78,.84,1.);return -1; }
    return stagePaint(id,c,n,v,loc);
}
void paintedMain();
void main(){
    paintedMain();
    int i=int(round(tag));
    vec3 n=normalize(nor);
    if(dot(n,eye-pos)<0.) n=-n;
    float bright=dot(result,vec3(.28,.57,.15));
    if(morning>.5) {
        if(cabin==2 && artist==2){
            if(i==5) result*=vec3(.83,.78,.73);
            result*=vec3(.78,.806,.85)+vec3(.32,.25,.13)*max(0.,dot(n,vec3(-.63,.46,.64)));
        }
        if(cabin==0 && i<40 && pos.y<.026){
            float d=zone(pos.xz,vec2(.18,.27),vec2(.46,.36));
            d+=zone(pos.xz,vec2(.82,.27),vec2(.20,.29))*.7;
            d+=zone(pos.xz,vec2(fugitives.x+.12,fugitives.y-.12),vec2(.46,.33));
            result*=vec3(1.)-vec3(.57,.47,.32)*min(1.,d);
        }
        return;
    }
    vec3 light=searchlight(pos,n);
    if(cabin==2) {
        vec3 key=vec3(.79,.776,.88)+.34*warmAt(pos,n)+.28*vec3(1.,.76,.54)*lamp*max(0.,n.z);
        if (artist==1) key*=mix(1.31,.95,smoothstep(.19,.70,bright));
        if (i==11 || i==12) key=max(key,vec3(1.06,.95,1.02));
        key*=.79+.21*lamp;
        result*=key+light*.81;
        result+=light*.043+vec3(.065,.085,.162)*smoothstep(.61,.98,1.-abs(dot(n,normalize(eye-pos))));
    }else if(i!=60 && i!=61 && i!=66 && i!=-1) {
        if(pos.z<-.77){
            result*=vec3(.565,.63,.86)+.24*vec3(.24,.25,.46)*max(n.y,0.);
            result+=light*vec3(.49,.57,.56);
        }else{
            result*=vec3(.65,.68,.88)+.71*warmAt(pos,n)+light;
            result+=.042*light;
        }
    }
    if(pos.z<-.75 && hunt.w>.5) result+=vec3(.12,.18,.28)*pool(pos);
    if(pos.z<-.71 && hunt.w<.5) {
        float beam=abs(pos.x-(hunt.x+(.9-hunt.x)*clamp(-pos.z*.056,0.,1.))-.25*(1.3-pos.y));
        result+=vec3(.085,.13,.17)*(1.-smoothstep(.25,.69,beam))*hunt.z;
    }
    result+=bang*vec3(.55,.365,.148)*glowAt(pos,vec3(.61,2.12,-.565),.52);
    vec3 hi=max(result-.78,vec3(0.));
    result=min(result,vec3(.78))+.235*(1.-exp(-hi/.26));
}
#define main paintedMain
