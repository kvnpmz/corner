from pathlib import Path
exec(open('research/changes.py').read().split("edit('scene.py'")[0])
edit('diffuse.glsl',[
("uniform float tm;","uniform vec3 mug;"),
('float shadow','''float pool(vec2 p,vec2 center,vec2 r){
 vec2 d=(p-center)/r;return exp(-dot(d,d));
}
float shadow'''),
('(.16+vis*.84)*(.76/(.86+ll))','(.25+vis*.75)*(.60/(.73+ll))'),
('vec3(1.03,.82,.53)','vec3(1.12,.855,.47)'),
('vec3(.475,.415,.39)+vec3(.095,.089,.101)','vec3(.436,.377,.366)+vec3(.068,.064,.068)'),
('vec3(.14,.128,.112)','vec3(.165,.125,.087)'),
('vec3(.08,.125,.21)','vec3(.071,.094,.174)'),
('res=alb*(ambient+direct)+shine*spec;','''// Broad honey-coloured bounce from the booth, with a cool window edge.
  float wall=1.-smoothstep(-.43,-.31,pos.z);
  float bounce=pool(pos.xy,vec2(.12,.6),vec2(.37,.31));
  ambient+=wall*bounce*vec3(.59,.27,.066);
  ambient*=1.-wall*.19;
  ambient+=vec3(.15,.088,.047)*pool(pos.xy,vec2(.07,.437),vec2(.241,.28));
  res=alb*(ambient+direct)+shine*spec;
  if(pos.y<.0004 && pos.z>.18){
    float ao=.75*pool(pos.xz,vec2(-.251,.698),vec2(.118));
    ao+=.78*pool(pos.xz,vec2(-.034,.761),vec2(.055));
    ao+=.73*pool(pos.xz,mug.xz,vec2(.055)) *exp(-mug.y*18.);
    ao+=.52*pool(pos.xz,vec2(.145,.433),vec2(.113,.065));
    ao+=.53*pool(pos.xz,vec2(-.213,.329),vec2(.124,.095))*exp(-mug.y*9.);
    res*=1.-min(.78,ao);
    res+=vec3(.098,.051,.014)*pool(pos.xz,vec2(.045,.53),vec2(.22,.31));
  }'''),
('rendered=vec4(res,1.);','''if(pos.z<-.74){
   // A thin, dusty window pane.
   vec2 glass=(eye+(pos-eye)*((-.483-eye.z)/(pos.z-eye.z))).xy;
   float sheen=pool(glass,vec2(.61,.71),vec2(.28,.35));
   res=res*.92+vec3(.034,.051,.094)+vec3(.087,.049,.019)*sheen;
  }
  rendered=vec4(res,1.);'''),
('smoothstep(.29,.2,r.y)','(1.-smoothstep(.2,.29,r.y))'),
])
edit('render.py',[
("if 'tm' in program:program['tm']=t","program['mug']=tuple(info['cup'])"),
('return finish(a,t','return finish(a,t'),
(' glow=cv.resize',''' from fx import grade
 return grade(a,t,proj,info)
 glow=cv.resize'''),
])
