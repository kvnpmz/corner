uniform float memory;
int episode(int id, inout vec3 c,vec3 n,vec3 v,vec3 loc){
    int mat=stagePaint(id,c,n,v,loc);
    if(cabin==0 && id<10 && memory<.5){
        float outside=smoothstep(1.6,3.1,length(pos.xz));
        float shafts=.5+.5*sin(pos.z*2.8+1.7*pos.y+1.4*pos.x);
        c*=mix(vec3(1.),mix(vec3(.70,.78,.93),vec3(.98,.93,.96),smoothstep(.33,.63,shafts)),outside);
    }
    return mat;
}
void paintedMain();
void main(){
    paintedMain();
    vec3 n=normalize(nor);
    float rim=pow(1.-abs(dot(normalize(eye-pos),n)),3.);
    if(cabin==2) {
        float warm=smoothstep(-.5,.76,dot(n,normalize(vec3(.35,.55,.25))));
        vec3 spill=mix(vec3(.45,.66,1.),vec3(1.,.68,.37),warm);
        result+=rim*spill*.137;
        if(artist==1) {
            result*=vec3(1.068,1.042,1.024);
            result+=spill*.056*(1.-result);
        }
        else result+=spill*.017;
    }
    if(memory>.5 && cabin!=2){
        result*=vec3(.79,.87,1.07);
        result+=vec3(.046,.068,.109)*smoothstep(.13,.165,pos.z);
    }
}
#define main paintedMain
