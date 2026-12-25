uniform float blast;
uniform int exterior;
uniform vec3 hole,noggin;
float hash3(vec3 p){
    p=fract(p*vec3(.1031,.103,.0973)); p+=dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
float fleck(vec3 p){
    return hash3(floor(265.*p))*.43+hash3(floor(104.*p))*.32+hash3(floor(49.*p))*.25;
}
// Integrate along the eye ray up to its first opaque surface.
void lightWell(inout vec3 c,vec3 v){
    if(blast<1.)return;
    vec3 axis=normalize(vec3(.099,-1.,.148));
    vec3 a=cross(axis,eye-hole), b=cross(axis,v);
    float l=dot(a,b)/max(.0001,dot(b,b));
    float d=length(a-l*b);
    vec3 point=eye-v*l;
    float height=hole.y-point.y;
    float limit=smoothstep(0.,.055,l)*smoothstep(-.035,.035,length(eye-pos)-l)
                *smoothstep(-.025,.03,height)*(1.-smoothstep(1.80,1.88,height));
    float width=.031+.018*max(height,0.);
    float ray=1.-smoothstep(.44*width,1.26*width,d);
    float halo=exp(-9.*d);
    c+=vec3(.97,.864,.516)*limit*(.39*ray+.10*halo)*smoothstep(1.,5.,blast);
    float haze=length((eye-hole)-v*dot(eye-hole,v));
    c+=vec3(.68,.47,.25)*exp(-13.*haze)*max(0.,sign(dot(eye-hole,v)));
    float dust=smoothstep(8.,20.,blast)*(1.-smoothstep(24.,51.,blast));
    c=mix(c,vec3(.79,.748,.675),dust*.31);
}
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    if(exterior==1)return street(id,c,n,v,loc);
    float keyLight=max(0.,dot(n,normalize(vec3(-.79,.48,.5))));
    float rim=pow(max(0.,1.-abs(dot(n,v))),3.);
    float burst=blast==0.?1.:(blast==1.?.23:0.);
    int mat=-1;
    if(id>=10 && id<30){
        if(id==28&&artist==1)c*=vec3(.56,.69,.79);
        if(id==17){
            vec2 chart=(uv-vec2(.5,.32))/vec2(.90,.488)+.5;
            vec3 dye=mapAt(tex,clamp(chart,.002,.998));
            float cotton=mapAt(cloth,col.xy).r;
            dye=mix(dye,mapAt(tex,vec2(.03,.04)),smoothstep(17.04,17.22,tag));
            c=dye*(.54+.46*cotton)*(.33+.72*col.z);
            c*=vec3(.78,.78,.86)+vec3(.41,.33,.18)*keyLight;
            c+=rim*vec3(.083,.091,.123);
        } else {
            mat=seated(id,c,n,v,loc);
            if(artist==1 && id==11)c*=1.19;
            if(id==15)c*=vec3(.72,.83,.88);
        }
        if(artist==1 && id!=15 && blast>14.){
            vec3 q=pos-noggin;
            float top=smoothstep(.025,.115,q.y);
            float shoulders=(1.-smoothstep(.035,.169,abs(pos.y-anchor.y)))*smoothstep(.084,.152,abs(pos.x-anchor.x));
            float powder=max(top,shoulders);
            float grain=fleck(q);
            float amount=smoothstep(16.,27.,blast+5.*grain)*smoothstep(.31,.92,powder*(grain+.44+.24*n.y));
            vec3 chalk=mix(vec3(.29,.265,.29),vec3(.95,.923,.843),smoothstep(.36,.8,grain));
            c=mix(c, chalk*(.89+.28*n.y),amount*.89);
        }
    }else if(id==-51){
        float d=distance(hole,pos);
        float r=.043+.018*hash3(floor(pos*123.));
        if(blast>0. && d<r)c=vec3(2.4,2.48,2.74);
        else{
            c*=vec3(.52,.535,.63)*(.69+.31*smoothstep(.04,.2,abs(pos.z-.19)));
            if(blast>0.)c*=.19+.81*smoothstep(r+.012,r+.052,d);
        }
    }else if(id==-54){
        c=mix(vec3(.99,.852,.624),vec3(.326,.63,.943),smoothstep(1.,3.8,pos.y))*(.86+.16*c.b);
    }else if(id==-53){
        c=mix(c*(.76+.26*keyLight),vec3(.938,.793,.696),.25+.15*step(6.,pos.z));
    }else if(id==-58 || id==-59 || id==-55){
        if(id==-58)c=texture(tex,clamp(uv,.002,.998)).rgb*1.48;
        if(id==-55){
            c*=vec3(.78,.72,.68)*(.84+.16*n.y);
            float lamp=zone(pos.xz,vec2(.54,.138),vec2(.14,.124));
            float file=zone(pos.xz,vec2(.384,-.202),vec2(.206,.164));
            float ring=abs(length(pos.xz-vec2(.29,.182))-.05);
            float edge=length(max(vec2(0.),abs(pos.xz-vec2(-.117,-.11))-vec2(.192,.133)));
            c*=1.-.52*lamp-.36*file-.2*exp(-460.*ring);
            c*=1.-.49*exp(-70.*edge)*smoothstep(.06,.37,time);
        }
        if(blast>0. && pos.y<.79){
            float sun=zone(pos.xz,vec2(-.103,-.176),vec2(.15,.091));
            float dust=fleck(pos)*smoothstep(21.,29.,blast);
            c=c*(.83+.41*sun);
            c=mix(c,vec3(.7,.659,.54),.34*smoothstep(.5,.9,dust));
            float shadow=zone(pos.xz,vec2(-.128,-.17),vec2(.129,.041))+
                         zone(pos.xz,vec2(-.21,-.125),vec2(.039,.071));
            c*=max(.29,1.-.86*shadow*smoothstep(178.,191.,blast));
        }
    }else if(id==-56){
        c*=.68+.42*n.y+.28*keyLight;
    }else if(id==-57){c*=1.7;}
    else{
        float bar=pos.y+.46*pos.x-.58*pos.z;
        float sun=smoothstep(1.0,1.14,bar)*(1.-smoothstep(1.64,1.76,bar));
        c*=mix(vec3(.62,.66,.756),vec3(1.16,1.03,.79),sun)*(.77+.24*n.y+.18*keyLight);
    }
    c+=vec3(.98,.6,.21)*burst*.082/max(.105,distance(pos,hole));
    lightWell(c,v);
    return mat;
}
