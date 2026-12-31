uniform float playback;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    int material=stagePaint(id,c,n,v,loc);
    if(cabin==0 && id!=-1) {
        float shade=smoothstep(-.6,.8,pos.x+.54*pos.y-.21*pos.z-2.21);
        float shade2=1.-smoothstep(-.1,.4,pos.x+.6*pos.y-.24*pos.z+6.42);
        c*=mix(vec3(1.02,.99,.96),vec3(.73,.796,.885),max(shade,shade2)*.83);
    }
    return material;
}
void paintedMain();
void main(){
    paintedMain();
    if(cabin==2){
        vec3 n=normalize(nor);
        float sun=clamp(.5*n.y-.6*n.x-.4*n.z,0.,1.);
        float rim=pow(max(0.,1.-abs(dot(normalize(eye-pos),n))),2.6);
        result+=rim*(.28+sun)*vec3(.174,.122,.076);
    }
    if(playback>.5 && cabin==0){
        float luma=dot(result,vec3(.3,.6,.1));
        result=mix(result,vec3(luma),.28)*vec3(.82,.982,1.04)+vec3(.012,.028,.031);
    }
}
#define main paintedMain
