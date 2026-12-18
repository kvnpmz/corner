uniform float travel;
uniform float washScale;
float dapple(vec3 p){
    float lane=travel+p.z-1.6*p.x+.76*p.y;
    return smoothstep(-.48,.67,sin(.342*lane)+.43*sin(.967*lane)+.23*sin(.107*lane));
}
vec3 sky(vec3 d){
    float k=smoothstep(-.08,.44,d.y);
    float sunlight=pow(max(0.,dot(d,normalize(vec3(-.6,.24,-.7)))),6.);
    return mix(vec3(1.,.795,.635),vec3(.317,.569,.809),k)+sunlight*vec3(.48,.269,.085);
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    float d=dapple(pos);
    if(id==-19){
        c=sky(-v)+.068*(c-.6);
        return -1;
    }
    if(id==-15){
        vec4 leaf=texture(tex,uv);
        if(leaf.a<.5) discard;
        c=col*leaf.rgb*(vec3(.77,.83,.88)+vec3(.51,.42,.29)*uv.y);
    }
    if(id==-11){
        float occlusion=exp(-pow(abs(pos.x*.86),4.)-pow(abs(pos.z*.438),6.));
        c*=vec3(.70,.71,.83)+vec3(.39,.31,.2)*d;
        c*=1.-.78*occlusion;
        vec2 tyre=vec2(abs(pos.x)-.865,min(abs(pos.z-1.17),abs(pos.z+1.255)));
        c*=1.-.63*exp(-dot(tyre*vec2(4.,2.8),tyre*vec2(4.,2.8)));
        c+=.06*smoothstep(.04,.3,-v.y)*vec3(1.,.77,.4);
    }
    if(id==-12)c*=(.88+.22*n.y-.19*n.x)*(.93+.12*d);
    if(id<=-10) {
        c=mix(c,sky(-v),smoothstep(29.,81.,length(eye-pos)));
        return -1;
    }
    if(id>=40 && id<=59){
        coupePaint(id,c,n,v);
        if(id==52){float cue=min(abs(time*30.-1000.),abs(time*30.-1007.));c*=.6+1.65*(1.-smoothstep(.0,3.8,cue));}
        if(id==41){
            float reflection=.5+.5*sin(pos.x*6.+travel*.216+pos.y*12.);
            c+=vec3(.032,.04,.067)*reflection;
        }else{
            c*=mix(vec3(.79,.80,.94),vec3(1.13,1.07,1.01),d);
            if(id==40)c+=vec3(.1,.085,.047)*smoothstep(.85,1.,sin(travel*.43+4.*pos.z+pos.x*3.))*max(n.y,0.);
        }
        return -1;
    }
    if(id>=10 && id<30){
        int kind=seated(id,c,n,v,loc);
        if(id==11 && artist==1){float mark=mapAt(skin,(col.xy+.43*col.z)*.013).r-1.;c*=(1.+.65*washScale*mark)/(1.+.65*mark);}
        if(id==15)return kind;
        float beam=smoothstep(.39,.92,sin(.51*travel+pos.x*6.2-pos.y*5.));
        float w=artist==1?1.18:1.0;
        c*=w*mix(vec3(.934,.947,1.01),vec3(1.061,1.03,1.014),d);
        if(id==17||id==22)c+=beam*vec3(.091,.061,.021);
        return kind;
    }
    return 0;
}
