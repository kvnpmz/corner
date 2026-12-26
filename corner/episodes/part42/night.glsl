// Warm pools of light on the inlay, blue skylight over the arcade.
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if(id>=40 && id<=59 && cabin==0) return coupePaint(id,c,n,v);
    if(id>=10 && id<30){
        int mat=seated(id,c,n,v,loc);
        if(id==11) c*=artist==2?vec3(1.30,1.19,1.11):vec3(1.14,1.08,1.02);
        if(id==17 && artist==2) c*=vec3(.84,.84,.87);
        if(id!=15) c+=pow(1.-max(dot(n,v),0.),3.)*vec3(.045,.028,.066);
        return mat;
    }
    if(id==34){ c=col*1.34; return -1; }
    if(id==35){ c*=vec3(.64,.81,1.07); return -1; }
    if(id==36){
        c=col*vec3(.86,.85,.79)*(.67+.43*abs(sin(pos.x*2.24))+.09*cos(pos.y*12.));
        return -1;
    }
    if(id==37){c=col*.76;return -1;}
    if(id==30){
        float pool=.5+.25*cos(2.46*pos.x-1.4*pos.z)+.25*sin(pos.z*3.4);
        c=(c*mix(vec3(.55,.48,.67),vec3(1.14,.92,.79),pool)+vec3(.08,.052,.096))
                *contactShade(pos);
        return -1;
    }
    if(id>=31){
        float bounce=max(dot(n,normalize(vec3(-.5,1.,.32))),0.);
        vec3 lamp=vec3(.52,.44,.57)+bounce*vec3(.6,.5,.32);
        if(id==32) lamp+=vec3(.085,.06,.02);
        if(id==31) lamp*=.63+.12*sin(pos.x*2.+pos.z*2.3);
        c=c*lamp+vec3(.04,.02,.064);
        return -1;
    }
    return 0;
}
