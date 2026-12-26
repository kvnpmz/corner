uniform float flash;
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if(id>=40 && id<=59) return coupePaint(id,c,n,v);
    vec3 sun=normalize(vec3(-.48,.78,.37));
    float diffuse=max(0.,dot(n,sun));
    float rim=pow(1.-max(0.,dot(n,v)),2.);
    if(id>=10 && id<30) {
        int mat=seated(id,c,n,v,loc);
        if(id==11 && artist==1)c*=vec3(1.10,1.16,1.19);
        if(id!=15) {
            c*=vec3(.99,1.,1.05)+.09*diffuse;
            c+=rim*vec3(.28,.185,.087)*max(0.,dot(n,vec3(-.3,.6,-.65)));
            c+=vec3(.23,.132,.046)*flash*zone(pos.xy,vec2(.75,1.6),vec2(.54,.5));
        }
        return mat;
    }
    if(id==34) {c*=vec3(1.03,1.05,1.09); return -1;}
    if(id==35) {c*=1.17;return -1;}
    if(id==36) {c*=.88+.32*diffuse;return -1;}
    // Broken shade of the trees on timber, then warm light from the bank.
    vec3 light=vec3(.62,.66,.77)+vec3(.62,.52,.39)*diffuse;
    float shade=sin(5.4*pos.x+pos.y+sin(7.*pos.y+2.*pos.z))*cos(2.2*pos.x+.86*pos.z+pos.y);
    if(id==32)light*=vec3(1.09,1.025,.97)*(.94+.06*shade+.094*n.y);
    if(id==31)light*=.79+.18*smoothstep(-.4,.6,shade)+.09*n.y;
    if(id==30 && n.y>.8)light*=contactShade(pos);
    if(id==30 && pos.y<.02){
        vec2 q=max(vec2(0.),abs(pos.xz-vec2(-3.28,.01))-vec2(.91,1.95));
        light*=1.-.71*exp(-7.*dot(q,q));
        vec2 bench=max(vec2(0.),abs(pos.xz-vec2(.79,-.24))-vec2(.33,.74));
        light*=1.-.39*exp(-35.*dot(bench,bench));
    }
    c*=light;
    c+=vec3(.32,.176,.07)*flash*zone(pos.xy,vec2(.79,1.56),vec2(1.,.56));
    c=mix(c,vec3(.75,.808,.86),.68*smoothstep(6.,30.,length(eye-pos)));
    return -1;
}
