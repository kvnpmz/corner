uniform float night,bang,turned,headed;

float hash61(vec2 p){
    vec3 q=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}

vec3 dome(vec3 p){
    vec3 d=normalize(p-vec3(0.,1.5,0.));
    float a=atan(d.x,d.z),h=d.y;
    float broad=mapAt(tex,vec2(a*.8,h*5.3+.05*sin(a*7.))).r-1.;
    float fine=mapAt(tex,vec2(a*3.1,h*17.)).r-1.;
    float west=.5+.5*cos(a);
    float k=h+.075*broad+.03*fine;
    vec3 low=mix(vec3(.335,.40,.56),vec3(.93,.70,.60),pow(west,3.));
    vec3 mid=mix(vec3(.20,.28,.50),vec3(.45,.50,.71),west);
    vec3 top=vec3(.085,.145,.35);
    vec3 c=mix(low,mid,smoothstep(-.02,.17,k));
    c=mix(c,top,smoothstep(.10,.74,k));
    float cloud=smoothstep(.05,.26,broad+.5*fine)*smoothstep(.02,.09,h)*(1.-smoothstep(.2,.44,h));
    c=mix(c,mix(vec3(.36,.39,.57),vec3(.86,.60,.60),west*west),.42*cloud);
    vec3 dark=mix(vec3(.085,.12,.25),vec3(.028,.042,.115),smoothstep(-.02,.62,k));
    vec2 g=vec2(a*26.,asin(clamp(h,-1.,1.))*26.);
    vec2 cell=floor(g);
    float lucky=hash61(cell+7.);
    vec2 at=vec2(hash61(cell+3.),hash61(cell+19.))*.7+.15;
    float star=step(.70,lucky)*(1.-smoothstep(.02,.055+.05*lucky*lucky,length(fract(g)-at)))*smoothstep(.05,.2,h);
    dark+=vec3(.72,.78,.95)*star*(.35+.9*fract(lucky*41.));
    return mix(c,dark,night);
}

vec3 place(vec3 n){
    return stageCool+stageWarm*max(0.,dot(n,stageSun))+vec3(.02,.025,.045)*max(0.,n.y);
}

int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id==61){c=dome(pos);return -1;}
    if(id==60){
        float deep=mapAt(tex,uv*vec2(1.,.5)).r;
        c*=place(n)*(.72+.36*deep);
        c*=mix(.62,1.,smoothstep(-.1,.7,pos.y));
        c=stageFar(c+bang*vec3(.5,.33,.16)*max(0.,n.z));
        return -1;
    }
    if(id==62){
        c*=place(n)*(.80+.24*mapAt(tex,uv*2.3).g);
        c=stageFar(c);
        return -1;
    }
    if(id==63){
        c*=place(n)*1.16;
        return -1;
    }
    if(id==64){
        float far=smoothstep(8.,92.,pos.z);
        c*=place(n)*(.78+.26*mapAt(tex,uv*1.7).g);
        c=mix(c,mix(vec3(.40,.44,.60),vec3(.06,.085,.18),night),.80*far);
        return -1;
    }
    if(id==65){
        float far=smoothstep(8.,92.,pos.z);
        float red=1.-smoothstep(turned-4.,turned+1.,pos.z);
        float lit=smoothstep(headed-.9,headed+.2,pos.z);
        vec3 lamps=mix(vec3(.98,.86,.62),vec3(1.0,.12,.09),red);
        c=c*place(n)*mix(.60,.34,red*lit)+lit*lamps*mix(.20+.95*far,.40+.80*far,red)*(.75+.3*mapAt(tex,uv*3.).r);
        return -1;
    }
    if(id==66){
        float d=length(pos.xz);
        float shade=.90+.20*dot(n,normalize(vec3(-.6,.5,-.5)));
        c*=shade*(.86+.16*mapAt(tex,uv*2.).r);
        float mist=1.-smoothstep(-13.,2.+.06*d,pos.y);
        c=mix(c,vec3(.52,.53,.67),(.32+.003*d)*mist);
        c=mix(c,vec3(.045,.066,.15)+.10*c,night);
        return -1;
    }
    if(id==68){
        c*=mix(place(n),stageCool+stageWarm*.7,.6)*1.10+vec3(.20,.17,.11);
        return -1;
    }
    if(id==67){
        float k=max(0.,dot(n,stageSun));
        c*=stageCool*1.05+stageWarm*k*1.1;
        c+=vec3(.30,.33,.40)*pow(max(0.,dot(reflect(-v,n),normalize(stageSun+vec3(0.,.35,0.)))),14.);
        c+=vec3(.10,.12,.17)*pow(1.-abs(dot(n,v)),3.);
        return -1;
    }
    int mat=stagePaint(id,c,n,v,loc);
    if(cabin==2 && mat>=0){
        vec3 tint=mix(vec3(.93,.95,1.07),vec3(.66,.71,.93),night);
        c*=tint*(1.+.85*night*exp(-2.2*max(c.r,max(c.g,c.b))));
        c+=bang*vec3(.30,.19,.09)*smoothstep(.9,1.9,pos.y);
    }
    return mat;
}
