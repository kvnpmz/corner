uniform float flash;
uniform vec3 flashAt;
vec3 burst(vec3 c,vec3 n){
    vec3 d=flashAt-pos;
    return c+flash*(.30+.70*max(0.,dot(n,normalize(d))))/(1.+22.*dot(d,d))*vec3(1.15,.74,.30);
}
vec3 sheen(vec3 c,vec3 n,vec3 v,float gloss,float brush){
    float up=max(0.,n.y);
    float edge=pow(1.-max(0.,dot(n,v)),3.);
    vec3 r=reflect(-v,n);
    vec3 sky=mix(vec3(.62,.50,.42),vec3(.72,.82,.92),smoothstep(-.1,.55,r.y));
    float streak=smoothstep(.42,.62,r.y+.10*brush)*(1.-smoothstep(.74,.95,r.y));
    return c*stageLight(n)+gloss*sky*(.10*up+.42*edge+.20*streak);
}
int painted(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id<=-10){
        float block=.5+.5*sin(pos.x*8.+pos.z*16.+1.5*sin(pos.y*12.-pos.x*6.));
        vec3 light=stageLight(n);
        c*=id==-14?vec3(1.04,1.,.97):light*(.95+.05*block);
        if(id==-12)c*=.86*contactShade(pos)*carShade(pos);
        if(id==-13)c*=contactShade(pos)*carShade(pos);
        c=stageFar(c);
        return -1;
    }
    if(id==60){
        float weave=.5+.5*sin(210.*uv.x+3.*sin(17.*uv.y));
        float rim=pow(1.-max(0.,dot(n,v)),2.4);
        c*=stageLight(n)*(.94+.06*weave);
        c+=rim*vec3(.16,.10,.10);
        return -1;
    }
    if(id==61){
        c/=max(mapAt(tex,uv),vec3(.08));
        float broad=mapAt(tex,uv.yx*vec2(.5,1.9)).r;
        float fine=mapAt(tex,uv.yx*vec2(.9,5.3)+vec2(.31,.17)).r;
        c*=stageLight(n)*(.62+.24*broad+.16*fine);
        c+=pow(1.-max(0.,dot(n,v)),2.4)*vec3(.09,.08,.08);
        return -1;
    }
    if(id==74){
        vec3 map=mapAt(tex,uv),near=mapAt(tex,uv*vec2(2.,3.)+vec2(.37,.21));
        float tone=dot(map,vec3(.36,.40,.24)),strand=dot(near,vec3(.36,.40,.24));
        c=c/max(map,vec3(.02))*(.08+2.0*tone+1.5*strand)*stageLight(n);
        c+=pow(1.-max(0.,dot(n,v)),2.6)*vec3(.10,.10,.11);
        return -1;
    }
    if(id==71){
        vec3 r=reflect(-v,n);
        float brush=.5+.5*sin(uv.x*11.+2.4*sin(uv.y*6.3)+1.3*sin(uv.x*4.1-uv.y*9.7));
        float band=smoothstep(-.45,.35,r.y+.16*(brush-.5))*(1.-.5*smoothstep(.45,.85,r.y));
        c*=(.42+.36*stageLight(n)+.24*band)*(.90+.12*brush);
        c+=vec3(1.,.86,.52)*.16*pow(max(0.,dot(r,normalize(stageSun))),8.);
        return -1;
    }
    if(id==62){
        c*=stageLight(n)*1.02;
        c+=pow(1.-max(0.,dot(n,v)),2.2)*vec3(.16,.09,.06);
        return -1;
    }
    if(id==73){
        vec3 r=reflect(-v,n);
        float brush=mapAt(tex,uv*2.3).r;
        c*=stageLight(n)*(.84+.18*brush);
        c+=vec3(.30,.27,.22)*(.55*smoothstep(.30,.62,r.y+.12*brush)*(1.-smoothstep(.72,.95,r.y))+.35*pow(max(0.,dot(r,normalize(stageSun))),9.));
        c=stageFar(c);
        return -1;
    }
    if(id==72){ c*=.66+.34*stageLight(n); return -1; }
    if(id==63){
        float grain=mapAt(tex,uv*3.1).r;
        float edge=pow(1.-max(0.,dot(n,v)),2.6);
        float shine=pow(max(0.,dot(reflect(-v,n),normalize(stageSun))),9.);
        c*=stageLight(n)*(.86+.20*grain);
        c+=vec3(.30,.19,.12)*(.42*edge+.55*shine);
        return -1;
    }
    if(id==64){ c*=stageLight(n); return -1; }
    if(id==65||id==68){
        vec3 r=reflect(-v,n);
        float band=smoothstep(-.25,.10,r.y)*(1.-smoothstep(.34,.52,r.y))+.75*smoothstep(.62,.90,r.y);
        c*=stageLight(n)*(.62+.62*band);
        c+=vec3(1.,.93,.80)*.24*pow(max(0.,dot(r,normalize(stageSun))),14.);
        return -1;
    }
    if(id==66){ c=sheen(c,n,v,1.,mapAt(tex,uv*2.).r); return -1; }
    if(id==67){ c=sheen(c,n,v,1.25,mapAt(tex,uv*2.).r); return -1; }
    if(id==69){ c*=stageLight(n)*1.05; return -1; }
    if(id==70){ c*=.55+.55*stageLight(n); return -1; }
    return stagePaint(id,c,n,v,loc);
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    int mat=painted(id,c,n,v,loc);
    if(flash>0.)c=burst(c,n);
    return mat;
}
