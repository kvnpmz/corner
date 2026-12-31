uniform float club;
uniform float bounce;
uniform float flare;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    if(id==60) {
        c=c*vec3(1.23,1.07,.82)+vec3(.1,.041,.01);
        return -1;
    }
    int mat=stagePaint(id,c,n,v,loc);
    if(id==62) c=c*vec3(1.17,1.12,.94)+vec3(.15,.076,.008);
    if(flare>0.) {
        vec3 delta=pos-vec3(-.131,1.413,.535);
        c+=flare*vec3(1.,.56,.14)*.0028/(.002+dot(delta,delta));
    }
    if(club>.5 && cabin==0) {
        float side=max(abs(pos.x)-2.23,abs(pos.z)-1.75);
        if(id==61) {
            vec2 uv=vec2(pos.x+pos.z,pos.y)*17.;
            vec2 stitch=sin(uv*1.14);
            c*=.84+.14*stitch.x*stitch.y+.11*smoothstep(.7,.91,abs(stitch.x*stitch.y));
        }
        float spot=exp(-.69*dot(pos.xz,pos.xz));
        c*=mix(vec3(.79,.8,.86),vec3(1.13,1.085,1.023),spot);
        vec2 w=vec2(abs(abs(pos.x)>2.22?pos.z+1.98:pos.x)-.865,pos.y-1.928);
        c+=vec3(.41,.169,.036)*smoothstep(-.02,.28,side)*exp(-3.65*length(w));
        if(pos.y<.01) c*=1.-.51*exp(-1.65*dot(pos.xz,pos.xz));
    }
    return mat;
}
void paintedMain();
void main(){
    paintedMain();
    if(club>.5 && cabin==2) {
        vec3 n=normalize(nor);
        float rim=pow(1.-abs(dot(n,normalize(eye-pos))),3.);
        result+=vec3(1.,.64,.27)*rim*(.061+.12*max(n.y,0.));
        result+=vec3(.32,.62,.83)*(.08*rim+.029*max(-n.y,0.));
        if(artist==0) result+=bounce*vec3(.053,.111,.143)*exp(-4.*length(pos-vec3(.196,1.48,.216)));
    }
}
#define main paintedMain
