uniform float travel, fire, alarm;
uniform int stock,testLight;
float shade(vec3 p){
    float x=p.z+travel+.19*p.x-.33*p.y;
    float awning=(1.-smoothstep(-6.45,-5.9,x))*smoothstep(-11.,-10.,x);
    return (1.-smoothstep(-.44,.28,sin(6.9*x+.2)))*awning;
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id==-11 || id==-12){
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
    // Cold pool from each fluorescent, the red of the live lock, amber reflected from wood.
    if(id==36) return -1;
    if(id==37) { c+=vec3(.88,.09,.015)*alarm; return -1; }
    if(id==38) {
        c=mix(vec3(.12,.115,.117),vec3(1.,.7,.16),step(.49,fract(4.*(pos.x-pos.y+pos.z))));
    }
    float x = pos.x+.16*pos.y;
    float pool = .5+.5*cos(x*2.33+.1);
    float bounce = max(0.,dot(n,normalize(vec3(.4,.79,.15))));
    float warm=zone(pos.xy,vec2(-1.17,2.24),vec2(1.25,1.22));
    float lamp=.25+.52*pool+.23*bounce;
    float rim=pow(1.-max(0.,dot(n,v)),2.);
    c*=vec3(.48,.57,.68)+vec3(.41,.43,.39)*lamp;
    c*=.85+.15*n.y;
    c+=.035*rim*vec3(.57,.84,.8);
    c+=warm*vec3(.15,.063,.019)*(.6+1.6*alarm);
    c+=vec3(.33,.178,.04)*fire*zone(pos.xy,vec2(.84,1.55),vec2(1.33,1.27));
    if(id==30 && n.y>.8) c*=contactShade(pos);
    if(id==34) c*=1.25;
    if(id==39) c*=vec3(1.42,1.22,1.1);
    return -1;
}
