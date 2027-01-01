uniform float salon;
uniform float silver;
uniform float flare;
uniform float glow;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    int mat=stagePaint(id,c,n,v,loc);
    if(cabin==0 && salon>.5 && id!=-1){
        float back=smoothstep(.29,.79,-pos.z);
        vec2 delta=vec2(min(abs(abs(pos.x)-.96),abs(abs(pos.x)-2.2)),pos.y-2.11);
        float lamp=exp(-5.1*length(delta));
        float slats=smoothstep(.7,.97,cos((pos.x*.39+pos.y)*21.0));
        c*=mix(vec3(1.),vec3(.67,.71,.76)+vec3(.102,.08,.061)*slats,back);
        c+=back*lamp*vec3(.41,.23,.073);
    }
    return mat;
}
void scenePainted();
void main(){
    scenePainted();
    vec3 v=normalize(eye-pos);
    float edge=pow(1.-abs(dot(normalize(nor),v)),3.);
    if(cabin==2 && salon>.5) {
        result*=vec3(1.027,1.017,1.022);
        result+=edge*vec3(.099,.067,.038);
    }
    if(silver>.5 && pos.z<.861){
        float a=pos.x-.56*(pos.y-1.2);
        float glint=smoothstep(.131,.138,abs(a))*(1.-smoothstep(.154,.19,abs(a)));
        result=result*vec3(.893,.968,1.02)+vec3(.023,.048,.064)+glint*vec3(.097,.126,.141);
    }
    result+=vec3(.92,.58,.218)*flare*exp(-4.55*length(pos-vec3(-.281,1.836,-.093)));
    result+=glow*vec3(.075,.045,.014)*edge;
}
#define main scenePainted
