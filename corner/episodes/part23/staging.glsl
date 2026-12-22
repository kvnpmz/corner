uniform vec3 endA,endB,bootA,bootB,bootC,bootD,bootE,bootF;
float shoe(vec3 p,vec3 b) {
    return zone(p.xz,b.xz,vec2(.108,.195))*exp(-abs(p.y-b.y+.092)*10.);
}
float shadow(vec3 p){
    float feet=shoe(p,bootA)+shoe(p,bootB)+shoe(p,bootC)+shoe(p,bootD)+shoe(p,bootE)+shoe(p,bootF);
    float sofa=zone(vec2(p.x,0),vec2(0),vec2(.7,1.))*
        smoothstep(endA.z-.4,endA.z+.16,p.z)*(1.-smoothstep(endB.z-.16,endB.z+.4,p.z));
    return max(.24,1.-.65*feet-.42*sofa);
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    float cold=smoothstep(-.8,1.6,pos.z);
    float rim=pow(1.-max(0.,dot(n,v)),3.);
    vec3 keyDir=normalize(vec3(.83,.85,.32));
    float keyLight=max(0.,dot(n,keyDir));
    float stripe=sin((pos.z+.32*pos.x-.73*pos.y)*5.4);
    float win=smoothstep(-.48,-.19,stripe)*(1.-smoothstep(.94,.99,stripe));
    vec3 color=mix(vec3(1.115,.948,.825),vec3(.885,.974,1.12),cold);
    if(id>0) {
        int mat=seated(id,c,n,v,loc);
        if(id==15)return -1;
        if(id==11&&artist==1)c*=1.21;
        if(id==11&&artist==2){
            float cheek=zone(vec2(abs(col.x),col.y),vec2(43.,-32.),vec2(17.,17.));
            c*=vec3(1.67,1.58,1.39);
            c.r+=cheek*.103;
            c*=1.-.19*zone(col.xy,vec2(1.,-72.),vec2(25.,9.));
        }
        c*=mix(vec3(1.),color,.61)*(.919+.17*keyLight+.11*win*cold);
        if(id==17)c*=1.1;
        return mat;
    }
    if(id==-19){c=texture(tex,uv).rgb;return -1;}
    float diffuse=.67+.35*keyLight+.065*n.y+.09*n.z;
    c*=color*diffuse;
    if(id==-10||id==-11) c*=.83+.34*win*cold+.11*keyLight;
    if(id==-15){
        vec2 knot=abs(fract((pos.xz+vec2(0.,2.18))*2.)-.5);
        float diamond=abs(knot.x+knot.y-.41);
        float tracery=1.-smoothstep(.016,.027,diamond);
        float floret=1.-smoothstep(.03,.042,abs(knot.x-knot.y)+.4*abs(knot.x-.21));
        c=mix(c,vec3(.69,.445,.237),.39*tracery+.6*floret);
        c*=.85+.14*mapAt(tex,uv*3.).r;
    }
    if(id==-11||id==-15)c*=shadow(pos);
    if(id==-12){
        float nap=mapAt(tex,uv*4.1).r;
        c*=.78+.23*nap+.25*win*cold;
        c+=vec3(.056,.038,.017)*smoothstep(.84,.97,nap)*keyLight;
        c+=vec3(.215,.08,.055)*rim*nap;
    }
    if(id==-10&&pos.z<.25&&pos.y>1.1){
        float ink=abs(abs(sin((pos.x+pos.z)*24.))*cos(pos.y*13.)-.5);
        c*=.99-.14*(1.-smoothstep(.01,.09,ink));
    }
    if(id==-14)c*=1.12;
    if(id==-16)c+=vec3(.74,.57,.31)*pow(max(0.,dot(n,normalize(keyDir+v))),21.);
    if(id==-18)c*=1.53;
    c=mix(c,vec3(.64,.58,.50),.34*smoothstep(3.,11.,length(pos-eye)));
    return -1;
}
