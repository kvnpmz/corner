uniform float flash;
uniform float hall;
uniform float radio;
uniform float machine;
uniform float outside;
uniform float pile;
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    int res=stagePaint(id,c,n,v,loc);
    if (cabin==0 && id!=-1) {
        if (hall>.5) {
            float shafts=smoothstep(.28,.77,cos(3.47*pos.z+pos.x*1.2-pos.y*1.4));
            float key=(1.-smoothstep(.13,2.15,abs(pos.x)));
            float dist=length(pos-vec3(-.04,1.42,5.74));
            c*=vec3(.66,.72,.79)+vec3(.25,.17,.06)*shafts+vec3(.45,.36,.27)*exp(-1.4*dist)+key*.18;
            if (pos.y<.01) c*=.94-.42*smoothstep(.91,1.5,abs(pos.x));
        }
        if (outside>.5) {
            float wash=smoothstep(.52,.95,sin(pos.y*15.+pos.x*2.58));
            c*=mix(vec3(1.),vec3(.87,.93,1.)+vec3(.124,.069,.01)*wash, smoothstep(.41,1.42,-pos.z));
        }
        if (radio>.5 && pos.z<-.35) {
            c*=vec3(.64,.79,.88);
            c+=vec3(.96,.357,.074)*.148*exp(-3.*abs(pos.y-2.2));
        }
        if (machine>.5) {
            float under=exp(-22.*abs(pos.y-pile)-12.*max(0.,abs(pos.x)-.107));
            float edge=smoothstep(.146,.324,abs(pos.x));
            c*=vec3(.86,.94,1.)+vec3(.31,.194,.049)*(1.-edge);
            if (pos.y<pile-.0001 && pos.z>.008 && pos.z<.23) c*=1.-.43*under;
            c+=vec3(1.,.83,.4)*.177*exp(-7.*abs(pos.y-1.621)-6.*abs(pos.z-.1));
        }
    }
    return res;
}
void drawn();
void main(){
    drawn();
    if (cabin==2) {
        vec3 n=normalize(nor);
        float rim=pow(1.-abs(dot(n,normalize(eye-pos))),3.);
        if (radio>.5) {
            result*=vec3(1.07,1.049,1.02);
            result+=vec3(.50,.82,1.)*rim*.157+vec3(.029,.021,.016);
        }
        if (outside>.5) result+=vec3(1.,.644,.292)*rim*.15+vec3(.018,.019,.026);
    }
    result+=vec3(1.,.54,.143)*flash/(1.+3.*distance(pos,vec3(-.18,1.5,.748)));
}
#define main drawn
