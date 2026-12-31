uniform float lift;
uniform float surge;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id==17 && artist==2 && cabin==2) {
        c=vec3(.20,.51,.49)*(.86+.14*mapAt(cloth,col.xy*2.).r)*clamp(col.z,.42,1.12);
        c*=1.-.23*exp(-abs(loc.x+.027)*120.);
        return 2;
    }
    if(id==17 && artist>2 && cabin==2) {
        float weave=mapAt(cloth,col.xy*2.3).r;
        c=vec3(.112,.108,.134)*(.64+.36*weave)*clamp(col.z,.46,1.15)*1.16*(.97+.042*cos(235.*pos.y));
        return 2;
    }
    if(id==61) {
        float ink=texture(tex,clamp(uv,.002,.998)).r;
        float weave=(.965+.045*cos(235.*pos.y))*(1.-.21*pow(2.*abs(uv.x-.5),2.));
        vec3 base=vec3(.055,.051,.062)*weave;
        c=mix(base,vec3(.78,.72,.64),smoothstep(.26,.875,ink));
        return 2;
    }
    int mat=stagePaint(id,c,n,v,loc);
    if(cabin==0 && id!=-1) {
        if(lift>.5) {
            c+=vec3(1.,.48,.13)*.29*exp(-4.3*length(vec3(abs(pos.x)-.68,pos.y-1.71,pos.z+1.14)));
            c*=.88+.12*smoothstep(0.,.6,pos.y);
        } else {
            c*=.9+.10*smoothstep(.4,1.7,pos.y);
            c*=.94+.06*cos(21.*pos.y+pos.x*5.);
        }
    }
    return mat;
}
void glazed();
void main(){
    glazed();
    vec3 n=normalize(nor);
    float rim=pow(1.-abs(dot(normalize(eye-pos),n)),3.);
    if(cabin==2) {
        vec3 light=mix(vec3(.39,.82,.95),vec3(1.,.6,.18),lift);
        result+=light*rim*.121;
        result+=vec3(.98,.71,.51)*.042*max(0.,dot(n,normalize(vec3(-.42,.71,.7))));
        if(lift>.5) result*=vec3(1.05,.962,.86);
        if(artist==2 && lift<.5) result*=vec3(.96,1.,1.034);
    }
    if(lift>.5){
        result+=vec3(.125,.055,.023)*smoothstep(1.77,2.7,pos.y);
        result+=vec3(.18,.124,.06)*surge;
    }
}
#define main glazed
