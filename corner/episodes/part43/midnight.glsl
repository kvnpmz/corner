uniform float raised,glow,age;

// Broad pools of reflected light, each echoing one distant report.
vec3 fireworks(){
    float u = mod(time+.18,6.);
    float amber = exp(-9.*pow(abs(u-.58),2.));
    float rose = exp(-8.*pow(abs(u-2.31),2.));
    float sea = exp(-6.*pow(abs(u-4.05),2.));
    return vec3(.45,.26,.03)*amber + vec3(.46,.03,.21)*rose + vec3(.03,.27,.50)*sea;
}

float bloom(vec2 p,float t){
    float s=clamp(t,0.,1.4);
    p.y+=.048*s*s;
    float a=atan(p.y,p.x);
    float r=length(p);
    float j=floor(a*3.5+.5);
    float tips=(.19+.041*cos(j*26.7))*(1.-exp(-2.*s));
    float rays=abs(sin(11.*a))*r;
    float sparks=(1.-smoothstep(.0005,.006,rays))*smoothstep(.008,.083,r);
    sparks*=1.-smoothstep(.001,.045,abs(r-tips));
    return sparks*smoothstep(.0,.26,s)*(1.-smoothstep(.84,1.5,s));
}

int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    vec3 burst = fireworks();
    if(id==60){
        float edge=.973+.318*raised+.027*pos.z-pos.y;
        vec3 inside=texelFetch(coupeView,ivec2(gl_FragCoord.xy),0).rgb;
        float streak=pos.z*.86+.48*edge;
        float stripe=smoothstep(.02,.028,streak)-smoothstep(.098,.11,streak);
        float rim=1.-smoothstep(.0,.048,edge);
        c=inside*vec3(.68,.72,.85)+vec3(.051,.078,.145);
        c+=vec3(.057,.082,.107)*(stripe+rim);
        c+=vec3(.42,.52,.54)*(1.-smoothstep(.001,.004,edge));
        c+=vec3(.97,.52,.14)*bloom(pos.zy-vec2(.074,1.206),age+.04);
        c+=vec3(.94,.15,.51)*bloom(pos.zy-vec2(-.211,1.17),age-.38);
        if(time<1.9)c+=vec3(.96,.46,.13)*bloom(pos.zy-vec2(-.25,1.14),time+.25);
        return -1;
    }
    if(id>=40 && id<=59){
        int r=coupePaint(id,c,n,v);
        float edge=pow(1.-max(0.,dot(n,v)),2.);
        if(id==40){
            c*=vec3(.87,.75,1.02)+burst;
            c+=vec3(.12,.04,.18)*edge+.18*burst;
        }else{
            c*=vec3(.74,.72,.94)+.45*burst;
            if(id>=56)c+=vec3(.28,.135,.05)*zone(pos.xy,vec2(.10,.766),vec2(.10,.085))*smoothstep(.31,.39,pos.z);
            if(id==56)c+=.06*vec3(1.,.45,.12)*zone(pos.xy,vec2(.0,.755),vec2(.18,.08));
        }
        return r;
    }
    if(id>=10 && id<30){
        int r=seated(id,c,n,v,loc);
        if(id==11 && artist==1)c*=vec3(1.1,1.18,1.29);
        float dash = zone(pos.xy,vec2(.39,1.145),vec2(.155,.126))*max(n.z,0.);
        c*=vec3(1.,1.,1.)+vec3(.175,.045,.075)*dash;
        if(id!=15){
            if(artist==1)c+=vec3(.09,.052,.029)*max(0.,n.z)*smoothstep(1.47,1.65,pos.y);
            c*=vec3(.97,.95,1.095)+.52*burst*(.6+.4*n.y);
            c+=.045*vec3(.7,.34,.15)*max(0.,-n.z);
            if(artist==0)c+=glow*vec3(.08,.129,.18)*max(0.,-n.y+.12);
        }
        return r;
    }
    if(id==30){
        float shade=zone(pos.xz,vec2(0.),vec2(1.26,2.71));
        c*=(vec3(.38,.4,.66)+burst*.28)*(1.-.75*shade)*contactShade(pos);
        c+=vec3(.31,.115,.052)*smoothstep(1.,5.,-pos.z);
        return -1;
    }
    if(id==31){
        c*=(vec3(.29,.31,.57)+burst*.23)*(.84+.14*n.z+.15*n.y-.09*n.x);
        c+=vec3(.29,.105,.038)*zone(pos.xy,vec2(-3.,1.78),vec2(4.1,1.3))*smoothstep(4.,5.,-pos.z);
        c+=vec3(.025,.03,.072);
        return -1;
    }
    if(id==32 || id==35){
        c*=vec3(1.1,1.,.94);
        return -1;
    }
    if(id==33 || id==36){
        c*=(.8+.19*n.y+.1*n.x)+.35*burst;
        if(id==36)c+=.17*vec3(1.,.76,.23)*max(0.,n.z);
        return -1;
    }
    if(id==34){
        c=texture(tex,uv).rgb;
        return -1;
    }
    return 0;
}
