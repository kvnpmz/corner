// Review stage only. Blue hour beyond the promenade.
uniform float driveZ;
int promenade(int id,inout vec3 c,vec3 n,vec3 v) {
    if(id==-40){
        float y=clamp(-v.y,0.,1.);
        float cloud=mapAt(tex,uv*vec2(2.,6.)).r;
        c=mix(vec3(.93,.52,.374),vec3(.29,.234,.386),smoothstep(-.048,.135,y));
        c=mix(c,vec3(.069,.09,.19),smoothstep(.1,.40,y));
        c*=.44+.54*cloud;
    } else if(id==-41){
        vec2 q=pos.xz;
        float m=mapAt(tex,q*.47).r;
        float m2=mapAt(tex,q*1.66).g;
        c=mix(vec3(.204,.19,.24),vec3(.32,.285,.307),.42*m)*(.34+.57*m2);
        float pool=exp(-dot(q-vec2(-3,3),q-vec2(-3,3))/14.);
        c*=vec3(.72,.70,.98)+vec3(.63,.41,.21)*pool;
        vec2 tile=abs(fract(pos.xz*.54+.5)-.5);
        c*=1.-.17*smoothstep(.491,.50,max(tile.x,tile.y));
        q.y-=driveZ;
        vec2 d=abs(q)-vec2(.88,1.21);
        float wheel=exp(-dot(d*d,vec2(19.,11.)));
        vec2 edge=max(vec2(0),abs(q)-vec2(.66,1.78));
        float shadow=exp(-dot(edge*edge,vec2(5.,3.)));
        c*=max(.11,1.-.76*shadow-.59*wheel);
    } else if(id==-42) {
        c*=.84+.16*n.y;
    }
    return -1;
}
