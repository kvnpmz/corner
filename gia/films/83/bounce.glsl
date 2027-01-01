uniform float report;
uniform float finder;
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    int surface = stagePaint(id,c,n,v,loc);
    if (cabin == 0 && id != -1) {
        float light = 1. / (1. + 6.5*length(pos-vec3(.18,1.19,.165)));
        c += report*light*vec3(.68,.32,.065);
        c *= mix(vec3(1.), vec3(.91,.99,1.035), finder);
    }
    return surface;
}
