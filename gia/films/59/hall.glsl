// The flashlight, the glow of a few lamps and the picture on the little screen.
uniform vec4 torchAt;       // where the flashlight is and how strong
uniform vec4 torchWay;      // where it points and the cosine of its half angle
uniform vec4 lampAt[5];     // place and reach in metres
uniform vec4 lampInk[5];    // colour and strength
uniform float message;      // 1 while the picture is what the keypad's camera sees
uniform float dawn;         // 1 in this morning's picture

vec3 lamps(vec3 n){
    vec3 sum=vec3(0.);
    if(torchAt.w>0.){
        vec3 d=pos-torchAt.xyz;
        float l=max(length(d),.001);
        d/=l;
        float a=dot(d,torchWay.xyz);
        float edge=torchWay.w;
        float spot=smoothstep(edge-.004,edge+.018,a);
        float core=smoothstep(edge+.012,1.,a);
        float ring=smoothstep(edge-.002,edge+.010,a)*(1.-smoothstep(edge+.012,edge+.040,a));
        float spill=smoothstep(edge-.24,edge,a)*.13;
        float face=.30+.70*max(0.,dot(n,-d));
        sum+=vec3(1.,.92,.70)*torchAt.w*face*(spot*(.72+.50*core)+.16*ring+spill)/(1.+.10*l*l);
    }
    for(int i=0;i<5;i++){
        if(lampInk[i].w<=0.) continue;
        vec3 q=lampAt[i].xyz-pos;
        float r=length(q)/lampAt[i].w;
        sum+=lampInk[i].rgb*lampInk[i].w*(.32+.68*max(0.,dot(n,normalize(q))))*exp(-r*r);
    }
    return sum;
}

int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    vec3 raw=c;
    if(id==62){
        // Metal, plastic and glass that people handle. A soft light and 1 small highlight.
        float k=max(0.,dot(n,stageSun));
        c*=mix(vec3(.80,.78,.84),vec3(1.),dawn)*(.78+.34*k+.10*n.y);
        c+=raw*lamps(n)*.75;
        c+=vec3(.30,.27,.21)*pow(max(0.,dot(reflect(-v,n),normalize(stageSun+vec3(0.,.25,.35)))),18.);
        return -1;
    }
    int mat=stagePaint(id,c,n,v,loc);
    if(mat<0 && (id<10 || id>=30)) c+=raw*lamps(n);
    return mat;
}
