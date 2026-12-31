uniform float volley;
uniform vec3 flare;
uniform vec3 pump;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id==60) {
        float reflection=.5+.5*sin(12.*n.x+1.24*n.y+1.9*sin(n.z*3.));
        float stripe=pow(max(dot(n,normalize(vec3(-.48,.02,.87))),0.),26.);
        c*=vec3(.83,.74,.64)+.25*n.y+.32*reflection+.07*cos(pos.y*173.);
        c+=vec3(.39,.27,.106)*stripe;
        return 0;
    }
    if(id==61){
        float rise=smoothstep(1.,5.8,pos.y);
        vec3 sun=vec3(1.,.56,.23)*.49*zone(pos.xy,vec2(.3,3.47),vec2(3.3,1.23));
        c=(.47*c+.53)*mix(vec3(1.06,.766,.55),vec3(.36,.51,.617),rise)+sun;
        return -1;
    }
    int mat=stagePaint(id,c,n,v,loc);
    if(cabin==0 && pos.y>1.01 && pos.y<1.027 && pos.z>.27 && pos.z<.62){
        float patch=zone(pos.xz,pump.xz,vec2(.109,.095))*exp(-14.*abs(pump.y-pos.y));
        patch+=zone(pos.xz,vec2(-.244,.508),vec2(.058,.067))+zone(pos.xz,vec2(-.151,.508),vec2(.059,.068));
        c*=1.-.62*patch;
    }
    return mat;
}
void paintedMain();
void main(){
    paintedMain();
    vec3 n=normalize(nor);
    float rim=pow(1.-abs(dot(n,normalize(eye-pos))),2.2);
    if(cabin==2) {
        float dusk=max(0.,dot(n,normalize(vec3(.27,.24,.61))));
        float fill=1.-smoothstep(.48,.91,dot(result,vec3(.27,.62,.11)));
        if(artist==1) result*=vec3(1.04,1.03,1.05)+vec3(.265,.189,.171)*dusk*fill;
        else result*=vec3(.96,.982,1.048)+vec3(.078,.049,.029)*dusk*fill;
        result+=rim*vec3(.16,.085,.044)*smoothstep(1.14,1.82,pos.y);
    }
    result+=vec3(.45,.24,.096)*volley/(1.+12.*dot(pos-flare,pos-flare));
}
#define main paintedMain
