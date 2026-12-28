// Paint of the ready-made stage. studio.py puts it after the paint of the people, the coupe and the shadows.
uniform vec3 stageCool, stageWarm, stageSun, stageCar;
uniform vec4 stageHaze;
uniform vec3 stageAir;                  // from how many metres the haze starts, where it is complete, how far houses shade the street
uniform vec4 carAt;
uniform vec2 carTurn;

// The coupe's soft shadow on a surface at the height of its wheels, 1 where there is none.
float carShade(vec3 p) {
    vec3 d=p-carAt.xyz;
    vec2 q=max(abs(mat2(carTurn.y,carTurn.x,-carTurn.x,carTurn.y)*d.xz)-vec2(.85,1.89),0.);
    float height=smoothstep(-.18,0.,d.y)*(1.-smoothstep(.005,.04,d.y));
    return 1.-carAt.w*height*exp(-8.*dot(q,q));
}

// The light of the place on a surface that faces n.
vec3 stageLight(vec3 n) {
    float open=smoothstep(-1.,1.,pos.y+pos.x*.57+1.25*sin(pos.z*.482)-.63);
    return stageCool+stageWarm*max(0.,dot(n,stageSun))*mix(1.,open,stageAir.z);
}

vec3 stageFar(vec3 c) {
    return mix(c,stageHaze.rgb,stageHaze.a*smoothstep(stageAir.x,stageAir.y,length(pos-eye)));
}

int stagePeople(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if(id<10 || id>=30) return 8;       // an earpiece, a badge, glasses
    int mat=seated(id,c,n,v,loc);
    if(id==11) c*=artist==1?vec3(1.11,1.18,1.24):vec3(1.22,1.2,1.18);
    return mat;
}

#ifdef COUPE
// The pink body with the rough painted strokes of "Cover Me".
int stageCoupe(int id, inout vec3 c, vec3 n, vec3 v) {
    int mat=coupePaint(id,c,n,v);
    if(id==40) {
        float brush=mapAt(tex,uv*6.7).r;
        vec2 cell=floor(uv*vec2(30.,104.)+vec2(.67,.94)*brush);
        vec3 p=fract(vec3(cell.xyx)*vec3(.1031,.103,.0973));
        p+=dot(p,p.yzx+33.33);
        float a=fract((p.x+p.y)*p.z);
        c*=mix(vec3(.95,.826,.97),vec3(1.025,1.063,.917),smoothstep(.13,.8,a+.75*(brush-1.)))*(.765+.235*brush);
        c=mix(c,vec3(.43,.27,.235),.32*(1.-smoothstep(.16,.58,pos.y-carAt.y+.068*brush)));
        c+=.045*smoothstep(.73,.94,a)*smoothstep(.5,.88,n.y);
    }
    c*=stageCar;
    return mat;
}
#endif

// Everything ready-made. A film's own episode() paints what it brings and hands the rest to this.
int stagePaint(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if(cabin==2) return stagePeople(id,c,n,v,loc);
#ifdef COUPE
    if(id>=40 && id<60) return stageCoupe(id,c,n,v);
#endif
    if(id>=10 && id<30) return stagePeople(id,c,n,v,loc);
    if(id==30 && n.y>.8) c*=contactShade(pos)*carShade(pos);
    c=stageFar(c*stageLight(n));
    return -1;
}
