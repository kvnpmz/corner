uniform float dusk, topple;
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id == -31) { c=texture(tex,uv).rgb; return -1; }
    if (id == -28) { c=col*vec3(1.015,.967,.86)*(.97+.03*sin(74.*uv.y)); return -1; }
    if (id == -41) { c*=vec3(1.48,1.23,1.04);return -1; }
    if (id == -40 || id == -42) {
        float k=clamp(.52+.48*dot(n,vec3(-.6,.61,.51)),.1,1.);
        vec3 cool=vec3(.48,.53,.88);
        vec3 sun=vec3(1.04,.895,.742);
        c*=mix(sun,cool,dusk)*(.56+.46*k);
        if (id==-42) {
            float curb=fract(pos.x*.83);
            float tile=fract(pos.z*2.+.5*floor(pos.x*.83));
            c*=.86+.16*smoothstep(0.,.07,min(min(curb,1.-curb),min(tile,1.-tile)));
            c*=1.-.87*zone(pos.xz,vec2(0.),vec2(1.23,2.6));
            c*=1.-.54*zone(pos.xz,vec2(4.-.3*topple,-.08),vec2(.42+.16*topple,1.15));
            c*=1.-.53*topple*zone(pos.xz,vec2(3.26,-.846),vec2(.33,.35));
            c*=1.-.45*topple*zone(pos.xz,vec2(3.08,.3),vec2(.27,.28));
            c*=1.-.56*zone(pos.xz,vec2(4.03,.56),vec2(.12,.21));
            c*=1.-.56*zone(pos.xz,vec2(4.03,-.56),vec2(.12,.21));
        }
        float lamp=zone(vec2(abs(pos.z),pos.y),vec2(1.335,2.33),vec2(.81,1.54))*smoothstep(3.9,6.4,pos.x);
        c+=vec3(.55,.27,.08)*lamp*dusk;
        c=mix(c, mix(vec3(.74,.65,.53), vec3(.235,.26,.46),dusk), .5*smoothstep(3.,15.,length(pos-eye)));
        return -1;
    }
    if (id>=40 && id<=59) {
        int r=coupePaint(id,c,n,v);
        c*=mix(vec3(1.),vec3(.88,.88,1.05),dusk);
        return r;
    }
    if (id>=10 && id<30) {
        int r=seated(id,c,n,v,loc);
        c*=mix(vec3(1.08,1.038,1.),vec3(.94,.955,1.12),dusk);
        return r;
    }
    return 0;
}
