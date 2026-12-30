uniform float indoors;

float weaveAt(float x) {
    return 1.0-smoothstep(.245,.255,abs(fract(x)-.5));
}

int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id==60) {
        vec2 p = vec2(pos.x + pos.y*abs(n.x), pos.z + pos.y*abs(n.z));
        p += .0005*vec2(sin(31.*p.y), cos(33.*p.x));
        vec2 weft = vec2(weaveAt(p.x*8.), weaveAt(p.y*8.));
        float ink = (weft.x+weft.y)*.177+weft.x*weft.y*.117;
        c=mix(c,vec3(.62,.17,.14),ink);
        float stripe = abs(pos.x);
        float border = 1.-smoothstep(.17,.176,stripe);
        vec3 linen=vec3(.84,.701,.556)*(.995+.008*sin(567.*pos.x)+.008*sin(352.*pos.z));
        if(abs(stripe-.158)<.003 || abs(stripe-.146)<.002) linen*=vec3(.77,.52,.34);
        if (abs(n.y) > .5) c=mix(c,linen,border);
        float hem=max(abs(pos.x)-.574,abs(pos.z-1.525)-1.04);
        if (hem > 0.) c *= vec3(.89,.54,.5);
        if (abs(hem-.015)<.003 || abs(hem-.035)<.004) c *= vec3(1.09,1.45,1.51);
        c *= stageLight(n)*contactShade(pos);
        return -1;
    }
    if (id==61) {
        vec2 p = vec2(pos.x*n.z+pos.z*n.x,pos.y);
        float diamond = abs(sin(21.*p.x)*cos(15.*p.y));
        vec3 base=c*(.88+.105*smoothstep(.42,.53,diamond)) * stageLight(n);
        vec2 z=vec2(pos.x,pos.y);
        vec2 lum=vec2(0.);
        if (n.z < -.5) lum=vec2(min(abs(abs(z.x)-.95),abs(z.x+2.93)),z.y-1.72);
        else if (n.z > .5) lum=vec2(min(abs(z.x+3.102),abs(z.x-3.202)),z.y-2.258);
        else lum=vec2((fract((pos.z-.43)/1.93+.5)-.5)*1.93,pos.y-1.73);
        base+=vec3(.63,.315,.14)*exp(-5.1*length(lum*vec2(1.,.64)));
        c=base;
        return -1;
    }
    if (id==63) {
        vec2 cobbles = pos.xz*vec2(3.,5.);
        cobbles.x += .5*mod(floor(cobbles.y),2.);
        vec2 sub = abs(fract(cobbles)-.5);
        float wear = abs(sin(dot(floor(cobbles),vec2(51.8,12.63))));
        c *= .89 + wear*.11 - .24*smoothstep(.423,.489,max(sub.x,sub.y));
        c *= stageLight(n)*carShade(pos)*contactShade(pos);
        float r = length(vec2(abs(pos.x)-4.841,mod(pos.z+.1,6.114)-3.05));
        c += vec3(.87,.415,.147)*exp(-r*1.43);
        c += vec3(.64,.021,.039)*exp(-2.*length(vec2(abs(pos.x)-2.64,pos.z+2.188)));
        c*=mix(.43,1.,smoothstep(.97,1.65,max(abs(abs(pos.x)-2.64),abs(pos.z)*.45)));
        stageFar(c);
        return -1;
    }
    int mat = stagePaint(id,c,n,v,loc);
    if (indoors>.5) {
        if (artist>=2 && (id==17 || id==8)) {
            float grey = dot(c, vec3(.33333));
            vec3 color = artist==2 ? vec3(.62,.69,.70) : (artist==3 ? vec3(.71,.52,.54) : vec3(.46,.51,.63));
            c = mix(color*grey,c,smoothstep(.47,.66,grey));
        }
        if (id!=-1) {
            if (artist==0 && cabin==2) {
                float bounce = smoothstep(1.06,1.58,pos.y)*(0.68+0.32*max(0.,dot(n,normalize(vec3(.48,.29,.76)))));
                c *= vec3(1.) + bounce*vec3(.124,.093,.065);
            }
            float center = min(length(pos.xz-vec2(.0,.42)),length(pos.xz-vec2(.0,2.51)));
            float field = smoothstep(.35,2.3,center);
            c *= mix(vec3(1.065,1.008,.955),vec3(.73,.71,.83),field);
        }
    }
    return mat;
}
