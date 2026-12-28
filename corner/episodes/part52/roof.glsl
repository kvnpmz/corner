uniform float flare;
float randomDot(vec2 p) {
    vec3 d=fract(p.xyx*vec3(.101,.113,.137));
    d+=dot(d,d.yzx+13.33);
    return fract((d.x+d.y)*d.z);
}
float vapour(vec2 p) {
    vec2 a=floor(p),u=fract(p);
    u=u*u*(3.-2.*u);
    return mix(mix(randomDot(a),randomDot(a+vec2(1,0)),u.x),
               mix(randomDot(a+vec2(0,1)),randomDot(a+vec2(1)),u.x),u.y);
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    float k=max(0.,dot(n,normalize(vec3(-.48,.67,.53))));
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==11 && artist==1)c*=vec3(1.18,1.21,1.24);
        if(id!=15) {
            float rim=pow(1.-max(0.,dot(n,v)),2.);
            c+=rim*vec3(.242,.196,.119)*max(0.,dot(n,vec3(.24,.71,-.83)));
            c*=vec3(1.,1.016,1.038);
            c+=flare*vec3(.24,.108,.049);
        }
        return mat;
    }
    if(cabin==2)return 8;
    if(id>=40 && id<=59){
        int mat=coupePaint(id,c,n,v);
        if(id==40){
            float dab=mapAt(tex,uv*5.6).r;
            c*=vec3(1.16,.99,1.06)*(.67+.33*dab);
        }
        return mat;
    }
    if(id==36){
        c=texture(tex,uv).rgb*(.95+.08*mapAt(cloth,uv*2.35).r);
        return -1;
    }
    if(id==38){c=vec3(1.08,.058,.034);return -1;}
    if(id==39){c=vec3(1.42,.91,.328);return -1;}
    if(id==35){
        float sky=clamp(.5-v.y*1.36,0.,1.);
        c=mix(vec3(.99,.782,.623),vec3(.235,.551,.733),sky);
        vec2 q=vec2((v.x+v.z*.73)*4.+.017*time,v.y*13.);
        float wisps=.52*vapour(q)+.28*vapour(2.47*q)+.13*vapour(5.93*q)+.07*vapour(15.*q);
        float paper=mapAt(tex,q*.45).r;
        c=mix(c,vec3(1.,.895,.766),smoothstep(.53,.78,wisps+.07*(paper-1.))*.64);
        c+=.051*(paper-1.)+.054*wisps;
        return -1;
    }
    if(id==33){
        vec2 q=pos.xz*vec2(3.89,6.5);
        q.x+=.5*mod(floor(q.y),2.);
        vec2 d=abs(fract(q)-.5);
        float grout=smoothstep(.435,.504,max(d.x,d.y));
        c*=(1.-.25*grout)*(.94+.08*cos(dot(floor(q),vec2(14.6,3.8))));
        vec2 delta=max(vec2(0.),abs(pos.xz-vec2(.0,4.35))-vec2(1.86,.83));
        c*=1.-.72*exp(-dot(delta,delta)*5.);
    }
    if(id==30)c*=contactShade(pos);
    if(id==32) c*=.86+.12*smoothstep(-.68,-.18,sin(2.4*pos.x+.21*pos.y));
    c*=vec3(.57,.63,.74)+vec3(.682,.495,.286)*k;
    if(id==34) c=mix(c,vec3(.86,.718,.655),.16+.663*smoothstep(6.,45.,length(pos-eye)));
    c+=flare*vec3(.82,.55,.206)/(1.+dot(pos-vec3(2.58,1.33,-.72),pos-vec3(2.58,1.33,-.72))*4.);
    return -1;
}
