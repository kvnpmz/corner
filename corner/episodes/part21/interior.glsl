uniform int tiled;
float windowLight(vec3 p){
    float u=p.y-.51*p.x+.29*p.z;
    return smoothstep(.0,.14,sin(6.14*u+.47))*(.58+.42*smoothstep(.02,.21,sin(12.*(p.z-.25*p.x))));
}
vec3 ceramic(int id,vec3 c,vec3 n,vec3 v){
    vec3 L=normalize(vec3(-.81,.59,.39));
    float rim=pow(1.-max(dot(n,v),0.),3.);
    float w=windowLight(pos);
    float diff=max(0.,dot(n,L));
    float shine=max(0.,dot(n,normalize(v+L)));
    float cut=1.-smoothstep(.11,.205,pos.y);
    vec3 sun=vec3(.60,.63,.69)+vec3(.73,.57,.34)*(.28+.72*diff)*(.63+.37*w)+vec3(.27,.21,.12)*cut;
    if(id==-23||id==-24){
        vec2 st=(id==-23?pos.xz:pos.xy)*5.;
        vec2 d=abs(fract(st)-.5);
        vec2 cell=floor(st);
        float g=fract(sin(dot(cell,vec2(31.64,16.34)))*4321.64);
        if(id==-23 && d.x+d.y>.84)c*=vec3(.13,.27,.245);
        c*=1.-.26*smoothstep(.479,.495,max(d.x,d.y));
        c*=.9+g*.13;
        c+=pow(shine,47.)*.31;
        if(id==-23){
            c*=1.-.58*zone(pos.xz,vec2(.66,.55),vec2(.124,.27))*(1.-smoothstep(0.,.04,cup.y));
            c*=1.-.57*zone(pos.xz,leftBoot.xz+vec2(0,.05),vec2(.091,.184))*exp(-15.*leftBoot.y);
            c*=1.-.57*zone(pos.xz,rightBoot.xz+vec2(0,.05),vec2(.091,.184))*exp(-15.*rightBoot.y);
            c*=1.-.52*zone(vec2(mod(pos.x+.55,1.1)-.55,pos.z),vec2(0.),vec2(.26,.31));
        }
    }
    if(id==-20)c*=.84+.24*smoothstep(-.02,.12,n.y+.07);
    if(id==-21 || id==-27){
        vec3 r=reflect(-v,n);
        float strip=smoothstep(.36,.4,r.y)*(1.-smoothstep(.7,.8,r.y));
        c*=.80+.19*r.y+.22*strip;
        c+=vec3(1.,.89,.73)*(.27*rim+.22*strip+.62*pow(shine,22.))*(id==-27?.53:1.);
    }
    if(id==-22)c+=.35*pow(shine,15.);
    if(id==-25)return c*(.78+.16*diff+.08*w);
    if(id==-28)return c*1.5;
    if(id==-23||id==-24||id==-22||id==-26||id==-21)sun*=.78;
    return c*sun;
}
