#version 330
in vec3 P,N,C;
in vec2 U;
out vec4 color;
uniform vec3 eye;
uniform sampler2D tex;
uniform int mode;
uniform mat4 sunVP;
uniform mat4 gardenVP;
uniform sampler2DShadow gardenMap;
uniform int casting;
uniform sampler2DShadow shadowmap;
uniform vec3 ambient;
uniform vec3 keycolor;
uniform float warmth;
uniform int interior;
uniform float phase;
uniform vec4 feet[40];
float visibility(vec3 p){
 vec3 uv=(sunVP*vec4(p,1)).xyz*.5+.5;
 if(max(abs(uv.x-.5),abs(uv.y-.5))>.49)return 1.;
 float s=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
 s+=texture(shadowmap,uv+vec3(float(i)*.0015,float(j)*.0015,-.00085));
 return s/9.;
}
uniform float light;
uniform vec3 key;
void main(){
 if(casting==1){color=vec4(1);return;}
 vec4 texel=texture(tex,U);
 if(texel.a<0.42) discard;
 vec3 base=texel.rgb*C;
 vec3 norm=normalize(N),V=normalize(eye-P);
 vec3 L=normalize(key);
 float sun=max(dot(norm,L),0.);
 float sky=.5+.5*norm.y;
 float back=max(0.,dot(norm,normalize(vec3(1,.45,-.55))));
 float dist=length(P-eye);
 vec3 lit=ambient+vec3(.255,.228,.195)*sky+keycolor*sun+vec3(.23,.193,.146)*back;
 if(mode==1){
   base=clamp((base-.42)*1.14+.42,0.,1.);
   lit+=vec3(.079,.064,.049)+vec3(.039,.036,.031)*pow(max(dot(norm,normalize(V+L)),0.),13.);
 }
 if(mode==2)lit=vec3(1.005);
 if(mode==3){
   lit+=vec3(.159,.119,.09)*pow(max(0.,dot(norm,normalize(V+L))),9.);
 }
 if(mode==4)lit*=.82;
 if(mode==5 || mode==27){
   lit+=vec3(.35,.23,.15)*sun;
   lit*=.73+.27*smoothstep(.0,2.,P.y);
 }
 if(mode==6)lit=vec3(1.);
 if(mode==10)lit=vec3(1.1,.99,.9);
 if(mode==11)lit*=vec3(.96,.91,.88);
 if(mode==12)lit=vec3(1);
 if(mode==13)lit+=vec3(.32,.24,.16);
 if(mode==14)lit=vec3(.78,.75,.68);
 if(mode==15)lit=vec3(.1);
 if(mode==16)lit=vec3(.64,.61,.6);
 if(mode==17)lit=vec3(.87,.82,.8);
 if(mode==18)lit=vec3(.62,.59,.525)+vec3(.13,.11,.08)*sky;
 if(mode==20)lit=vec3(.42,.388,.358)+vec3(.37,.352,.321)*sky+vec3(.115,.085,.049)*sun;
 if(mode==21){
   lit*=vec3(.84,.82,.8);
   lit+=vec3(.35,.31,.27)*pow(max(dot(norm,normalize(V+L)),0.),27.);
 }
 if(mode==22){
  float a=dot(norm,V)*dot(norm,V);
  lit=vec3(.6,.602,.627)+vec3(.25,.22,.17)*cos(18.*norm.y+1.1)+vec3(.28,.28,.22)*pow(1.-a,3.);
 }
 if(mode==23){
  lit*=.87+.13*cos(17.*U.x);
  lit+=vec3(.29,.213,.14)*pow(max(0.,dot(norm,normalize(V+L))),15.);
 }
 if(mode==26)lit=vec3(.87,.89,.935)+.29*sun;
 if(mode==24)lit=vec3(.92,.91,.87);
 if(mode==25)lit+=vec3(.18,.14,.096)*pow(max(0.,dot(norm,normalize(V+L))),12.);

 if(mode==19)lit=vec3(.38,.34,.312)+vec3(.468,.422,.386)*sky;
 if(mode==7){
   lit+=vec3(.5,.44,.39)*pow(max(0.,dot(norm,normalize(V+L))),16.)+.22*pow(1.-abs(dot(V,norm)),2.);
 }
 if(mode==8){
  color=vec4(mix(vec3(1,.81,.62),vec3(.18,.56,.9),smoothstep(-.08,.48,-V.y)),1);
  return;
 }
 if(mode==9)lit*=.6+.4*sky;
 if(mode<=4 || mode==9 || mode==21 || mode==25 || mode==23){
   float vis=visibility(P+norm*.0011);
   float amt=mode==2?.13:mode==1?.207:.39;
   lit*=(1.-amt*(1.-vis));
   lit+=vec3(.125,.105,.088)*pow(max(dot(norm,normalize(vec3(1,.45,-.75))),0.),2.);
   lit+=vec3(.085,.047,.014)*sun*warmth;
 }
 if(mode==5 || mode==11){
  float d=sin(P.x*2.8+P.z*1.6+P.y*.7);
  lit*=.91+.09*d;
 }
 if(mode==11)lit+=vec3(.068,.042,.026);
 if(mode==3){
   float rim=1.-max(0.,dot(norm,V));
   lit+=vec3(.083,.050,.039)*pow(rim,2.);
 }
 if (mode!=6 && mode!=2 && mode!=10 && light>.5){
   if(interior==1 && dist<2.25) {
     float canopy=smoothstep(5.1,7.83,phase);
     float bounce=smoothstep(-.21,.41,P.x);
     float sill=smoothstep(.52,.92,P.y-.092*P.x);
     lit*=mix(vec3(.63,.61,.63),vec3(.985,1.,1.02),sill);
     lit+=vec3(.109,.064,.035)*sill*bounce*max(0.,-norm.x);
     if(mode==1){
       lit*=1.-.135*(1.-bounce);
       lit+=bounce*(vec3(.136,.121,.105)+vec3(.075,.072,.085)*canopy);
     }
     if(mode==3)lit+=vec3(.09,.067,.049)*sky;

     float crossbar=P.z+P.x*.41+P.y*.33+phase;
     float shade=smoothstep(-.65,.29,sin(crossbar*.82)+.36*cos(crossbar*2.21));
     float window=smoothstep(.72,.95,P.y+.12*P.x);
     lit*=vec3(.903,.94,.964)+vec3(.139,.112,.086)*shade;
     lit+=window*shade*vec3(.19,.144,.089)*pow(abs(norm.x),1.3);
   }
   if(interior==2) {
     float beam=P.y+.42*P.z-.64*P.x;
     float jamb=smoothstep(.12,.19,abs(fract(beam*.724)-.5));
     float attenuation=smoothstep(.41,1.51,abs(P.x)-.24*P.z);
     lit*=1.-.27*attenuation;
     lit+=vec3(.43,.38,.25)*attenuation*jamb;
     lit+=vec3(.17,.215,.26)*pow(max(dot(norm,normalize(vec3(.97,.34,-.32))),0.),3.);
     if(mode==7)lit*=.77;
   }
   if(interior==3){
     lit*=.87+.13*smoothstep(.058,.164,abs(fract(4.8*(P.x+.53*P.z-.15*P.y))-.5));
   }
 }
 vec3 col=base*mix(vec3(1),lit,light);
 if(light>.5 && (mode==24 || mode==25 || mode==26)){
   for(int j=0;j<40;j++){
    vec4 a=feet[j];if(a.w<.001)break;
    vec3 d=(P-a.xyz)/max(.001,a.w);
    d.y*=2.;
    col*=1.-.41*(1.-smoothstep(.27,1.32,dot(d,d)));
   }
 }
 if(light>.5){
   if(mode==26 || mode==5 || mode==11){
    vec3 q=(gardenVP*vec4(P,1)).xyz*.5+.5;
    if(max(abs(q.x-.5),abs(q.y-.5))<.49){
     float litArea=0.;
     for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
        litArea+=texture(gardenMap,q+vec3(.00058*i,.00058*j,-.00099));
     col*=mix(vec3(.643,.69,.777),vec3(1.092,1.046,1.01),litArea/9.);
    }
   }
   vec2 garden=P.xz-P.y*vec2(.77,.57);
   float fringe=sin(garden.x*9.+garden.y*5.)*.23+cos(garden.x*4.-garden.y*8.)*.32+cos(garden.y*15.+garden.x*10.)*.21+sin(garden.x*25.+garden.y*32.)*.17;
   float shade=smoothstep(.22,.52,fringe+.42*smoothstep(1.2,4.1,abs(garden.x)));
   if(mode==26 || mode==5 || mode==11)
    col*=mix(vec3(1.046,1.02,.975),vec3(.627,.68,.765),shade);
   if(mode==1 || mode==3 || mode==0 || mode==23){
    col+=base*vec3(.192,.178,.167)*max(0.,-norm.z);
    if(mode==1){
     float fill=1.-smoothstep(.19,.74,dot(base,vec3(.32,.55,.13)));
     col+=base*vec3(.198,.206,.244)*fill + vec3(.032,.028,.026)*fill;
    }
    if(mode==3)col+=base*.12;
    col+=base*vec3(.198,.14,.09)*pow(1.-abs(dot(V,norm)),3.);
   }
   col *= 1.-.15*smoothstep(1.6,4.6,dist);
   col = mix(col,vec3(dot(col,vec3(.28,.58,.14))),.058);
   col = min(col, vec3(.86) + .14*(1.-exp(-max(col-.86,vec3(0.))*6.)));
 }
 col=mix(col,vec3(.956,.824,.681),1.-exp(-.026*max(0.,dist-2.2)));
 color=vec4(col,1);
}