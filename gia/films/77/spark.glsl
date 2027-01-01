uniform float spark;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    return stagePaint(id,c,n,v,loc);
}
void paintedMain();
void main() {
    paintedMain();
    if(spark>0.) {
        vec3 toFlash=vec3(.15,1.071,.757)-pos;
        float incidence=max(dot(normalize(nor),normalize(toFlash)),0.);
        result+=vec3(1.,.603,.218)*spark*(.245+.755*incidence)/(1.+5.*dot(toFlash,toFlash));
    }
}
#define main paintedMain
