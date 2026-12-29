uniform float distanceRun;
vec3 siren(){
    float t=time*5.85+.47;
    float u=sin(t+pos.x*.78+pos.z*.5);
    return (vec3(.95,.05,.025)*smoothstep(.12,.96,u)+vec3(.01,.21,1.)*smoothstep(.05,.94,-u));
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if (id==61 || id==62) {
        c=id==61?vec3(.14,.32,.92):vec3(1,.06,.03);
        c*=.68+.7*smoothstep(.0,.82,sin(5.85*time)*(id==61?-1.:1.));
        return -1;
    }
    if(id<=-10){
        float k=max(0.,dot(n,normalize(vec3(-.64,.645,.42))));
        float sun=smoothstep(-1.,1.,pos.y+pos.x*.35+1.34*sin(pos.x*1.2+pos.z*.47)-1.84);
        float block=.5+.5*sin(pos.x*16.+pos.z*8.+1.5*sin(pos.y*12.-pos.z*6.));
        vec3 light=vec3(.61,.61,.70)+vec3(.72,.526,.32)*(.25+.75*k)*sun;
        c*=id==-14?vec3(1.05,1.,.97):light*(.951+.049*block);
        if(id==-12){
            vec2 r=max(vec2(0.),abs(pos.xz-vec2(distanceRun-.34,3.53))-vec2(1.89,.85));
            c*=.82*(1.-.74*exp(-dot(r,r)*8.));
        }
        if(id==-13)c*=contactShade(pos);
        c+=siren()*.25*zone(pos.xz,vec2(3.75,9.1),vec2(2.1,3.2));
        c=mix(c,vec3(.85,.697,.59),.52*smoothstep(6.,56.,length(eye-pos)));
        return -1;
    }
    if(cabin==0 && id>=40 && id<=59){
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
        }
        c+=siren()*(.058+.29*smoothstep(.18,.84,n.y+n.z*.86))*(1.-smoothstep(3.,12.,time));
        return mat;
    }
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==11)c*=artist==1 ? vec3(1.58,1.55,1.44) : vec3(1.56,1.45,1.32);
        if(id!=15){
            float rim=pow(1.-max(0.,dot(n,v)),2.);
            c+=rim*vec3(.206,.148,.075)*max(0.,dot(n,vec3(-.34,.56,-.76)));
            c*=vec3(.99,1.025,1.06);
            c+=siren()*.053*max(n.z,0.)*(1.-smoothstep(3.,10.,time));
        }
        return mat;
    }
    if(id==32 || id==33){ c*=id==33?.97:(.75+.23*n.y);return -1;}
    if(cabin==2)return 8;
    return 0;
}
