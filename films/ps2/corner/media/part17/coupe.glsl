// Part 17. Include in the live light.glsl episode slot. 40..55 follow
// experiments/part15/car/{gt3.py,look.glsl} with a +20 offset for cast tags.
// 56..59 are the leather, piping, instruments and brushed wood.
uniform sampler2D coupeView;
uniform float coupeTransmission;
const vec3 CK = vec3(-.54,.60,.59);
const vec3 CF = vec3(.62,.30,-.55);
float coupeGlint(vec3 n, vec3 v, vec3 l, float gloss) {
    return pow(max(dot(n,normalize(l+v)),0.),gloss);
}

int coupePaint(int id, inout vec3 c, vec3 n, vec3 v) {
    vec3 keyLight=normalize(CK), fill=normalize(CF);
    float k=smoothstep(-.28,.98,dot(n,keyLight));
    float f=.5+.5*dot(n,fill);
    vec3 light=vec3(1.07,.825,.68)*(.345+.68*k)
              + vec3(.32,.375,.655)*(.39+.41*f)+vec3(.052,.05,.068);
    float rim=pow(1.-clamp(dot(n,v),0.,1.),3.);
    float gold=coupeGlint(n,v,keyLight,30.);
    float blue=coupeGlint(n,v,fill,20.);
    vec3 R=reflect(-v,n);
    float sky=smoothstep(-.15,.77,R.y);
    float m=mapAt(tex,uv*1.35).r;
    float dry=mapAt(tex,uv*4.3+vec2(.22,.63)).g;
    vec3 flare=vec3(1.,.825,.60)*gold+vec3(.41,.49,.86)*blue*.58;
    if(id==40) {
        // Body colour is supplied by the asset. Keep the warm edge and cool bounce.
        vec3 base=col*(.45+.36*m+.19*dry);
        float roll=smoothstep(.18,.9,uv.y-.21*(uv.x*.74));
        vec3 shade=mix(vec3(.72,.61,.72),vec3(1.,.98,.99),roll);
        vec3 lacquer=vec3(.14,.104,.089)*smoothstep(.38,.45,R.y)*(1.-smoothstep(.45,.61,R.y));
        c=base*shade*light*.93+flare*.41+vec3(.22,.28,.42)*rim*.47+lacquer;
    } else if(id==46) {
        // A warm silver reflector behind vertically fluted, domed glass.
        vec2 p=2.*uv-1.;
        float r=length(p);
        float grooves=sin(p.x*52.+.9*sin(p.y*5.));
        float beam=.48+.21*(1.-r)+.1*grooves;
        float bowl=smoothstep(.25,.92,r);
        float stripe=smoothstep(.06,.24,p.y)-smoothstep(.3,.63,p.y);
        vec3 silver=mix(vec3(.48,.52,.61),col,.58-.3*p.y);
        c=silver*(beam+.28*stripe)+flare*.28;
        c+=col*(.38*(1.-bowl)+.15*(1.-smoothstep(.1,.19,r)));
        c+=vec3(.55,.56,.6)*smoothstep(.78,.89,r)*(1.-smoothstep(.89,.99,r));
        c+=vec3(.65,.68,.7)*(1.-smoothstep(.09,.19,length(p-vec2(-.34,.5))));
    } else if(id==41) {
        vec3 env=mix(vec3(.96,.51,.34),vec3(.43,.28,.47),smoothstep(.02,.28,R.y));
        env=mix(env,vec3(.16,.23,.42),smoothstep(.28,.85,R.y));
        float band=.5+.5*sin(R.x*6.+R.y*9.+m*3.);
        float sun=pow(max(dot(R,keyLight),0.),60.);
        c=col*(.49+.20*sky)+env*(.8+.28*band)*(.16+.38*rim);
        c+=vec3(1.,.72,.44)*sun*.3+flare*.085;
        if(coupeTransmission>0.) {
            vec3 inside=texelFetch(coupeView,ivec2(gl_FragCoord.xy),0).rgb;
            float pass=coupeTransmission*(1.-.55*rim);
            c=mix(c,inside*vec3(.96,.969,1.),pass);
            c+=vec3(1.,.89,.79)*(.023+.07*sun)*band;
        }
    } else if(id==42 || id==43) {
        c*=light*(.80+.2*m);
        c+=flare*(id==43?.029:.068);
    } else if(id==44 || id==48 || id==50 || id==54) {
        float metal=id==48?.85:(id==50?.23:.51);
        c=c*light*(.61+.27*sky)+metal*(flare+vec3(.18,.17,.20)*rim);
    } else if(id==45 || id==49) {
        c=c*light+flare*.28+vec3(.1,.03,0.);
    } else if(id==47) {
        c=c*light*.55+vec3(.48,.022,.016)+flare*.16;
    } else if(id==51 || id==55) {
        c*=.58+.34*k;
    } else if(id==52 || id==58) {
        c=col*(id==52?1.34:1.1);
    } else if(id==53) {
        c*=vec3(.84,.80,.82);
    } else if(id==56 || id==57 || id==59) {
        float sheen=id==56?.055:.165;
        c=c*(.23+.84*light)+sheen*flare+vec3(.053,.034,.04)*rim;
    }
    return -1;
}
