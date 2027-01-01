uniform float discharge;
uniform float booth;
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    int mat = stagePaint(id,c,n,v,loc);
    if (booth>.5 && cabin==0 && id!=-1) {
        float uplight = .5+.5*cos((pos.x-.01)*3.57);
        float shade = smoothstep(0.,2.35,pos.y);
        float lamps = (1.-smoothstep(1.4,2.68,abs(pos.z+2.31)))*smoothstep(1.13,2.91,pos.y);
        c *= mix(vec3(.67,.69,.82),vec3(1.05,1.04,1.01),shade);
        c += vec3(.175,.102,.046)*lamps*uplight;
    }
    return mat;
}
void paintedMain();
void main(){
    paintedMain();
    vec3 edge=normalize(eye-pos);
    float rim=pow(1.-clamp(abs(dot(edge,normalize(nor))),0.,1.),3.);
    if(cabin==2 && booth>.5){
        result+=rim*vec3(.126,.079,.052);
        result+=vec3(.026,.015,.006)*max(0.,normalize(nor).y);
    }
    if (booth<.5 && cabin==2) result=result*vec3(1.12,1.104,1.097)+vec3(.046,.035,.02);
    result+=vec3(.98,.59,.177)*discharge*exp(-2.7*length(pos-vec3(-.545,1.49,.797)));
}
#define main paintedMain
