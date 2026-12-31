uniform float spill;
uniform float phase;
uniform float yard;
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    int mat=stagePaint(id,c,n,v,loc);
    vec3 lamp=mix(vec3(.31,.046,.027),vec3(.027,.16,.53),phase);
    float glass=.25+.75*max(0.,dot(n,vec3(.76,.37,.48)));
    if (spill>0.) c+=lamp*glass*spill*(.26+.74*max(phase,1.-phase));
    if (yard>0.) {
        float light=exp(-.68*length(vec3(abs(pos.x)-2.85,pos.y-1.5,pos.z-1.4)));
        c+=lamp*light*.68;
    }
    return mat;
}
