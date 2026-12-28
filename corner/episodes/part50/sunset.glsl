uniform float flash;

vec3 dusk(vec3 d) {
    vec3 sun = normalize(vec3(1.,.078,-.39));
    float r=length(d-sun);
    float y=d.y;
    vec3 sky=mix(vec3(1.17,.64,.27),vec3(.881,.318,.312),smoothstep(-.03,.24,y));
    sky=mix(sky,vec3(.242,.195,.406),smoothstep(.13,.485,y));
    sky=mix(sky,vec3(.112,.123,.305),smoothstep(.43,.87,y));
    float u=d.x*.64+d.z*.53;
    float wash=mapAt(tex,vec2(u*1.21,y*1.21)).r;
    float brush=mapAt(tex,vec2(u*.92+.6, y*5.5+.07*wash)).g;
    float bank=smoothstep(1.19,1.285,brush*.64+wash*.41+.07*cos(y*67.+u*6.));
    sky=mix(sky,sky*vec3(.61,.49,.79)+vec3(.15,.019,.067),bank*.67);
    sky+=vec3(.285,.168,.061)*smoothstep(.92,1.09,brush)*(1.-bank)*smoothstep(.015,.24,y);
    sky+=vec3(.354,.316,.16)*exp(-r*r*9.);
    sky+=vec3(.32,.317,.2)*exp(-r*11.);
    sky=mix(sky,vec3(2.,1.77,.85),1.-smoothstep(.065,.067,r));
    for(int j=0;j<3;j++){
        float a=float(j);
        float mountain=.021-.054*a+.023*sin(17.*u+a*22.)+.012*cos(u*46.+a*8.)+.011*brush;
        sky=mix(sky,vec3(.83,.412,.426)-a*vec3(.157,.104,.027)+.14*exp(-r*1.89),
                1.-smoothstep(mountain,mountain+.005,y));
    }
    return sky*(.905+.095*wash);
}

int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    float facing=max(0.,dot(n,v));
    float light=max(0.,dot(n,normalize(vec3(.92,.38,-.55))));
    float edge=pow(max(0.,1.-facing),2.);
    float glow=flash*zone(pos.xy,vec2(.478,1.5),vec2(.405,.391));
    if(id==60){ c=dusk(-v); return -1; }
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id!=15) {
            c*=vec3(1.02,.962,1.)+vec3(.28,.129,.032)*light;
            if(artist==1 && id==11)c*=vec3(1.21,1.25,1.24);
            c+=edge*vec3(.594,.255,.077)*light;
            c+=glow*vec3(.723,.384,.145);
        }
        return mat;
    }
    if(id>=40 && id<=59){
        int mat=coupePaint(id,c,n,v);
        c=c*vec3(1.04,.928,.982)+light*vec3(.128,.055,.018);
        vec2 b=max(vec2(0.),abs(pos.xz-vec2(-.029,.852))-vec2(.52,.421));
        c*=1.-.43*exp(-85.*dot(b,b))*step(pos.y,1.);
        return mat;
    }
    if(id==61 || id==62) {
        float d=length(eye-pos);
        c*=vec3(.4,.39,.62)+vec3(.69,.44,.37)*light;
        if(id==62)c=vec3(1.91,1.038,.42);
        c=mix(c,vec3(.675,.347,.397),smoothstep(2.,43.,d)*.8);
        return -1;
    }
    if(id==33 || id==35) {
        float hot=pow(max(dot(n,normalize(v+vec3(.9,.23,-.44))),0.),28.);
        float shine=pow(max(dot(n,normalize(v+vec3(-.8,.19,.04))),0.),97.);
        if(id==33)c=mix(dusk(-v)*vec3(.83,.77,.76),vec3(.482,.214,.247),.4)*(.72+.32*n.y);
        c+=vec3(.97,.816,.549)*edge+vec3(.902,.74,.411)*hot+shine*vec3(.986,.931,.761);
        c+=.74*glow;
        return -1;
    }
    if(id==34) {c*=.88+.48*n.y+.33*n.x+pow(facing,9.);return -1;}
    if(id==37){c=vec3(2.4,.042,.003);return -1;}
    if(id==31) {
        vec2 a=abs(fract((pos.xz+.144)*7.)-.5);
        vec2 band=smoothstep(vec2(.19),vec2(.214),a);
        vec2 thread=1.-smoothstep(vec2(.009),vec2(.026),abs(a-.398));
        vec3 dye=mix(vec3(.201,.064,.15),vec3(.799,.184,.293),.5*(band.x+band.y));
        dye+=max(thread.x,thread.y)*vec3(.722,.512,.263);
        c=dye*(.69+.31*mapAt(cloth,pos.xz*4.1).r)*(.882+.16*n.y)*contactShade(pos);
        c*=1.-.51*zone(pos.xz,vec2(-.249,.831),vec2(.188,.21));
        return -1;
    }
    if(id==30){
        vec2 q=max(vec2(0.),abs(pos.xz-vec2(-1.55,1.25))-vec2(1.97,.798));
        c*=(1.-.82*exp(-9.*dot(q,q)))*contactShade(pos);
        c*=.64+.23*light;
    }
    if(id==63) {
        c*=.86+.21*n.y+.4*light;
        c+=vec3(.345,.157,.019)*light*(.29+.77*edge);
    }
    if(id==32 || id==38)c*=vec3(.86,.746,.83)+vec3(.46,.354,.191)*light+.21*n.y;
    c+=glow*vec3(.649,.319,.109);
    return -1;
}
