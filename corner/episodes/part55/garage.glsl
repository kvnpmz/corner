uniform float hit;
uniform float lamp;
uniform float stamp;
uniform float pat;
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
    if(cabin==2 && artist==0 && id==5 && time>=44.6 && time<46.03) {
        float overhead=max(0.,dot(n,normalize(vec3(-.41,.87,.35))));
        c*=vec3(1.17,1.14,1.10)+.72*overhead;
    }
    if(cabin==2 && id==11){
        c*=artist==1?vec3(1.16,1.16,1.12):vec3(1.38,1.34,1.28);
        if(artist==3) {
            c*=vec3(1.15,1.19,1.24);
            if(time>53.) c=mix(c,vec3(dot(c, vec3(.27,.53,.2)))*1.76,.55);
            vec2 spot=vec2(.047-.069*smoothstep(29.93,30.84,time),1.298);
            c+=lamp*vec3(.909,.811,.48)*zone(pos.xy,spot,vec2(.044,.04))*smoothstep(.15,.207,pos.z);
        }
    }
    if(id==30){
        float halo=exp(-1.6*pow(abs(pos.y-1.86),2.));
        c*=.82+.24*halo+.075*sin(pos.x*1.7+pos.z*.7);
        if(pos.y<.015){
            c+=.064*zone(pos.xz,vec2(-.56,.56),vec2(3.4,3.8))*vec3(1.,.72,.43);
        }
    }
    if(id==40) {
        c*=1.-.68*zone(pos.xz,vec2(-.449,-.078),vec2(.087,.092))*pat;
        c*=1.-.47*zone(pos.xz,vec2(.443,-.154),vec2(.142,.148))*stamp;
        c*=1.-.39*zone(pos.xz,vec2(-.127,.018),vec2(.24,.194))*(1.-smoothstep(38.37,39.0,time));
    }
    if(id==30 && pos.y>.023){
        float pool=pow(max(.0,.5+.5*sin(2.28*pos.x+.5*pos.z-1.26)),4.);
        c+=.082*vec3(.69,.92,1.)*pool*max(0.,n.z);
    }
    if(hit>0.)c+=hit*vec3(1.,.55,.097)*.108/(.13+dot(pos-vec3(-1.403,1.531,3.759),pos-vec3(-1.403,1.531,3.759)));
    return mat;
}
