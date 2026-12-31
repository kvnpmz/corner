uniform float flare;
uniform float booth;
uniform float room;
uniform float glass;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    int mat=stagePaint(id,c,n,v,loc);
    if(room>.5 && cabin==0 && id!=-1){
        float windowLight=pos.x+.71*pos.y+.27*pos.z;
        float shadow=smoothstep(.31,.48,abs(sin(windowLight*3.7)));
        float shade=mix(.9,1.,shadow);
        float glow=exp(-3.55*length(pos-vec3(1.092,1.73,-1.53)))+
                   exp(-3.55*length(pos-vec3(-2.23,1.64,-1.53)))+
                   exp(-3.55*length(pos-vec3(-2.52,1.76,2.255)));
        c*=mix(1.,shade,smoothstep(.93,1.39,abs(pos.z)));
        c+=vec3(.71,.29,.078)*glow;
    }
    return mat;
}
void giltMain();
void main(){
    giltMain();
    if(booth>.5){
        vec3 tint=vec3(1.,.62,.24);
        if(cabin==2){
            float edge=pow(1.-abs(dot(normalize(eye-pos),normalize(nor))),3.);
            result+=vec3(1.,.65,.32)*(.15*edge+.017);
        }
        if(flare>0.){
            float nearBarrel=length(pos-vec3(0.,1.376,.736));
            result+=tint*flare*(.025+.55*exp(-3.2*nearBarrel));
        }
    }
    if(room>.5 && cabin==2){
        vec3 n=normalize(nor);
        float rim=pow(1.-abs(dot(normalize(eye-pos),n)),3.);
        vec3 light=vec3(1.,.67,.35);
        result+=light*(.119*rim+.019);
        if(artist!=0) result*=vec3(1.122,1.088,1.095);
        if(artist==2) result+=.077*vec3(1.,.73,.44)*max(0.,dot(n,normalize(vec3(1.,.48,-.61))));
    }
    if(glass>.5 && pos.z<.5){
        vec3 d=(pos-eye)*((.53-eye.z)/(pos.z-eye.z))+eye;
        vec2 uv=(d.xy-vec2(.185,1.629))/vec2(.156,.218);
        float r=length(uv);
        float shine=1.-smoothstep(.0,.2,abs(uv.x-.42*uv.y+.54));
        if(r<1.) result=mix(result,vec3(.66,.86,.93),.094+.12*shine+.18*smoothstep(.7,1.,r));
    }
}
#define main giltMain
