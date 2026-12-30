uniform float spark;
uniform float house;
uniform float runaway;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    int mat=stagePaint(id,c,n,v,loc);
    if(cabin==2){
        if(id!=15){
            float rim=pow(1.-abs(dot(n,v)),2.)*max(0.,dot(n,vec3(.56,.64,-.45)));
            c+=vec3(.32,.18,.115)*rim;
            c+=spark*vec3(.39,.25,.12);
        }
        return mat;
    }
    if(id==60 || id==61 || id==30){
        float falloff=length((pos.xy-vec2(.28,1.42))*vec2(1.25,.73));
        float pool=1.-smoothstep(.23,.98,falloff);
        if(house>0.5){
            if(id==61){
                c*=.74+.64*pool;
                c+=vec3(.18,.076,.036)*pool;
                vec2 a=pos.xy-vec2(.39,1.54);
                float silhouette=zone(a,vec2(0.,0.),vec2(.145,.197))+
                    zone(a,vec2(.03,-.56),vec2(.267,.542));
                c*=1.-.53*min(1.,silhouette);
                if(runaway>0.){
                    for(int i=0;i<12;i++){
                        float t=float(i);
                        vec2 p=vec2(.14+sin(5.*t)*(.2+.87*runaway),1.29+runaway*(.54+.47*cos(7.*t)));
                        c+=vec3(1.,.022,.01)*zone(pos.xy,p,vec2(.018));
                    }
                }
            }
            if(id==30)c*=.58+.69*(1.-smoothstep(.275,1.22,length(pos.xz-vec2(.155,.057))));
        }else{
            if(pos.z< -6.){
                c*=vec3(.62,.66,.94);
                c+=vec3(.236,.135,.081)*zone(pos.xz,vec2(.52,-9.84),vec2(2.,2.7));
            }
            c*=1.-.34*smoothstep(2.8,5.6,-pos.z);
        }
    }
    c+=spark*vec3(.5,.25,.119)*(0.56+2.7*zone(pos.xy,vec2(-.8,2.08),vec2(.257,.28)));
    return mat;
}
