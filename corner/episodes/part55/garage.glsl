int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc){
    if(id>=60){
        float edge=1.-abs(dot(n,v));
        vec3 l=stageLight(n);
        if(id==60){
            c=c*l+.37*pow(abs(dot(normalize(v+stageSun),n)),18.)*vec3(1.,.86,.45)+edge*edge*.13;
        }else if(id==61)c*=vec3(.85)+.22*l;
        else c*=l+.14*edge;
        return -1;
    }
    int mat=stagePaint(id,c,n,v,loc);
    if(cabin==2 && id==11){
        c*=artist==1?vec3(1.16,1.16,1.12):vec3(1.38,1.34,1.28);
        if(artist==3)c*=vec3(1.22,1.28,1.32);
    }
    if(id==30){
        float halo=exp(-1.6*pow(abs(pos.y-1.86),2.));
        c*=.82+.24*halo+.075*sin(pos.x*1.7+pos.z*.7);
        if(pos.y<.015){
            c+=.064*zone(pos.xz,vec2(-.56,.56),vec2(3.4,3.8))*vec3(1.,.72,.43);
        }
    }
    return mat;
}
