uniform float level;
uniform float swell;
uniform float tied;
float brush(vec2 p) {
    vec2 a=floor(p),b=smoothstep(vec2(.12),vec2(.88),fract(p));
    vec4 v=fract(vec4(a.xyxy+vec4(0,0,1,1))*.1031);
    v=fract(41.73*(v.xxzz+v.ywyw*1.87)*(.55+v.ywyw+v.xxzz));
    return mix(mix(v.x,v.z,b.x),mix(v.y,v.w,b.x),b.y);
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id==61){
        vec3 d=-v;
        float gr=c.r-1.;
        float cloud=.57*brush(d.xy*vec2(9,36))+.30*brush(d.xy*vec2(23,90))+.13*brush(d.xy*vec2(90,201));
        float h=d.y+.011*gr;
        c=mix(vec3(1.21,.69,.34),vec3(.33,.58,.81),smoothstep(.02,.44,h));
        c=mix(c,mix(vec3(1.12,.77,.57),vec3(.45,.44,.61),smoothstep(.22,.8,h)),.66*smoothstep(.46,.71,cloud+.16*gr));
        float sun=length(d.xy-vec2(-.163,.167));
        c+=vec3(.94,.65,.26)*(.43*exp(-sun*6.)+.77*(1.-smoothstep(.04,.042,sun)));
        c+=.24*gr;
        return -1;
    }
    if(id>=62&&id<=64){
        float mist=exp(-max(0.,pos.y-level)*.50);
        c=c*vec3(.91,.98,1.06)+vec3(.24,.18,.13)*mist+.12*exp(-abs(v.x-.17)*6.);
        return -1;
    }
    if(id==60){
        vec2 a=pos.xz;
        float gr=c.r-1.;
        float t=swell;
        float wake=sin(a.x*5.-a.y*15.-t*2.2)+.7*sin(28.*a.y+3.*a.x+t*2.7);
        float p=brush(a*vec2(2.8,16.)+vec2(.17*t+.16*wake,t*1.55));
        float q=brush(a*vec2(7.1,41.)+vec2(-t*.4+.21*wake,-t*2.3));
        float u=.17*wake+.56*p+.28*q+gr*.64;
        float far=1.-smoothstep(.01,.32,v.y);
        vec3 pool=mix(vec3(.035,.17,.247),vec3(.21,.54,.61),smoothstep(.12,.77,u));
        c=mix(pool,vec3(.52,.62,.69)+vec3(.12,.09,.06)*wake,far);
        c+=vec3(.26,.34,.34)*smoothstep(.80,.97,u);
        c+=vec3(1.,.71,.36)*exp(-8.*abs(.16-v.x+.09*wake))*(.3+.72*smoothstep(.39,.65,u))*(far+.27);
        vec2 edge=vec2(a.x,abs(a.y)-.54+.13*a.x*a.x);
        float boat=(1.-smoothstep(1.04,1.41,abs(a.x)))*exp(-4.*abs(edge.y))*(1.-smoothstep(.56,.71,level));
        float nearRaft=tied*exp(-6.*length(max(abs(a-vec2(0.,.78))-vec2(.62,.38),0.)));
        c=mix(c,vec3(.35,.11,.09),.64*boat*(1.15-p));
        c*=1.-.39*nearRaft;
        c+=vec3(.82,.88,.83)*smoothstep(.42,.94,(boat+nearRaft)*(.28+u))*smoothstep(.35,.68,q);
        return -1;
    }
    if(id==65){ c*=.5; }
    if(id==67){ c*=.67+.33*smoothstep(level-.023,level+.047,pos.y); }
    if(id==68){ c=c*(.87+.17*n.y)+.053; return -1; }
    return stagePaint(id,c,n,v,loc);
}
