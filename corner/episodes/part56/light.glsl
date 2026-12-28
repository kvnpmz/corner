uniform float lamp;
uniform float room;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id==65) { c*=.84+.135*sin(pos.y*37.)+.175*n.x;
        c+=vec3(.18,.102,.036)*(1.-smoothstep(0.,.14,abs(pos.x+.1)));
        return -1;
    }
    if(id==63) {c=mix(vec3(.052,.038,.071),vec3(1.52,1.24,.73),lamp);return -1;}
    if(id==62){
        c*=.55+.44*n.y+.2*n.x;
        c+=vec3(.9,.77,.5)*pow(max(0.,dot(reflect(-v,n),normalize(vec3(.43,.6,1.)))),12.);
        c+=vec3(.45,.26,.14)*pow(1.-abs(dot(n,v)),3.);
        return -1;
    }
    if(id==64) { c*=vec3(1.04,.965,.91)*(.92+.08*n.y);return -1; }
    int mat=stagePaint(id,c,n,v,loc);
    if(room>0.5){
        float a=pos.y+.48*pos.z+.16*pos.x;
        float slat=smoothstep(.21,.34,fract(6.1*a))*(1.-smoothstep(.46,.59,fract(6.1*a)));
        float sun=smoothstep(-.9,.55,pos.z)*slat;
        if((id==60 || id==61 || id==30) && pos.z<2.28){
            c*=.75+smoothstep(.1,1.8,pos.y)*.15;
            if(id==61)c*=.914+.086*smoothstep(.01,.09,fract((pos.x+pos.z)*11.));
            c+=sun*vec3(.095,.14,.22);
            float z=abs(pos.z+2.35);
            float wash=(1.-smoothstep(.43,.55+z*.25,abs(pos.x)))*exp(-10.*abs(pos.y)-2.9*z);
            c+=vec3(1.3,.71,.21)*lamp*wash*(.58+.30*mapAt(tex,uv).r+.11*sin(210.*pos.z));
        }
        if(id==11 || id==21 || id==15){
            c*=vec3(1.086,1.067,1.127)+slat*.035;
            c+=vec3(.14,.18,.24)*pow(1.-min(1.,abs(dot(n,v))),2.)*max(0.,n.x+.47*n.y);
        }
        if(id==60 && n.y>.8)c*=contactShade(pos);
    }
    return mat;
}
