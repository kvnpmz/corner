uniform float rig;
uniform float spark;
uniform float below;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    int surface=stagePaint(id,c,n,v,loc);
    if(below>.5 && pos.y<-.30 && id!=-1) {
        float arch=1.-smoothstep(2.1,3.24,-pos.y);
        float depth=smoothstep(.29,1.53,pos.z);
        float lamp=exp(-1.54*length(vec3(mod(pos.x+.96,3.)-1.5,(pos.y+1.03)*1.45,pos.z-1.127)));
        float hot=exp(-1.73*length(vec3(pos.x-rig,pos.y+1.4,pos.z-1.5)));
        c*=mix(vec3(.34,.39,.56),vec3(1.07,1.,.93),depth*.68+.32*arch);
        c+=vec3(.91,.448,.091)*(.36*lamp+.049*hot);
    }
    if(spark>0.) c+=vec3(1.,.5,.11)*spark*exp(-1.8*length(pos-vec3(1.08,1.76,1.7)));
    return surface;
}
