uniform float shop;
uniform float flash;
uniform float signal;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    int surface=stagePaint(id,c,n,v,loc);
    if(shop>0. && cabin==0 && id!=-1) {
        float stock=smoothstep(1.42,1.77,abs(pos.z-.39));
        float pool=exp(-1.7*length(pos-vec3(0.,1.07,.68)));
        c*=mix(vec3(1.),vec3(.69,.695,.78),stock);
        c+=vec3(1.,.57,.24)*.081*pool;
    }
    return surface;
}
void paintedMain();
void main(){
    paintedMain();
    vec3 n=normalize(nor);
    float rim=pow(1.-clamp(abs(dot(n,normalize(eye-pos))),0.,1.),3.);
    if(cabin==2) {
        vec3 warm=vec3(1.,.704,.392);
        if(shop>0.){
            vec3 tint=mix(vec3(.33,.81,.88),warm,smoothstep(-.27,.28,pos.x));
            result+=rim*tint*.125;
            float lift=artist==0?.019:(artist==1?.066:.103);
            result+=lift*warm*(1.-result)*smoothstep(1.29,1.63,pos.y);
            result+=vec3(.09,.043,.023)*signal*exp(-8.*length(pos-vec3(-.34,1.29,.38)));
        } else {
            result+=rim*warm*.112;
        }
    }
    if(flash>0.) result+=flash*vec3(.91,.59,.225)*exp(-2.66*length(pos-vec3(-.337,1.455,.727)));
}
#define main paintedMain
