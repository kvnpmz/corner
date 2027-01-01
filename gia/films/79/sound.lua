local a=require("house.audio")
local mix={gain=.5}
local tau=2*pi
function mix.levels(e)
 return {db=e.speaker=="M" and -17.35 or -17.1,pan=e.speaker=="M" and -.047 or .047,fade=.0017}
end
function mix.reflection(s,e,x)
 local outside=e.id=="key" or e.id=="liberty"
 local y=a.filt(x,190,3280)
 s.add("atmosphere",y,{line=e.id,offset=outside and 932 or 577,pan=.36,db=outside and -33 or -36,fade=.002})
 s.add("atmosphere",y,{line=e.id,offset=outside and 1851 or 1154,pan=-.42,db=outside and -39 or -41,fade=.002})
end
function mix.design(s)
 local stream=rng(7907)
 local function add(x,f,db,pan,fade)
  s.add("foley",x,{frame=f,db=db,pan=pan or 0,fade=fade or .002})
 end
 local function fx(name,f,db,duration,pan)
  s.fx(name,{at=f,seconds=duration,db=db,pan=pan or 0,seed=7900+f})
 end
 local function ring(f,hz,db,decay,pan)
  local t=a.clock(.42)
  local x=.53*a.air(stream,#t,1500,7700)*a.exp(-210*t)
  for _,p in ipairs{{1,1},{1.998,.47},{2.882,.27},{4.37,.102}} do
   x=x+p[2]*a.sin(t*hz*tau*p[1])*a.exp(-t*decay*p[1]^.58)
  end
  add(x,f,db,pan,.001)
 end
 local function spring(f,db,rate)
  local t=a.clock(.46)
  local phase=tau*(t*rate+3.23*a.sin(t*35)*a.exp(-t*5))
  add((a.sin(phase)+.27*a.sin(phase*2.01)+.13*a.sin(phase*3.55))*a.exp(-t*8),f,db,.04)
 end
 local function latch(f,side)
  fx("latch",f,-30,.158,side)
  fx("door",f+1,-27,.31,side)
 end
 s.fx("traffic",{at=0,db=-49,seed=1317})
 s.fx("room",{at=0,db=-51,seed=7905})
 s.radio("music/neon_drive.wav",{at=0,start=4,["until"]=771,db=-28,under=.40,heard="near",fade=.06,pan=-.05,
  ["then"]={{118,"muffled",-29,5},{188,"near",-27,5},{373,"muffled",-33,5},{463,"near",-28,5},{692,"muffled",-34,6}}})
 fx("cloth",4,-37,.61,-.24)
 fx("latch",294,-31,.19,-.29)
 fx("cloth",309,-35,.63,-.26)
 spring(337,-32,138)
 latch(350,-.17)
 for _,f in ipairs{372,380} do fx("knock",f,-29,.147,.25) end
 ring(439,1696,-36,12,.12)
 fx("cloth",577,-32,.62,.12)
 fx("door",602,-29,.25)
 spring("moment.bump",-28,102)
 latch(643,.2)
 fx("click",768,-33,.081)
 fx("cloth",778,-32,.41,.27)
 fx("latch",795,-31,.114,.19)
 local blast=a.slice(a.raw("marv_pistol/sync.wav"),31*1600-170,53*1600)
 add(blast,"moment.bang",-20.7,.12,.0008)
 local echo=a.filt(blast,126,2550)
 s.add("atmosphere",echo,{frame=806,db=-32,pan=-.48,fade=.003})
 s.add("atmosphere",echo,{frame=811,db=-36,pan=.47,fade=.01})
 local t=a.clock(.584)
 add((a.sin(tau*(790*t+1310*t*t))+.15*a.air(stream,#t,2600,6400))*a.exp(-4*t),805,-33,.25,.014)
 fx("latch",833,-30,.123)
 spring(835,-33,326)
 ring("moment.flag",1096,-25,8,.018)
 fx("paper",923,-34,.49,-.13)
 fx("knock",946,-26,.154)
 ring(946,191,-29,24,.015)
 fx("paper",953,-35,.35)
 fx("cloth",1043,-39,.28,-.22)
 for _,f in ipairs{1147,1151,1163,1179} do ring(f,1614+(f%4)*227,-37,28,.17) end
 fx("click",1291,-32,.14,-.17)
 fx("cloth",1308,-38,.45,-.16)
 latch(1415,-.2)
 s.radio("music/neon_drive.wav",{at=1414,start=31,["until"]=1502,db=-28,under=.3,heard="near",fade=.08,pan=.035})
 s.engine({key=1415,at=1425,leave=1488,db=-32,heard="near",["then"]={{1492,"distant",-45,16}}})
 fx("cloth",1507,-36,.43,.15)
 for _,f in ipairs{1525,1536,1541,1559} do ring(f,1445+(f%3)*369,-38,27,.18) end
 fx("latch",1561,-27,.135)
 fx("cloth",1565,-32,.623)
 local roll=a.clock(.68)
 local slats=(.6+.36*a.sin(roll*163))*a.air(stream,#roll,122,1743)
 add(slats,1566,-35,0,.05)
 fx("door",1586,-28,.235)
 ring(1587,349,-30,25,0)
end
return mix
