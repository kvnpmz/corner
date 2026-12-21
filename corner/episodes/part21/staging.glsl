uniform float travel;
uniform int stock,testLight;
float shade(vec3 p){
    float x=p.z+travel+.19*p.x-.33*p.y;
    float awning=(1.-smoothstep(-6.45,-5.9,x))*smoothstep(-11.,-10.,x);
    return (1.-smoothstep(-.44,.28,sin(6.9*x+.2)))*awning;
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id<=-20){c=ceramic(id,c,n,v);return -1;}
    if(id<=-10){
        vec3 q=pos+vec3(0,0,travel);
        float k=max(0.,dot(n,normalize(vec3(-.64,.645,.42))));
        float sun=smoothstep(-1.,1.,q.y+q.x*.57+1.25*sin(q.z*.482)-.63);
        float block=.5+.5*sin(q.x*16.+q.z*8.+1.5*sin(q.y*12.-q.z*6.));
        float dust=smoothstep(0.,.6,block);
        vec3 light=vec3(.56,.57,.64)+vec3(.72,.526,.32)*(.25+.75*k)*sun;
        c*=light*(.951+.049*dust);
        if(id==-12){
            vec2 r=max(vec2(0.),abs(pos.xz)-vec2(.85,1.89));
            c*=1.-.74*exp(-dot(r,r)*8.);
        }
        c=mix(c,vec3(.81,.677,.57),.52*smoothstep(6.,59.,length(eye-pos)));
        return -1;
    }
    if(id>=40 && id<=59){
        int mat=coupePaint(id,c,n,v);
        if(id==40 && stock==0){
            vec2 u=uv*vec2(30.,104.);
            float brush=mapAt(tex,uv*6.7).r;
            vec2 cell=floor(u+vec2(.67,.94)*brush);
            vec3 p3=fract(vec3(cell.xyx)*vec3(.1031,.103,.0973));
            p3+=dot(p3,p3.yzx+33.33);
            float a=fract((p3.x+p3.y)*p3.z);
            float k=smoothstep(.13,.8,a+.75*(brush-1.));
            vec3 tone=mix(vec3(.95,.826,.97),vec3(1.025,1.063,.917),k);
            c*=tone*(.765+.235*brush);
            c=mix(c,vec3(.43,.27,.235),.32*(1.-smoothstep(.16,.58,pos.y+.068*brush)));
            c+=.045*smoothstep(.73,.94,a)*smoothstep(.5,.88,n.y);
            c*=1.-.21*shade(pos);
        }
        return mat;
    }
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==11 && artist==2){
            c*=vec3(1.65,1.58,1.48);
            float lip=zone(col.xy,vec2(0.,-71.),vec2(21.,6.8))*smoothstep(74.,87.,col.z);
            c=mix(c,vec3(.6,.136,.134),.6*lip);
        }
        if(id==28 && artist==2)c*=vec3(.92,.885,.85);
        if(id==11||id==21){
            float m=mapAt(skin,(col.xy+.25*col.z)*.019).r;
            c*=.77+.23*m;
        }
        if(id==11 && artist==1)c*=1.19;
        if(tiled==1 && id!=15)c*=vec3(1.04,1.045,1.02)*(.96+.10*windowLight(pos));
        if(id!=15){
            float s=testLight==0?shade(pos):(testLight==1?0.:1.);
            c*=mix(vec3(1.02,1.,.98),vec3(.58,.62,.75),s);
        }
        return mat;
    }
    return -1;
}
