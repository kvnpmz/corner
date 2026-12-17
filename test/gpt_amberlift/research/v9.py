from pathlib import Path
exec(open('research/changes.py').read().split("edit('scene.py'")[0])
edit("diffuse.glsl",[
("vec3(.66,.34,.077)","vec3(.81,.362,.065)"),
("vec2(.033,.565),vec2(.299,.249)","vec2(.079,.55),vec2(.237,.25)"),
("1.-wall*.31","1.-wall*.398"),
("res=res*.92+vec3(.032,.04,.076)","res=res*.81+vec3(.038,.045,.067)"),
("vec3(.197,.104,.015)*pool(pos.xz,vec2(.045,.53),vec2(.22,.31))","vec3(.33,.169,.024)*pool(pos.xz,vec2(.028,.459),vec2(.247,.24))"),
("res=alb*(ambient+direct)+shine*spec;","""float poolLight=pool(pos.xy,vec2(.314,.312),vec2(.38,.232));
  ambient+=vec3(.56,.256,.03)*poolLight*smoothstep(-.38,-.18,pos.z)*(1.-smoothstep(.06,.26,pos.z));
  ambient+=vec3(.142,.057,.004)*pool(pos.xy,vec2(.03,.16),vec2(.2,.245))*smoothstep(.29,.38,pos.z)*(1.-smoothstep(.49,.7,pos.z));
  ambient*=1.-.11*smoothstep(.55,.87,pos.z);
  res=alb*(ambient+direct)+shine*spec;"""),
('res=alb;','res=alb*(pos.z<-.74?1.:.91);'),
("vec3(.146,.104,.042)","vec3(.124,.08,.029)"),
])
edit('fx.py',[
('.69 * w / 720','.73 * w / 720'),
('.007','0.0048') if False else ("* 0.007","* 0.0048"),
("0.20 *","0.21 *"),
("0.895 * a + 0.105","0.918 * a + 0.082"),
("1.066 + 0.344","1.043 + 0.338")
])
edit('render.py',[
('0.09, -0.014, -0.134','0.071, -0.011, -0.11'),
('0.012 * s','0.009 * s'),
('0.004 * s','0.0032 * s'),
])
