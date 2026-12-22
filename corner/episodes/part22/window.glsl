uniform int place;
uniform vec3 pawA,pawB,pawC,pawD,belly,haunch,cheek,beam,shoeL,shoeR;
uniform float shine;
float pad(vec3 q){
    return zone(pos.xz,q.xz,vec2(.046,.031))*exp(-29.*max(0.,q.y-.017));
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc) {
    vec3 keyLight=normalize(vec3(-.85,.96,.57));
    float edge=pow(1.-max(0.,dot(n,v)),3.);
    float diff=max(0.,dot(n,keyLight));
    float gleam=pow(max(0.,dot(n,normalize(v+keyLight))),22.);
    vec3 q=pos;
    float panes=(q.x*.92+q.z*.37+q.y*.59);
    float sun=smoothstep(-.45,-.1,sin(4.9*panes+1.4));
    float beamLight=shine*zone(pos.yz,beam.yz,vec2(.137,.159))*smoothstep(.242,.34,pos.x);
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==15)return mat;
        if(id==21)c*=.77+.23*mapAt(skin,(col.xy+.25*col.z)*.019).r;
        if(id==21)c*=vec3(.935,.986,1.01);
        if(place==1)c*=mix(vec3(.71,.73,.79),vec3(1.03,1.01,.98),smoothstep(.0,.142,q.y));
        if(place==2)c*=vec3(.987,1.,1.01);
        c+=vec3(.074,.035,.018)*edge*diff;
        return mat;
    }
    if(id==52 || id==-16){ c*=vec3(1.5,1.45,1.24); return -1;}
    vec3 lum=vec3(.61,.605,.69)+diff*vec3(.51,.403,.25)+max(0.,n.y)*.07;
    lum*=vec3(.86,.87,.94)+sun*vec3(.25,.163,.069);
    if(place==3){
        lum*=.78;
        lum+=vec3(.52,.285,.10)*(zone(pos.yz,vec2(1.7,-1.46),vec2(.55,.42))+zone(pos.yz,vec2(1.7,-3.3),vec2(.47,.55)));
        lum+=vec3(1.32,1.24,1.03)*beamLight;
        if(id==-19){
            vec2 u=vec2(q.z,q.y)*39.;
            float leaf=pow(.5+.5*sin(u.x)*cos(u.y+sin(u.x)*1.6),4.);
            lum*=1.-.21*leaf;
        }
    }
    if(id==-21){
        lum*=mix(vec3(.99,.74,.56),vec3(.33,.38,.45),smoothstep(.19,.53,pos.z));
        lum*=1.-.73*zone(q.xz,cheek.xz,vec2(.124,.109));
    }
    if(id==-22){
        lum*=1.-.62*zone(q.xz,vec2(0.,-.385),vec2(.32,.638))-.40*zone(q.xz,vec2(0.,.533),vec2(.253,.67));
    }
    if(id==-23){
        float dim=.58*zone(q.xz,vec2(.332,.076),vec2(.106,.099))+.27*zone(q.xz,vec2(.399,.03),vec2(.161,.146));
        dim+=.46*zone(q.xz,vec2(-.065,-.884),vec2(.53,.537));
        dim+=.56*(zone(q.xz,shoeR.xz+vec2(-.016,.071),vec2(.085,.166))+zone(q.xz,shoeL.xz+vec2(.016,.071),vec2(.085,.166)));
        dim+=.48*(pad(pawA)+pad(pawB)+pad(pawC)+pad(pawD));
        dim+=.53*zone(q.xz,belly.xz+vec2(.058,-.032),vec2(.249,.123))*exp(-4.*max(.0,belly.y-.115));
        dim+=.42*zone(q.xz,haunch.xz,vec2(.14,.108))*exp(-10.*max(0.,haunch.y-.113));
        lum*=1.-clamp(dim,.0,.83)*vec3(.91,.94,.82);
    }
    if(id==-25){
        lum=vec3(.82,.71,.66)+vec3(.45,.454,.34)*diff+.08*n.y;
        lum*=.65+.35*smoothstep(.0,.126,pos.y);
        c+=.17*edge*vec3(1.,.7,.31);
    }
    c*=lum;
    if(id==-15 || id==42 || id==44) c+=.26*gleam+.14*edge;
    if(id==-17 || id==-18)c+=.19*gleam+.071*edge;
    if(place==3)c=mix(c,vec3(.75,.534,.361),.22*smoothstep(.8,5.,length(eye-pos)));
    return -1;
}
