uniform float glint;
uniform float pressure;
uniform float cablight;
uniform vec3 tip;
uniform float burst;
uniform float shine;
uniform float zoom;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id==60){
        float h=smoothstep(-.065,.58,pos.y/61.);
        float band=zone(pos.xy,vec2(-5.3,7.5),vec2(19.,9.5));
        vec3 light=mix(vec3(1.,.73,.48),vec3(.235,.382,.537),pow(h,.57));
        c=(.41*c+.59)*light+vec3(.19,.13,.048)*band;
        c+=vec3(.93,.71,.36)*(1.-smoothstep(2.86,2.95,length(pos.xy-vec2(-5.3,7.5))));
        return -1;
    }
    if(id==61) {
        c=vec3(1.,.09,.035)+vec3(.52,.24,.135)*max(0.,n.z)*glint;
        return -1;
    }
    if(id==62) {
        c=vec3(1.,.75,.32)+vec3(.25,.21,.186)*shine;
        return -1;
    }
    if(id==63) {
        c=mix(vec3(.652,.44,.397),vec3(1.05,1.012,.86),smoothstep(-.91,.61,dot(n,normalize(vec3(-.39,.82,.63)))));
        c+=.33*pow(max(0.,dot(n,normalize(vec3(.16,.58,.79)))),14.);
        return -1;
    }
    int finish=stagePaint(id,c,n,v,loc);
    if(cabin==0 && pressure>.5) {
        float rail=1.-smoothstep(.0001,.0006,pos.y);
        c*=1.-rail*(.4*zone(pos.xz,vec2(.059,.064),vec2(.084,.047))+.26*zone(pos.xz,vec2(.0,.01),vec2(.093,.128)));
        if(pos.z<.062 && pos.y<.14) c*=.75+.24*smoothstep(.0,.11,pos.y);
    }
    return finish;
}
void paintedMain();
void main(){
    paintedMain();
    vec3 n=normalize(nor);
    float rim=pow(1.-abs(dot(n,normalize(eye-pos))),2.3);
    if(cabin==2) {
        float fill=1.-smoothstep(.5,.96,dot(result,vec3(.3,.55,.15)));
        if(artist==1) result*=1.+fill*vec3(.128,.12,.119);
        result+=vec3(.148,.082,.027)*rim*smoothstep(1.,1.76,pos.y);
        if(cablight>.5) {
            result*=vec3(1.005,.96,.948);
            result+=vec3(.141,.074,.012)*fill*max(0.,dot(n,normalize(vec3(.65,-.62,.42))));
        }
    }
    if(burst>0.) result+=vec3(.49,.29,.12)*burst/(1.+8.*dot(pos-tip,pos-tip));
}
#define main paintedMain
