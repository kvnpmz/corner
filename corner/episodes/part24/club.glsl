uniform float neutral;
uniform vec3 glassBase, dancer;
int episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){
    vec3 keyLight=normalize(vec3(-.67,.87,.66));
    float edge=pow(1.-clamp(dot(n,v),0.,1.),3.);
    float side=clamp(dot(n,normalize(vec3(.86,.27,-.53))),0.,1.);
    float diff=max(dot(n,keyLight),0.);
    float gloss=pow(max(0.,dot(n,normalize(v+keyLight))),32.);
    vec3 amber=vec3(1.,.54,.17), ice=vec3(.27,.65,1.);
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==15)return mat;
        if(id==11 && artist>=2)c*=artist==2?vec3(1.86,1.71,1.52):vec3(1.97,1.71,1.72);
        if(id==17 && artist==2){
           c=mapAt(skin,col.xy*3.)*vec3(.348,.367,.174)*col.z*(.92+.08*sin(col.x*598.));
           mat=2;
        }
        if(id==11 && artist==3){
            float lip=zone(vec2(abs(col.x),col.y),vec2(9.,-69.),vec2(17.,5.4));
            c=mix(c,vec3(.764,.048,.147),lip*.81);
        }
        if(artist==3){
            c+=vec3(.20,.11,.065)*max(0.,-n.z)+ice*.24*edge;
        }
        if(artist==1 && id==11)c*=1.135;
        if(id==21)c*=.78+.22*mapAt(skin,(col.xy+.25*col.z)*.019).r;
        c+= (1.-neutral)*(ice*(.14*side+.15*edge)*side+amber*edge*diff*.21);
        return mat;
    }
    if(id==52){c*=1.84; return -1;}
    vec3 light=vec3(.61,.5,.64)+vec3(.68,.52,.32)*diff+.15*n.y;
    light=mix(light,vec3(.8+.34*diff),neutral);
    if(id==37){
        vec2 g=uv*vec2(45.,42.);
        float bead=1.-smoothstep(.16,.46,length(fract(g)-.5));
        float glint=pow(.5+.5*sin(dot(floor(g),vec2(22.,11.5))+time*3.),8.);
        c=c*light+vec3(1.,.66,.51)*(bead*(.08+.92*glint)+.4*gloss)+ice*.33*edge;
        return -1;
    }
    if(id==42 || id==39){
        c*=light;
        c+=.53*gloss+edge*ice*.23+amber*.23*pow(.5+.5*sin(n.x*12.+n.z*4.),8.);
        return -1;
    }
    if(id==-19){
        c+=amber*.095*zone(vec2(mod(pos.x+.351,.787),pos.y),vec2(.395,1.825),vec2(.168,.42));
        c*=vec3(.86,.8,.91);
    }
    if(id==-16){
        float band=cos(pos.x*12.+pos.y*.4);
        c*=.48+.35*band+.11*cos(pos.x*26.);
        c+=vec3(.49,.079,.18)*zone(pos.xy,vec2(.19,1.54),vec2(1.48,1.45));
        c+=ice*.095*side;
    }
    if(id==-14){
        c*=1.-.7*zone(pos.xz,glassBase.xz,vec2(.066))*exp(-9.*abs(glassBase.y-pos.y));
        c+=amber*.20*pow(.5+.5*cos(pos.x*32.),12.);
        c+=gloss*.21;
    }
    if(id==-12){
        c*=.72+.6*zone(pos.xz,vec2(0.,2.45),vec2(1.25,.94));
        c*=1.-.61*zone(pos.xz,dancer.xz,vec2(.42,.29));
        c+=.085*ice*edge;
    }
    c*=light;
    return -1;
}
