local a=require("house.audio")
local call=require("call")
local mix={gain=.4}
local tau=2*math.pi
--- Leave the narrow phone speaker as the picture reaches Marv's seat.
function mix.process(e,x)
 local y=a.speech(x)
 if e.speaker=="M" and e.startSample<930*1600 then
  local line=a.filt(y,334,3810)
  local receiver=a.norm(line+.44*a.filt(line,1550,3070),a.db(y))
  if e.id~="third" then return receiver end
  local u=a.interp(a.time(y),{1.42,1.56},{0,1})
  return (1-u)*receiver+u*y
 end
 return y
end
function mix.levels(e)
 return {db=e.id=="denial" and -16.7 or e.id=="more" and -16.6 or -17.1,pan=e.speaker=="G" and -.056 or .062,fade=.002}
end
function mix.reflection(s,e,x)
 if e.speaker=="M" and e.startSample<1240*1600 then return end
 local wall=a.filt(x,240,2800)
 for _,v in ipairs{{876,.36,-36},{1881,-.31,-41}} do
  s.add("atmosphere",wall,{line=e.id,offset=v[1],pan=v[2],db=v[3],fade=.004})
 end
end
local function key(s,f,n)
 local t=a.clock(n==0 and .134 or .1)
 local lo,hi=697,1209
 if n==2 then hi=1336 elseif n==3 then hi=1477 elseif n==4 then lo=770 elseif n==0 then lo,hi=455,546 end
 local x=a.sin(tau*t*lo)+.81*a.sin(tau*t*hi)
 s.add("foley",x,{frame=f,db=n==4 and -25.5 or -29,pan=.057,fade=.009})
end
function mix.design(s)
 local r=rng(7461)
 local function fx(name,f,db,dur,pan)
  s.fx(name,{at=f,seconds=dur,db=db,pan=pan or .05,seed=7474+f})
 end
 s.fx("room",{db=-53})
 fx("traffic",0,-42,22.6,-.21)
 fx("traffic",513,-45,28,.22)
 fx("traffic",1374,-47,8.2,-.19)
 for _,foot in ipairs(s.contacts({"G","T"})) do
  local f=math.floor(foot.frame+.5)
  local m=foot.actor=="G"
  local far=f>919 and f<982 or f>1094 and f<1134 or f>1244 and f<1290
  local db=(m and -33.8 or -37.4)+r:uniform(-1.7,1.7)
  if f<47 or f>=493 and f<=524 or f>1314 and f<1380 then db=db+3.2 end
  if far then db=db-11 end
  local shoe=s.shoe(r,foot.actor,m and r:uniform(116,128) or r:uniform(141,158))
  s.add("foley",shoe,{offset=math.floor(foot.frame*s.spf+.5),db=db,pan=m and -.18 or .18,fade=.002})
 end
 for _,at in ipairs{75,123,213,293,379,402,468,547,644,679,778,843,980,1214,1298,1351,1594} do
  fx("cloth",at,-40,.29,-.14)
 end
 for _,press in ipairs(call.keys) do key(s,press[1],press[2]) end
 local pop=s.slice(s.raw("marv_pistol/sync.wav"),30*s.spf,42*s.spf)
 s.add("foley",pop,{frame="moment.pop-1",db=-21.8,pan=.057,fade=.012})
 s.radio("music/skyline_car.mp3",{at="moment.flag",start=19.26,["until"]=590,db=-26.75,heard="near",pan=.08,fade=.019,under=.33})
 local function skid(f,db)
  local t=a.clock(.343)
  local grit=a.air(r,#t,1300,4700)
  local y=(a.sin(tau*(952*t-591*t*t)+.12*grit)+.58*grit)*a.sin(t*math.pi/.343)^2
  s.add("foley",y,{frame=f,db=db,pan=.19,fade=.011})
 end
 skid(645,-39.5)
 skid(781,-38.5)
 fx("latch",1317,-27,.21,.19)
 fx("cloth",1322,-31,.34,.21)
 skid(1328,-29.5)
 fx("door",1333,-24,.25,.12)
 fx("knock",1336,-30,.17,.17)
 fx("paper",1346,-37,.28,.15)
 fx("cloth",1372,-34,.48,-.12)
end
return mix
