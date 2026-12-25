
uniform int van;
uniform float lit;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id>=10 && id<30) {
        int mat=seated(id,c,n,v,loc);
        if (mat==1) {
            if(artist>=2)c*=vec3(1.225,1.215,1.2);
            if(artist==1)c*=vec3(1.09,1.076,1.08);
            if(artist==1)c+=lit*.209*c*(1.-smoothstep(-.22,.14,loc.x))*vec3(1.,.65,.12);
            if(van==1)c*=vec3(.99,1.025,1.12);
        }
        if(mat>0){
            c+=vec3(.18,.152,.113)*pow(max(0.,dot(n,normalize(vec3(.84,.63,-.83)))),3.);
        }
        return mat;
    }
    if(id==41) {
        vec3 card=texture(tex,uv).rgb;
        c=vec3(dot(card,vec3(.3,.59,.11)))*vec3(1.18,1.,.79);
        return -1;
    }
    if(id==40){ c*=1.9; return -1; }
    if(id==39){ c=mix(vec3(.16,.112,.08),vec3(1.9,1.43,.67),lit);return -1; }
    vec3 k=normalize(vec3(-.57,.84,.42));
    float side=max(0.,dot(n,k)), high=max(n.y,0.);
    vec3 wall=vec3(.62,.569,.598)+vec3(.49,.415,.312)*side + high*.11;
    if(van==1)wall=vec3(.51,.604,.71)+vec3(.43,.41,.32)*side+.12*high;
    if(id==32)wall+=vec3(.28,.207,.098)+.56*pow(max(0.,dot(n,normalize(k+v))),12.);
    if(id==33)wall*=.92+.24*sin(pos.y*3.+pos.x*3.);
    if(id==34)wall=vec3(.84,.91,1.06)+vec3(.41,.41,.35)*side;
    if(van==0)wall+=vec3(1.26,.83,.33)*lit*exp(-14.*dot(pos-vec3(-.21,1.31,.36),pos-vec3(-.21,1.31,.36)));
    c*=wall;
    return -1;
}
