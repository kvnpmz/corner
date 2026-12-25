uniform float travel;
uniform sampler2D bib;
uniform vec3 jersey;
float shade(vec3 p) {
    float x=travel+p.z+.24*p.x+.25*p.y;
    return smoothstep(.47,1.,sin(x*.55+.32*sin(x*1.7)));
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id==31){c=texture(tex,uv).rgb*col;return -1;}
    if(id==32){
        vec3 ink=texture(bib,clamp(uv,.001,.999)).rgb;
        c=mix(jersey,ink,step(.08,col.x))*(.71+.29*mapAt(cloth,col.xy*3.).r)*col.z;
        return 2;
    }
    if(id==34){c*=1.18;return 0;}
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
            c*=(1.-.74*exp(-dot(r,r)*8.))*contactShade(pos);
        }
        c=mix(c,vec3(.81,.677,.57),.52*smoothstep(6.,59.,length(eye-pos)));
        return -1;
    }
    if(id>=40 && id<=59){
        int mat=coupePaint(id,c,n,v);
        if(id==40){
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
        if(id==21 && artist>=2){
            if(artist==3||artist==6)c*=vec3(.57,.49,.47);
            if(artist==2)c*=vec3(1.02,.83,.75);
        }
        if(id==11||id==21){
            float m=mapAt(skin,(col.xy+.25*col.z)*.019).r;
            c*=.77+.23*m;
        }
        if(id==11 && artist==1)c*=1.28;
        if(id!=15){
            float s=shade(pos)*.52;
            c*=mix(vec3(1.02,1.,.98),vec3(.58,.62,.75),s);
        }
        return mat;
    }
    return -1;
}
