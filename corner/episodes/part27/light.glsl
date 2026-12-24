uniform vec3 shoeA;
uniform vec3 shoeB;
uniform vec3 shoeC;
uniform vec3 shoeD;
float footShadow(vec3 a) {
    return exp(-8.*max(0.,a.y-.092))*zone(pos.xz,a.xz,vec2(.147,.151));
}
float visitor(float z){
    float near=smoothstep(33.4,35.05,time);
    float stop=smoothstep(35.2,35.61,time);
    float l=.51-.64*near;
    float r=.71-.30*near-.27*stop;
    float k=smoothstep(33.5,34.2,time);
    return 1.-.93*k*max(exp(-pow(abs(z-l)/(.17-.049*near),4.)),exp(-pow(abs(z-r)/(.19-.083*stop),4.)));
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(id>=40 && id<=59 && cabin==0)return coupePaint(id,c,n,v);
    float keyLight=max(0.,dot(n,normalize(vec3(-.79,.48,.5))));
    float rim=pow(1.-abs(dot(n,v)),3.);
    if(id==28&&artist==1)c*=vec3(.56,.69,.79);
    if(id==17){
        vec2 chart=(uv-vec2(.5,.32))/vec2(.90,.488)+.5;
        vec3 clothDye=mapAt(tex,clamp(chart,.002,.998));
        float cotton=mapAt(cloth,col.xy).r;
        clothDye=mix(clothDye,mapAt(tex,vec2(.03,.04)),smoothstep(17.04,17.22,tag));
        c=clothDye*(.54+.46*cotton)*(.33+.72*col.z);
        c*=vec3(.78,.78,.86)+vec3(.41,.33,.18)*keyLight;
        c+=rim*vec3(.083,.091,.123);
        return -1;
    }
    if(id>=10 && id<30){
        int surface=seated(id,c,n,v,loc);
        if(artist==2 && id==11)c*=vec3(1.87,1.82,1.74);
        return surface;
    }
    if(id==-14){
        float tile=.274;
        vec2 cell=pos.xz/tile;
        vec2 q=abs(fract(cell)-.5);
        float grout=smoothstep(.488,.499,max(q.x,q.y));
        float lozenge=smoothstep(.791,.823,q.x+q.y);
        float check=mod(floor(cell.x)+floor(cell.y),2.);
        vec3 stone=mix(vec3(.54,.54,.55),vec3(.92,.83,.75),check);
        stone=mix(stone,vec3(.27,.38,.43),lozenge);
        c*=mix(stone,vec3(.17,.13,.16),grout);
        float dark=footShadow(shoeA)+footShadow(shoeB)+footShadow(shoeC)+footShadow(shoeD);
        float fall=zone(pos.xz,(shoeA.xz+shoeB.xz)*.5+vec2(.127,-.152),vec2(.47,.26))+
                   zone(pos.xz,(shoeC.xz+shoeD.xz)*.5+vec2(.127,-.152),vec2(.47,.26));
        c*=vec3(.81,.74,.78)*max(.19,1.-.61*dark-.47*fall);
        if(time<1.26)c*=1.-.71*smoothstep(.35,.82,-pos.z);
        else {
            c*=.69+.36*smoothstep(-.35,.55,pos.x+pos.z);
            c+=vec3(.71,.38,.13)*smoothstep(.56,1.10,pos.x)*visitor(pos.z);
        }
        return -1;
    }
    if(id==-17){
        c*=vec3(1.72,1.6,1.36)*visitor(pos.z);
        return -1;
    }
    if(id==-13){
        float block=pos.x-.51*pos.y;
        c*=mix(vec3(.36,.46,.53),vec3(.93,.79,.62),smoothstep(-.92,-.59,block));
        return -1;
    }
    if(id==-11){
        float beam=pos.x-.521*pos.y+.5*pos.z;
        float wash=smoothstep(-.15,.2,sin(3.76*beam+.3));
        vec3 incident=mix(vec3(.37,.394,.525),vec3(1.14,.91,.67),wash);
        if(time<1.26)incident=mix(vec3(.46,.49,.67),vec3(1.,.89,.69),smoothstep(1.7,4.8,pos.y-.23*pos.x));
        if(pos.x>.93 && time>=1.26) {
            float streak=smoothstep(-.32,.43,pos.y-.78*pos.z-.76);
            incident=vec3(.59,.58,.67)+vec3(.46,.33,.16)*streak;
            incident+=vec3(.21,.13,.06)*zone(pos.yz,vec2(1.13,.29),vec2(.53,.35));
            float occlusion=zone(pos.yz,vec2(.973,.24),vec2(.032,.098));
            c*=1.-.59*occlusion;
        }
        c*=incident*(.91+.18*n.y-.045*n.x);
        return -1;
    }
    if(id==-12){
        c=c*(.61+.53*keyLight)+rim*.21;
        c+=vec3(.57,.4,.18)*pow(max(0.,dot(n,normalize(v+vec3(-.62,.71,.1)))),11.);
        return -1;
    }
    if(id==-15){c*=.74+.46*keyLight;return -1;}
    return 5;
}
