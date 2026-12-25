// Morning light. Two rooms across the courtyard, one on the sunny side.
uniform int room;
uniform vec3 head;
uniform mat3 headFrame;
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc){
    float edge=pow(1.-clamp(dot(n,v),0.,1.),2.);
    float sun=max(0.,dot(n,normalize(vec3(-.84,.48,-.38))));
    float fill=max(0.,dot(n,normalize(vec3(.65,.54,.44))));
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==11 && artist==1)c*=vec3(1.14,1.18,1.28);
        if(id==11 && artist==4)c*=vec3(1.38,1.40,1.52);
        if(id==15)return mat;
        if(id==17 && artist>=2){
            vec3 texel=mapAt(tex,uv);
            vec3 base=artist==4?vec3(.47,.137,.195):vec3(.138,.20,.263);
            c=base*(.56+.53*mapAt(cloth,col.xy*2.).r)*clamp(col.z,.48,1.2);
            c*=.96+.061*cos(64.*uv.y+5.*sin(13.*uv.x));
            return 2;
        }
        if(room==0)c+=vec3(.54,.29,.13)*sun*edge;
        else c+=vec3(.21,.214,.19)*edge*fill;
        return mat;
    }
    if(id==63){
        vec3 r=(pos-head)*headFrame;
        vec2 d=vec2(r.x/.072,(r.y-.001)/.023);
        float slit=d.x*d.x+pow(abs(d.y),3.45);
        if(slit<1. && r.z>.04)discard;
        c*=.81+.19*cos(r.x*1140.+r.z*325.);
        c+=vec3(.024,.029,.037)*smoothstep(.1,.8,fill);
    }
    if(id==61 || id==62 || id==63){
        c*=.72+.21*n.y+.38*fill+.22*sun;
        c+=edge*vec3(.21,.17,.15)*(.46+.54*sun);
        if(id==62)c+=vec3(.74,.62,.35)*pow(max(0.,dot(n,normalize(v+vec3(-.6,.74,.4)))),16.);
        return -1;
    }
    if(cabin==2)return 8;
    float facing=.77+.12*n.y+.14*fill;
    float band=.54+.46*smoothstep(-.52,.15,sin(31.*(pos.y-.21*pos.x+.42*pos.z)));
    float shaft=(1.-smoothstep(.25,1.12,abs(pos.x-.52*pos.z+.22*pos.y-.72)))*band;
    if(id==32){c=c*.72+vec3(.53,.426,.24);return -1;}
    if(id==33){c=mix(c,vec3(1.,.825,.684),.44);return -1;}
    if(id==35){
        c*=.67+.245*n.y;
        if(room==1)c*=1.-.67*zone(pos.xz,vec2(.18,-1.53),vec2(1.07,.87));
        return -1;
    }
    if(room==0 && pos.x>2.7){
        float u=pos.z-.38*pos.y;
        float line=smoothstep(-.23,.32,sin(21.*(pos.y-.39*pos.z)));
        float ray=1.-smoothstep(.16,.81,abs(u-.86));
        c=c*(.69+.11*n.y)+vec3(.46,.33,.144)*ray*(.25+.75*line);
        return -1;
    }
    if(room==1 && abs(pos.y-.75)<.005){
        c*=1.-.48*zone(abs(pos.xz-vec2(.22,-1.142)),vec2(.328,.122),vec2(.137,.127));
        c*=1.-.54*zone(vec2(abs(pos.x-.22),pos.z),vec2(.446,-1.242),vec2(.079,.061));
    }
    c*=facing*(room==0?vec3(.83,.83,.91):vec3(.88,.9,.9));
    c+=vec3(.33,.217,.103)*shaft*(.54+.46*n.z);
    return -1;
}
