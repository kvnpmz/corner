uniform float level;
uniform float swell;
uniform float tied;
uniform float flash;
uniform float signalAge;
float brush(vec2 p) {
    vec2 a=floor(p),b=smoothstep(vec2(.12),vec2(.88),fract(p));
    vec4 v=fract(vec4(a.xyxy+vec4(0,0,1,1))*.1031);
    v=fract(41.73*(v.xxzz+v.ywyw*1.87)*(.55+v.ywyw+v.xxzz));
    return mix(mix(v.x,v.z,b.x),mix(v.y,v.w,b.x),b.y);
}
float stroke(vec2 p,vec2 a,vec2 b){
    vec2 u=b-a;
    return length(p-a-u*clamp(dot(p-a,u)/dot(u,u),0.,1.));
}
float lettering(vec2 p,int k){
    vec2 a=vec2(-40.,61.), b=vec2(40.,61.), g=-b, h=-a;
    vec2 l=vec2(-40.,0.),r=-l;
    float left=stroke(p,a,g);
    float right=stroke(p,b,h);
    float top=stroke(p,a,b), base=stroke(p,g,h);
    if(k==0){
        float upper=abs(length(p-vec2(-10.,30.5))-30.5);
        float lower=abs(length(p-vec2(10.,-30.5))-30.5);
        float ends=min(stroke(p,vec2(-10.,61.),vec2(35.,61.)),stroke(p,vec2(-36.,-61.),vec2(10.,-61.)));
        float mid=stroke(p,vec2(-10.,0.),vec2(10.,0.));
        return min(min(ends,mid),min(p.x< -10.?upper:200.,p.x>10.?lower:200.));
    }
    if(k==1||k==7) return min(min(left,min(top,base)),stroke(p,l,vec2(29.,1.)));
    if(k==2||k==13) return min(min(left,right),stroke(p,a,h));
    if(k==3){
        float loop=abs(length(vec2(p.x,max(abs(p.y)-21.,0.)))-40.);
        return min(left,p.x>0.?loop:stroke(vec2(p.x,abs(p.y)),a,vec2(0.,61.)));
    }
    if(k==4) return min(min(left,right),stroke(vec2(abs(p.x),p.y),b,vec2(0.,-8.)));
    if(k==6){
        float hook=abs(length(p-vec2(7.,30.))-31.);
        float bars=min(stroke(p,a,vec2(7.,61.)),stroke(p,l,vec2(7.,-1.)));
        return min(min(left,bars),min(p.x>7.?hook:200.,stroke(p,vec2(-7.,0.),h)));
    }
    if(k==8) return min(left,base);
    if(k==10) return min(top,stroke(p,vec2(0.,61.),vec2(0.,-61.)));
    if(k==11) return min(stroke(p,vec2(0.,61.),vec2(0.,-61.)),stroke(vec2(p.x,abs(p.y)),vec2(-25.,61.),vec2(25.,61.)));
    return abs(length(vec2(p.x,max(abs(p.y)-21.,0.)))-40.);
}
vec3 signalSmoke(vec3 c,vec3 d,float grain){
    vec3 up=vec3(0.,.920505,.390731);
    vec3 axis=vec3(0.,.390731,-.920505);
    vec2 q=vec2(d.x,dot(d,up))*1203.66/max(dot(d,axis),.01);
    float t=signalAge;
    q.x-=.1*t;
    q.y+=.002*t*t;
    c+=vec3(.94,.41,.106)*exp(-abs(t-13.)*.44-length(q-vec2(0.,100.))*.005);
    if(t<15.||q.y>425.||q.y< -210.) return c;
    float row=clamp(floor((397.-q.y)/195.),0.,2.);
    float w=row==2.?97.:126.;
    float n=row==2.?6.:4.;
    float i=clamp(floor(q.x/w+n*.5),0.,n-1.);
    int k=int(row*4.+i);
    vec2 p=q-vec2(w*(i+.5-n*.5),300.-row*195.);
    float start=16.+row*7.+(i+.5)*1.32;
    float age=t-start;
    float lit=smoothstep(-1.,2.,age-p.x*.018-p.y*.009);
    if(lit<.001) return c;
    float fleck=brush(q*.22+vec2(t*.08,-t*.15));
    p.x-=.045*p.y+1.7*sin(q.y*.084+float(k))+(brush(q*.087)-.5)*4.;
    p.y+=2.7*sin(q.x*.044+row)+1.6*sin(q.x*.1+t*.04)+3.*(fleck-.5);
    p.x*=row==2.?1.24:1.;
    float f=lettering(p,k);
    float hot=exp(-.22*max(age,0.));
    float rag=1.6*grain+2.4*(brush(q*.17)-.5)+2.1*(fleck-.5);
    float dist=max(0.,f+rag-2.*hot);
    float glow=exp(-.0022*dist*dist);
    vec3 plume=mix(c,vec3(.72,.058,.086),glow*.83);
    plume=mix(plume,vec3(1.16,.133,.032),1.-smoothstep(10.,15.,dist));
    plume=mix(plume,vec3(1.31,.60,.095),1.-smoothstep(6.,10.5,dist));
    plume=mix(plume,vec3(1.55,1.16,.62),1.-smoothstep(3.,7.,dist));
    return mix(c,plume+vec3(.6,.47,.11)*glow*(hot+.20*fleck),lit);
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id==70){ c=c*1.32+vec3(.26,.046,.006); return -1; }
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
        if(signalAge>=0.) c=signalSmoke(c,d,gr);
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
    int finish=stagePaint(id,c,n,v,loc);
    if(flash>0.) c+=vec3(.58,.255,.092)*flash*exp(-3.75*length(pos-vec3(.77,1.61,.23)));
    return finish;
}
