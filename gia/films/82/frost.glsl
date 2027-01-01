uniform float circle;
uniform float report;
uniform float polish;
float scuff(vec2 p,float radius,float start){
    float r=length(p)-radius;
    float arc=mod(atan(-p.x,-p.y)-start+6.283185,6.283185);
    float wall=1.-smoothstep(.111,.158,abs(r));
    float tread=.78+.18*smoothstep(-.7,.45,sin(r*137.));
    return wall*tread*step(arc,circle);
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id==64){c=c*.36+.64*vec3(.95,.646,.568);return -1;}
    if(id==60){
        vec2 p=pos.xz;
        vec2 grain=mapAt(tex,uv*vec2(.81,6.7)).rg;
        float strip=sin(p.x*.77+p.y*2.2+grain.r*5.);
        float rake=sin(p.y*8.+p.x*1.86+grain.r*4.);
        float grazing=pow(1.-abs(v.y),4.);
        c*=.88+.132*grain.x+.052*strip+.027*rake;
        c+=vec3(.20,.056,.022)*(grazing+.053*rake);
        float bank=zone(p,vec2(2.26,33.43),vec2(2.,2.07));
        c*=1.-.32*bank;
        c+=.047*smoothstep(.932,1.,sin(p.y*15.+p.x*3.1+grain.y*.8))*smoothstep(1.04,1.21,grain.r);
        float r=length(p-vec2(0.,8.05))+.024*(grain.y-1.);
        vec3 house=r<.32?vec3(.88,.91,.92):r<.82?vec3(.84,.124,.112):r<1.37?vec3(.91,.95,.96):vec3(.078,.286,.467);
        if(r<1.96)c=mix(c,house,.976);
        if(abs(p.x)<2.22 && p.y>1.47 && p.y<11.6){
            if(abs(p.y-2.)<.041 || abs(p.y-11.47)<.036)c=mix(c,vec3(.72,.08,.1),.84);
            if(abs(p.y-8.05)<.012 || abs(p.x)<.012)c*=.75;
        }
        if(circle>0.){
            vec2 q=p-vec2(0.,40.65);
            float track=max(scuff(q,3.366,-.382),scuff(q,5.055,-.251));
            track=max(track,max(scuff(q,3.368,.355),scuff(q,4.981,.237)));
            c=mix(c,vec3(.078,.107,.158)*grain.r,min(1.,track*1.05));
        }
        c=stageFar(c*stageLight(n)*contactShade(pos)*carShade(pos));
        return -1;
    }
    int surface=stagePaint(id,c,n,v,loc);
    if(id==62 || id==63){
        vec3 ref=reflect(-v,n);
        float edge=pow(1.-abs(dot(n,v)),3.);
        float gloss=pow(max(0.,dot(ref,normalize(vec3(-.62,.64,.45)))),17.);
        c+=vec3(.99,.89,.77)*(.49*gloss+.165*edge)*(.24+polish);
    }
    return surface;
}
void paintedMain();
void main(){
    paintedMain();
    if(cabin==2){
        float edge=pow(1.-abs(dot(normalize(eye-pos),normalize(nor))),3.);
        result+=vec3(.67,.87,1.)*.132*edge;
    }
    if(report>0.)result+=report*vec3(1.,.55,.18)*exp(-2.3*length(pos-vec3(.9,1.445,.72)));
}
#define main paintedMain
