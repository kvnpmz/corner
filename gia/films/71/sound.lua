local list=require("list")
local mix={gain=.56}
local tau=2*math.pi
function mix.levels(e)
    local g=e.speaker=="G"
    return {db=g and -18.05 or -18,pan=g and .065 or -.055,fade=.002}
end
--- A short pen downstroke and a longer scratch, with the turn on the fourth frame.
local function slash(s,stream,frame)
    local t=s.clock(.365)
    local rasp=s.air(stream,#t,1300,6600)
    local grain=s.air(stream,#t,230,760)
    local arc=.91*s.exp(-440*(t-.064)^2)+.83*s.exp(-295*(t-.218)^2)
    s.add("foley",(rasp+.45*grain)*arc*(1+.14*s.cos(t*238)),{frame=frame,db=-34,pan=.06,fade=.009})
    local c=s.clock(.069)
    s.add("foley",s.sin(1940*c)*s.exp(-94*c),{frame=frame,db=-38,pan=.055,fade=.001})
end
local function metal(s,at,pan,db)
    for j=1,3 do
        local t=s.clock(.22)
        local hz=({1451,1824,1209})[j]
        local key=s.sin(tau*hz*t)+.47*s.sin(tau*hz*1.546*t)+.345*s.sin(tau*hz*2.23*t)
        s.add("foley",key*s.exp(-33*t),{frame=at+(j-1)*2,db=db-j*1.6,pan=pan,fade=.002})
    end
end
local function road(s)
    local t=s.clock(4.96)
    local phase=tau*546*t-228*s.cos(t*4.31)
    local y=(s.sin(phase)+.26*s.sin(2*phase))*(.39+.61*s.exp(-.74*(t-2.29)^2))
    s.add("atmosphere",y,{frame=1073,db=-39,pan=.26,fade=.47})
    s.fx("traffic",{at=1070,seconds=6.27,db=-41,fade=.52,pan=.13})
    s.fx("traffic",{at=1114,["until"]=1174,db=-34,fade=.08})
end
function mix.design(s)
    local stream=rng(7106)
    s.fx("room",{db=-47,seed=117})
    s.radio("music/neon_drive.wav",{at=0,start=0,["until"]=854,db=-33,heard="near",under=.49,pan=.13,
        ["then"]={{760,"muffled",-41,2},{793,"near",-34,4}},fade=.11})
    s.fx("cloth",{at=31,seconds=.46,db=-42,pan=-.21})
    s.fx("paper",{at=232,seconds=.67,db=-38,pan=.24})
    s.fx("paper",{at=262,seconds=.85,db=-34,pan=.05})
    s.fx("click",{at=296,db=-34,pan=.08})
    local t=s.clock(.381)
    s.add("foley",s.sin(tau*438*t)+.82*s.sin(tau*478*t),{frame="moment.ring",db=-38,pan=-.08,fade=.026})
    s.fx("click",{at=362,db=-36,pan=-.06})
    for i=1,#list.rows do slash(s,stream,list.check(i)) end
    local wheel=s.clock(.745)
    local wheelrush=s.air(stream,#wheel,83,620)
    s.add("foley",wheelrush*(.86+.26*s.sin(80*wheel)),{frame=767,db=-34,pan=-.22,fade=.081})
    local brake=s.clock(.21)
    s.add("foley",s.sin(tau*(816*brake+678*brake^2)+1.3*s.sin(112*brake))*s.exp(-10*brake),{frame=765,db=-33,pan=-.09,fade=.014})
    s.fx("click",{at=784,db=-31,pan=-.32})
    s.fx("cloth",{at=937,db=-39,pan=.22})
    metal(s,1051,-.18,-34)
    road(s)
    s.fx("cloth",{at=1182,db=-43,pan=.08})
    s.fx("latch",{at=1522,db=-32})
    metal(s,1527,.22,-34)
    for _,step in ipairs(s.contacts({"G"})) do
        s.add("foley",s.shoe(stream,"G"),{offset=math.floor(step.frame*s.spf+.5),db=-32,pan=.03})
    end
    s.fx("door",{at=1566,db=-28,pan=-.08,seconds=.335,fade=.005})
end
return mix
