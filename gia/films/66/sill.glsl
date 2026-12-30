uniform float hall;
uniform float bang;
uniform float leaf;
uniform float warning;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    int surface=stagePaint(id,c,n,v,loc);
    if(cabin==0 && id!=-1 && hall>.5) {
        float inside=smoothstep(-.2,.24,pos.x);
        float amber=.21*exp(-5.8*abs(pos.x))*(1.-smoothstep(-.17,1.46,pos.y));
        float under=exp(-abs(pos.y)*15.-abs(pos.z+.64)*5.)*smoothstep(-.018,.18,pos.x);
        c*=mix(vec3(.875,.96,1.048),vec3(1.04,.976,.926),inside);
        c+=vec3(1.,.58,.24)*(.46*under+.22*amber);
    }
    return surface;
}
void paintedMain();
void main(){
    paintedMain();
    vec3 n=normalize(nor);
    float edge=pow(1.-abs(dot(normalize(eye-pos),n)),3.);
    if(cabin==2 && hall>.5) {
        float inside=smoothstep(-.2,.22,pos.x);
        vec3 bounce=mix(vec3(.39,.63,1.),vec3(1.,.65,.31),inside);
        float value=dot(result,vec3(.28,.57,.15));
        result+=edge*bounce*.103;
        result*=mix(vec3(1.045,1.052,1.085),vec3(1.01,.996,.981),inside);
        result+=bounce*(.024+.012*max(n.y,0.))*(1.-value);
    }
    if(leaf>.5 && pos.z>.001 && pos.z<.003) result*=vec3(.998,.986,.954);
    if(warning>0.) {
        vec3 delta=pos-vec3(.044,.145,.171);
        float fall=exp(-6.5*length(delta));
        float line=exp(-abs(pos.x)*43.-abs(pos.y)*5.-abs(pos.z-.13)*1.9);
        result+=warning*vec3(1.,.054,.009)*(.93*fall+.85*line);
    }
    result+=vec3(.77,.42,.135)*bang/(1.+2.*length(pos-vec3(2.16,1.14,0.)));
}
#define main paintedMain
