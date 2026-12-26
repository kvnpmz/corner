uniform int outside;
uniform float recording;
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if(id>=10 && id<30) {
        int mat=seated(id,c,n,v,loc);
        if(mat>0){
            float bounce=max(0.,dot(n,normalize(vec3(.47,.83,-.48))));
            c+=vec3(.095,.108,.081)*bounce;
            c*=vec3(.97,1.,.994);
        }
        if(outside==1) c*=vec3(1.02,.99,1.08);
        return mat;
    }
    if(id>=40 && id<=59) return coupePaint(id,c,n,v);
    if(id==-36) { c=vec3(.88,.85,.81)*(.5+.5*mapAt(tex,uv).r);return 3; }
    if(id<=-37 && id>=-39){
        vec3 dye=vec3(.087,.077,.121);
        if(id==-38) dye=mix(vec3(.03,.087,.204),vec3(.98,.95,.88),smoothstep(.13,.37,cos(172.*uv.y)));
        if(id==-37) dye=vec3(.42,.266,.162)*(.9+.1*cos(126.*uv.x));
        c=dye*(.62+.37*mapAt(cloth,uv*2.3).r)*clamp(col.z,.44,1.2);
        return 2;
    }
    if(id==-40) {
        float lamp=zone(vec2(abs(pos.x),pos.y),vec2(.75,2.02),vec2(.47,.6));
        c*=vec3(.48,.55,.85)*(.67+.35*max(n.y,n.z));
        c+=vec3(.6,.33,.11)*lamp;
        return -1;
    }
    if(id==-41) { c*=vec3(1.25,1.12,.98)*(.4+.6*smoothstep(-5.35,-5.31,pos.z)+.4*smoothstep(1.37,2.28,pos.y)); return -1; }
    if(id==31){
        float stripe=smoothstep(.3,.52,cos(28.*pos.y+pos.x*6.-pos.z*7.));
        c*=vec3(.62,.68,.75)+vec3(.89,.83,.62)*(stripe*.16+.14);
        c*=1.-.24*smoothstep(1.5,2.9,pos.y);
    }
    if(id==32){
        c*=.76+.19*n.y;
        c*=1.-.77*zone(pos.xz,vec2(0.,.19),vec2(.193,.139));
        c*=1.-.45*zone(pos.xz,vec2(.105,-.304),vec2(.187,.155));
        c*=1.-.42*zone(pos.xz,vec2(-.26,.23),vec2(.19,.098));
    }
    if(id==-31){ c=texture(tex,uv).rgb; return -1; }
    if(id==34) c*=vec3(.79,.86,.89)+.26*n.y+.09*max(n.z,0.);
    if(id==35||id==34) c+=vec3(.43,.021,0.)*recording*zone(pos.xz,vec2(.077,.268),vec2(.039));
    if(id==36){ c=col*(1.1+.15*mapAt(tex,uv).r);return -1; }
    return 0;
}
