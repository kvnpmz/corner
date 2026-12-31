uniform float office;
uniform float outside;
uniform float ping;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    int surface=stagePaint(id,c,n,v,loc);
    if(cabin==0 && id!=-1){
        float slats=smoothstep(-.5,.18,sin(24.*(pos.y+.25*pos.x+.11*pos.z)));
        float shaft=smoothstep(-1.9,.2,pos.x+.23*pos.z);
        float wall=1.-smoothstep(-1.3,-.53,pos.z);
        float shadow=wall*office;
        c*=mix(vec3(1.),vec3(.78,.82,.89)+vec3(.24,.165,.081)*slats*(.41+.68*shaft),shadow);
        c+=vec3(.117,.071,.015)*exp(-4.3*length(pos-vec3(1.016,1.198,.623)))*office;
        float carpet=1.-smoothstep(.0,.25,abs(pos.y));
        float wash=.5+.5*sin(3.1*pos.z+1.6*pos.x);
        c*=1.-.19*carpet*(1.-outside)*wash;
        c+=outside*vec3(.084,.057,.021)*smoothstep(1.5,3.7,pos.y)*max(n.z,0.);
    }
    return surface;
}
void paintedMain();
void main(){
    paintedMain();
    if(cabin==2){
        vec3 n=normalize(nor);
        float rim=pow(1.-abs(dot(n,normalize(eye-pos))),2.7);
        result+=vec3(.96,.65,.29)*.117*rim;
        float face=smoothstep(1.397,1.575,pos.y);
        result+=(vec3(.041,.039,.046)+ping*vec3(.058,.089,.08))*face*(artist==1?1.:.18);
    }
}
#define main paintedMain
