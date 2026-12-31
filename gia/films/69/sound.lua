local a=require("house.audio")
local mix={gain=.32}
local tau=2*pi
function mix.levels(e)
    return {pan=e.speaker=="M" and -.056 or .056,db=-17,fade=.0018}
end
function mix.reflection(s,e,x)
    local front=a.filt(x,248,3120)
    s.add("atmosphere",front,{line=e.id,offset=822,pan=.42,db=-37.2,fade=.005})
    s.add("atmosphere",front,{line=e.id,offset=1924,pan=-.34,db=-41,fade=.008})
end
--- The same short double toot identifies the delivery from the replay and from a block away.
local function horn(s,r,f,len,db,far)
    local t=a.clock(len/30)
    local n=a.air(r,#t,540,3140)*.071
    for _,hz in ipairs{372,463} do
        local w=tau*hz*t+.41*a.exp(-100*t)+.15*a.sin(tau*14*t)
        n=n+a.sin(w)+.43*a.sin(2*w)+.25*a.sin(3*w)+.085*a.sin(5*w)
    end
    local y=a.tanh(n*.77)
    if far then y=a.filt(y,310,1190) end
    s.add("foley",y,{frame=f,db=db,pan=far and .3 or -.18,fade=.01})
    s.add("atmosphere",a.filt(y,361,1957),{frame=f+2,db=db-12,pan=far and -.2 or .26,fade=.019})
end
--- Two axles, a spring bouncing back and water on the wheel wells.
local function hit(s,r,f,weight,level)
    local t=a.clock(.61)
    local low=tau*weight*t+2.44*(1-a.exp(-60*t))
    local drop=(a.sin(low)+.61*a.sin(1.54*low))*a.exp(-17*t)
    local snap=a.air(r,#t,251,1755)*a.exp(-53*t)
    local spray=a.air(r,#t,540,5024)*t*a.exp(-10.7*t)
    s.add("foley",drop+.66*snap,{frame=f,db=level,fade=.002,pan=-.11})
    s.add("foley",spray,{frame=f+1,db=level-9,fade=.043,pan=-.21})
    s.add("foley",a.sin(2.2*low)*a.exp(-24*t)+.5*snap,{frame=f+5,db=level-8,pan=.06,fade=.003})
end
local function roll(s,r,f,seconds,loud)
    local t=a.clock(seconds)
    local u=t/seconds
    local w=2*pi*t*(82+24*u+3*a.sin(t*1.5))
    local motor=a.sin(w)+.33*a.sin(w*2)+.24*a.sin(w*3)+.06*a.sin(w*6)
    local road=a.air(r,#t,161,892)+.26*a.air(r,#t,816,3817)
    local level=.18+.82*a.sin(pi*u)^2
    s.add("atmosphere",(motor+road*.8)*level,{frame=f,db=loud,fade=.06,pan=-.13})
end
function mix.design(s)
    local r=rng(6961)
    s.fx("room",{db=-50,seed=69})
    s.fx("traffic",{db=-44,seed=691})
    local function rustle(f,n,db)
        s.fx("cloth",{at=f,seconds=n,db=db,seed=6900+f})
    end
    rustle(65,.41,-40)
    rustle(347,.68,-34)
    rustle(418,.46,-37)
    rustle(506,.57,-36)
    s.fx("click",{at=546,seconds=.13,db=-33,seed=4109})
    roll(s,r,604,5.64,-35)
    local beep=when("moment.toot")
    horn(s,r,beep,4,-25,false)
    horn(s,r,beep+9,6,-24,false)
    rustle(beep+7,.37,-32)
    roll(s,r,957,2.19,-32)
    roll(s,r,1024,2.13,-31)
    local pothole=when("moment.thump")
    hit(s,r,pothole,96,-24)
    hit(s,r,pothole+22,108,-26)
    hit(s,r,pothole+56,71,-23.5)
    hit(s,r,pothole+80,77,-25)
    s.radio("music/neon_drive.wav",{at=1187,["until"]=1328,db=-27.5,heard="near",fade=.04,under=.34})
    roll(s,r,1186,4.71,-37)
    rustle(1330,.38,-38)
    rustle(1501,.43,-31)
    horn(s,r,1519,4,-32,true)
    horn(s,r,1526,6,-31,true)
end
return mix
