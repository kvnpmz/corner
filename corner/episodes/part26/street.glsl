uniform float brake;
uniform float distanceZ;
uniform float casesOn;
// Patches of sun pass through the windows over both men and the upholstery.
float streetLight(){
    if(distanceZ<.01)return 1.;
    float p=pos.z+.74*pos.x-.41*pos.y;
    float open=.57*sin(p*1.13)+.31*cos(p*2.68)+.16*sin(p*.38);
    return .864+.193*smoothstep(-.39,.52,open);
}
int episode(int id, inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==21)c*=vec3(.846,.879,.911);
        if(id==11 && artist==1)c*=vec3(1.39,1.33,1.24);
        c*=streetLight();
        return mat;
    }
    if(id==-11 || id==-12 || id==-18 || id<=-81){
        float k=max(0.,dot(n,normalize(vec3(-.64,.645,.42))));
        float sun=smoothstep(-1.,1.,pos.y+pos.x*.57+1.25*sin(pos.z*.482)-.63);
        c*=(vec3(.53,.54,.64)+vec3(.65,.52,.32)*(.25+.75*k)*sun);
        if(id==-12){
            vec2 r=max(vec2(0.),abs(pos.xz-vec2(0.,distanceZ))-vec2(.85,1.89));
            c*=1.-.76*exp(-dot(r,r)*8.);
        }
        c=mix(c,vec3(.84,.715,.61),.69*smoothstep(3.,44.,length(eye-pos)));
        return -1;
    }
    if(id==-23){
        vec3 ink=texture(tex,clamp(uv,.003,.997)).rgb;
        vec3 base=artist==0?vec3(.112,.108,.134):vec3(.948,.947,.916);
        float patch=step(.0,col.x);
        float weave=mapAt(cloth,col.xy*2.3).r;
        float folds=.976+.042*cos(uv.y*36.+cos(uv.x*4.)*4.)+.016*sin(uv.y*115.+uv.x*12.);
        c=mix(base,ink,patch)*(.64+.36*weave)*folds*clamp(col.z,.46,1.15);
        c*=(artist==0?1.16:1.13)*streetLight();
        return 2;
    }
    float sun=clamp(.53+dot(n,normalize(vec3(-.6,.87,.31)))*.51,.0,1.);
    vec3 day=mix(vec3(.66,.60,.70),vec3(1.21,1.07,.89),sun);
    if(id>=40 && id<=59) {
        coupePaint(id,c,n,v);
        if(id==47)c=c*(.43+brake*.57)+brake*vec3(.56,.095,.022);
        if(id==40) {
            vec2 p=abs(pos.xz-vec2(.69,1.58));
            c*=1.-.64*casesOn*(1.-smoothstep(.2,.27,p.x))*(1.-smoothstep(.39,.46,p.y));
            vec2 u=uv*vec2(30.,104.);
            float brush=mapAt(tex,uv*6.7).r;
            vec2 cell=floor(u+vec2(.67,.94)*brush);
            vec3 p3=fract(vec3(cell.xyx)*vec3(.1031,.103,.0973));
            p3+=dot(p3,p3.yzx+33.33);
            float a=fract((p3.x+p3.y)*p3.z);
            float k=smoothstep(.13,.8,a+.75*(brush-1.));
            c*=mix(vec3(1.02,.794,.975),vec3(1.28,1.28,1.145),k)*(.765+.235*brush);
            c+=.065*smoothstep(.73,.94,a)*smoothstep(.5,.88,n.y);
        }
        if(id==46 && pos.z>1.7)c*=1.-.55*casesOn;
        if(id==53)c*=.93;
        if(id>=56)c*=streetLight();
        return -1;
    }
    if(id==-31){ c*=col.g<.8?vec3(1.4,1.25,1.2):vec3(.486,.475,.45);return -1; }
    if(id==-32 || id==-30 || id==-33 || id==-34) {
        c*=day;
        if(id==-33)c+=vec3(.4,.33,.21)*pow(max(0.,dot(reflect(-v,n),normalize(vec3(-.4,.8,.58)))),12.)+.045;
        if(id==-32)c*=.85;
        if(id==-34)c*=.94;
        return -1;
    }
    return 0;
}
