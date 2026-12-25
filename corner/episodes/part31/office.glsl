uniform vec3 page,marvHand,gusHand;
float palm(vec3 h) {
    float gap=max(h.y-.75,0.);
    return zone(pos.xz,h.xz+vec2(.003,.009),vec2(.084,.046)+.35*gap)*exp(-6.*gap);
}
float deskLight(){
    return 1.-.38*(palm(marvHand)+palm(gusHand)+palm(vec3(-.324,.795,-.187))+palm(vec3(.324,.795,.187)));
}
uniform float travel;
uniform int stock,testLight;
float shade(vec3 p){
    float x=p.z+travel+.19*p.x-.33*p.y;
    float awning=(1.-smoothstep(-6.45,-5.9,x))*smoothstep(-11.,-10.,x);
    return (1.-smoothstep(-.44,.28,sin(6.9*x+.2)))*awning;
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id==-23){
        vec3 ink=texture(tex,clamp(uv,.003,.997)).rgb;
        vec3 base=artist==0?vec3(.112,.108,.134):vec3(.948,.947,.916);
        float patch=step(.0,col.x);
        float weave=mapAt(cloth,col.xy*2.3).r;
        float folds=.976+.042*cos(uv.y*36.+cos(uv.x*4.)*4.)+.016*sin(uv.y*115.+uv.x*12.);
        c=mix(base,ink,patch)*(.64+.36*weave)*folds*clamp(col.z,.46,1.15);
        c*=(artist==0?1.16:1.13);
        return 2;
    }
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
    if(cabin==0 && id>=40 && id<=59){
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
        if(id==11 && artist==1)c*=vec3(1.09,1.16,1.24);
        if(id!=15){
            float rim=pow(1.-max(0.,dot(n,v)),2.);
            c+=rim*vec3(.206,.148,.075)*max(0.,dot(n,vec3(-.34,.56,-.76)));
            c*=vec3(.99,1.025,1.06);
        }
        return mat;
    }
    if(cabin==2)return 8;
    float slats=smoothstep(-.27,.3,sin(44.*(pos.y+.18*pos.z+.089*pos.x)));
    float ray=1.-smoothstep(.29,1.21,abs(pos.z-.54*pos.x+.2));
    float k=.63+.23*n.y+.1*dot(n,v);
    if(id==30){
        c=c*vec3(.68,.74,.81)*(.86+.14*n.z);
        c+=vec3(.31,.222,.109)*ray*(.36+.64*slats);
        return -1;
    }
    if(id==31){c*=vec3(1.04,1.07,1.11);return -1;}
    if(id==32){c*=k+.16*ray;return -1;}
    if(id==33){
        c*=vec3(.86,.93,.99)*(.78+.16*ray);
        c+=.11*ray*slats*vec3(1.,.78,.35);
        return -1;
    }
    if(id==36){
        c*=1.-.55*zone(pos.xz,vec2(0),vec2(.99,.88));
        c*=1.-.33*zone(abs(pos.xz),vec2(.74,0.),vec2(.39,.36));
        return -1;
    }
    if(id==34){
        vec2 q=pos.xz-page.xz-vec2(.002,.003);
        float sheet=1.-smoothstep(.0,.008,length(max(abs(q)-vec2(.152,.11),vec2(0))));
        vec2 g=pos.xz-vec2(-.066,.266);
        g=mat2(.934,-.358,.358,.934)*g;
        float gun=.53*zone(g,vec2(.0,-.01),vec2(.124,.039))+.48*zone(g,vec2(-.083,.054),vec2(.035,.081));
        c*=deskLight()*(1.-.42*sheet-gun);
        c+=.053*ray*slats*vec3(1.,.76,.54);

        c*=.79+.25*n.y;
        c*=1.-.31*smoothstep(.23,.48,abs(pos.x));
        return -1;
    }
    if(id==35){c*=deskLight()*(.95+.05*cos(71.*pos.z));return -1;}
    return 0;
}
