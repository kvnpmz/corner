local a=require("house.audio")
local mix={gain=.46}
local T=math.pi*2
function mix.levels(e)
    local gain=({chase=-16.8,run=-16.9,fine=-18.6,done=-16.85,shirt=-17,pants=-17})[e.id] or -17.35
    return {db=gain,pan=e.speaker=="G" and .062 or -.062,fade=.0018}
end
function mix.process(e,x)
    local y=a.speech(x)
    if e.speaker=="G" then y=y+.32*a.filt(y,2100,5800) end
    local peak=a.peak(a.abs(y),501)
    return y*a.gaussian(a.minimum(1,4.6*a.std(y)/a.maximum(peak,.00001)),69)
end
function mix.reflection(s,e,x)
    local room=a.filt(x,245,3100)
    for _,v in ipairs{{379,.21,-36},{687,-.18,-39},{1075,.08,-44}} do
        s.add("atmosphere",room,{line=e.id,offset=v[1],pan=v[2],db=v[3],fade=.004})
    end
end
--- An old motor winds up and then falls away with Gus.
local function siren(s)
    local start=when("moment.print")-19
    local t=a.clock((1543-start)/30)
    local hz=a.interp(t,{0,.45,1.35,2.9,5.8,9.5,12.4,13.8,14.6,15.6},{145,293,467,497,315,462,336,478,411,271})
    local p=a.cumsum(hz*T/48000)
    local tone=a.sin(p)+.44*a.sin(2*p)+.075*a.sin(3*p)+.07*a.sin(p*.51)
    local env=a.interp(t,{0,.22,.70,.90,1.31,7,8,8.5,13.7,14,15.5},{0,.33,1,.83,.18,.20,.40,.24,.25,.62,0})
    s.add("atmosphere",tone*env,{frame=start,db=-40.5,fade=.04,pan=.16})
end
function mix.design(s)
    local random=rng(6401)
    local function put(x,f,db,pan)
        s.add("foley",x,{frame=f,db=db,pan=pan or 0,fade=.002})
    end
    s.fx("room",{at=0,["until"]=1578,db=-51})
    s.fx("traffic",{at=0,["until"]=592,db=-47,seed=6417})
    s.fx("traffic",{at=754,["until"]=1490,db=-49,seed=6418})
    s.fx("traffic",{at=1578,db=-45,seed=6419})
    for _,f in ipairs{35,56,697,1036,1049,1063,1160,1322,1341,1358,1501,1512} do
        s.fx("paper",{at=f,db=f==1063 and -39 or -40,seconds=f==1063 and .41 or .25,pan=f>658 and f<1161 and .25 or -.18,seed=640+f})
    end
    local paper=a.effect("paper",.53,rng(288))
    local snap=a.effect("paper",.13,rng(1535))
    for _,mark in ipairs{"first","back","second"} do
        local f=when("moment."..mark)
        put(paper,f,-33,.01)
        put(snap,f+15,-33,.01)
    end
    for _,f in ipairs{608,672,730,774,811,1121,1377,1622,1641,1743} do
        s.fx("cloth",{at=f,seconds=.34,db=-40,seed=f})
    end
    for _,f in ipairs{685,735,738,1135,1383} do s.fx("click",{at=f,db=-34,seed=f}) end
    for _,f in ipairs{693,1076} do
        local t=s.clock(.16)
        put(a.air(random,#t,650,4950)*a.exp(-20*t),f,f==1076 and -42 or -37,-.12)
    end
    local t=s.clock(.31)
    put((a.sin(T*375*t)+.52*a.sin(T*718*t))*a.exp(-22*t),1335,-36,-.12)
    siren(s)
    local shot=a.slice(a.raw("marv_pistol/sync.wav"),30*1600,48*1600)
    put(shot,when("moment.bang"),-23.4,.12)
    s.add("atmosphere",a.filt(shot,168,2800),{frame=1493,db=-32,fade=.005,pan=-.27})
    for _,step in ipairs(s.contacts({"G"})) do
        if step.frame<1544 or step.frame>1642 and step.frame<1736 then
            local db=step.frame<1578 and -28-.38*(step.frame-1493) or -33
            put(s.shoe(random,"G"),math.floor(step.frame+.5),db,step.frame<1578 and .3 or -.27)
        end
    end
    s.radio("music/skyline_car.mp3",{at=1581,start=15.8,heard="distant",db=-33,under=1,fade=.009,
        ["then"]={{1636,"near",-26,27},{1673,"full",-19.8,12},{1733,"muffled",-27,10},{1752,"distant",-36,24}}})
    local q=s.clock(4.6)
    local phase=T*(53*q+2.31*q*q)
    local car=(a.sin(phase)+.36*a.sin(2*phase)+.18*a.sin(5*phase)+.25*a.air(random,#q,112,1300))*a.exp(-1.17*(q-2.7)^2)
    put(car,1622,-33,.09)
end
return mix
