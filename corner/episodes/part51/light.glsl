// Painted street and coupe lighting adapted from the agency in Part 31.
uniform float flash, blast;
uniform vec3 siren;
uniform float alert;
uniform float travel;
uniform int stock,testLight;
float shade(vec3 p){
    float x=p.z+travel+.19*p.x-.33*p.y;
    float awning=(1.-smoothstep(-6.45,-5.9,x))*smoothstep(-11.,-10.,x);
    return (1.-smoothstep(-.44,.28,sin(6.9*x+.2)))*awning;
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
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
            c+=flash*vec3(.55,.38,.153)*zone(vec2(abs(pos.x),pos.z),vec2(.9,3.2),vec2(.76,1.54));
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
        vec3 d=vec3(abs(pos.x)-.679,pos.y-.718,pos.z-1.96);
        float lamp=exp(-dot(d,d)*27.);
        if(id==46)c*=.57;
        c+=flash*(vec3(1.,.83,.44)*lamp*1.28+vec3(.19,.096,.04)*sqrt(lamp));
        return mat;
    }
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==11 && artist==1)c*=vec3(1.226,1.265,1.30);
        if(id!=15){
            float rim=pow(1.-max(0.,dot(n,v)),2.);
            c+=rim*vec3(.206,.148,.075)*max(0.,dot(n,vec3(-.34,.56,-.76)));
            c*=vec3(.99,1.025,1.06);
        }
        return mat;
    }
    if(id==68){c=length(uv-.5)>.497?vec3(.153,.125,.119):texture(tex,uv).rgb;return -1;}
    if(id==67){c=texture(tex,uv).rgb*1.94;return -1;}
    if(cabin==2)return 8;
    vec3 d=pos-siren;
    float phi=atan(d.z,d.x)+9.*time+1.45;
    float beam=pow(max(0.,cos(phi)),5.);
    float sunshine=pos.y+.133*pos.x+.16*pos.z;
    float stripes=smoothstep(-.16,.26,cos(39.*sunshine+.11));
    float area=smoothstep(-.8,.5,pos.y-pos.z*.45)*smoothstep(-.3,.5,pos.x+.25*pos.z+.57);
    float sun=area*(.22+.78*stripes);
    float k=.75+.17*n.y+.09*dot(n,v)-.06*n.z;
    if(id==30 || id==34)c*=contactShade(pos);
    if(id==31) { c*=vec3(1.,1.05,1.12);return -1;}
    if(id==60) { c*=vec3(1.08,.87,.77); c+=vec3(.83,.26,.047)*alert*(.19+1.4*beam);return -1; }
    if(id==61){c*=1.38;return -1;}
    if(id==62){c=vec3(1.45,.89,.31);return -1;}
    if(id==30)c*=.87+.09*cos(48.*pos.x);
    if(id==33)c*=.96+.04*sin(42.*pos.z);
    if(id==34)k*=.91;
    c*=k*vec3(.92,.985,1.03);
    c+=vec3(.31,.215,.11)*sun*(id==32?.84:.57)*clamp(c.r+.22,.2,1.);
    c+=vec3(.78,.039,.006)*alert*(.19+beam)/(1.+1.5*dot(d,d));
    c+=vec3(.98,.61,.22)*blast/(1.+19.*dot(d,d));
    return -1;
}
