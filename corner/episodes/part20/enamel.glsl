uniform mat3 castTurn;
uniform mat3 carInv;
uniform vec3 carPos, sunDir, phone;
uniform int stock, place;
uniform float lamp;
uniform vec4 people;
// Broad, stable pigment islands. Edges and chalk run along stamped panels.
vec3 enamel(vec3 n,vec3 v){
    vec3 body=carInv*(pos-carPos);
    vec2 t=uv*vec2(1.6,3.15);
    vec3 tooth=mapAt(tex,t*.68);
    // Dry colour in bands across the hood, with a narrower run down each wing.
    vec2 stripe=uv*vec2(32.,92.);
    vec2 cell=floor(stripe+vec2(.28,.41)*(tooth.g-1.));
    float dab=fract(dot(mod(cell,251.),vec2(.183,.719))+.041*mod(cell.x*cell.y,37.));
    float ink=.055+.855*dab+.23*(tooth.r-1.);
    vec3 pink=mix(vec3(.86,.295,.45),vec3(1.214,.614,.707),ink);
    pink=mix(pink,vec3(1.07,.445,.426),.47*smoothstep(.72,.88,dab));
    float across=abs(body.x);
    float edge=1.-smoothstep(.0,.021,abs(body.y-.785+.055*body.z));
    float arch=1.-smoothstep(.0,.032,abs(length(vec2(min(abs(body.z-1.17),abs(body.z+1.255)),body.y-.312))-.404));
    float hood=1.-smoothstep(.0,.065,abs(across+.088*body.z-.724));
    float mark=max(hood*step(.91,body.z),max(edge,arch)*step(.75,across));
    float dust=(1.-smoothstep(.22,.54,body.y+.14*(tooth.g-1.)))*(.54+.32*arch);
    vec3 base=mix(pink,vec3(.49,.321,.285),dust);
    float sun=smoothstep(-.38,.91,dot(n,sunDir));
    vec3 c=base*(vec3(.59,.56,.68)+vec3(.51,.41,.33)*sun+.12*n.y)*clamp(.796+.204*tooth.r,.89,1.117);
    float rake=smoothstep(.99,1.08,mapAt(tex,t*vec2(.5,1.9)).g);
    c+=vec3(.49,.405,.326)*(mark*(.22+.78*rake)+.36*rake*smoothstep(.86,1.,dot(n,normalize(v+sunDir))));
    return c;
}
int episode(int id,inout vec3 c, vec3 n,vec3 v,vec3 loc){
    vec3 q=pos;
    float d=length(eye-q);
    float sun=clamp(.31+.69*dot(sunDir,n),0.,1.);
    float bar=1.-smoothstep(.59,.7,abs(q.z+.7*q.x+.28*q.y+.63));
    vec3 light=place==1 ? vec3(.705,.762,.88)+vec3(.64,.47,.24)*bar*sun : vec3(.665,.676,.795)+sun*vec3(.525,.43,.285);
    if(id==40 && stock==0)c=enamel(n,v);
    else if(id>=40 && id<=59) {
        coupePaint(id,c,n,v);
        if(id==46 && abs((carInv*(pos-carPos)).x)>.731)c+=vec3(1.45,.36,.016)*lamp;
        if(id==49)c=vec3(1.,.42,.047)*(.39+2.2*lamp);
        if(id==41)return -1;
    } else if(id>=10 && id<30){
        int kind=seated(id,c,castTurn*n,castTurn*v,loc);
        if(id==15)return kind;
        // Keep the sunlit cheek bounce out of the cavity behind the lower lip.
        if(artist==1 && (id==11 || id==21)){
            float lip=zone(col.xy,vec2(0.,-70.),vec2(23.,5.2));
            float cavity=smoothstep(74.,84.,col.z)*(1.-smoothstep(96.,101.,col.z));
            c*=1.-.82*lip*cavity;
        }
        c*=artist==1?1.17:1.04;
        if(place==1)c*=vec3(.91,.954,1.07)+.19*bar;
        if(artist==0)c+=vec3(.101,.066,.085)*(1.-smoothstep(.18,.5,length(q-phone)));
        return kind;
    } else if(id==-19) {
        float h=smoothstep(-.06,.55,-v.y);
        c=mix(vec3(1.12,.868,.66),vec3(.29,.54,.84),h)+.11*(c-.6);
        return -1;
    } else if(id==-31 || id==-32){
        c= id==-31 ? c*1.22 : col;
        return -1;
    } else if(id<=-10){
        c*=light;
        if(id==-13){
            vec3 r=carInv*(pos-carPos);
            float ao=1.-smoothstep(-.08,.4,max(abs(r.x)-1.,abs(r.z)-2.1));
            vec2 p=q.xz;
            vec2 shadow=normalize(sunDir.xz);
            for(int i=0;i<2;i++){
                vec2 h=p-(i==0?people.xy:people.zw);
                ao=max(ao,.7*exp(-dot(h,h)*7.));
                for(int j=-1;j<=1;j+=2){
                    vec2 leg=h-vec2(float(j)*(i==0?.435:.135),.09);
                    vec2 foot=leg*vec2(10.,6.);
                    ao=max(ao,1.-smoothstep(.52,1.57,length(foot)));
                    leg+=shadow*clamp(-dot(leg,shadow),0.,1.95);
                    ao=max(ao,.58*(1.-smoothstep(.06,.16,length(leg))));
                }
                h+=shadow*clamp(-dot(h,shadow),1.78,3.31);
                ao=max(ao,.62*(1.-smoothstep(.23,.415,length(h))));
            }
            c*=1.-.66*ao;
        }
    } else return 0;
    if(id>39 && place==1)c*=.79+.31*bar;
    c=mix(c,vec3(.986,.8,.697),.79*smoothstep(14.,79.,d));
    return -1;
}
