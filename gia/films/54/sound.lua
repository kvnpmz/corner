local mix={gain=0}
local tau=2*math.pi
local quiet={
    both=true,filthy=true,danger=true,sick=true,
    invent=true,more=true,real=true,cleanup=true
}

function mix.levels(e)
    local intimate=quiet[e.id]
    local pan=e.speaker=="G" and .048 or e.speaker=="B" and 0 or -.048
    return {db=intimate and -18.3 or -16.6,pan=pan,fade=.002}
end

local function china(s,at,frequency,db,pan,decay)
    local t=s.clock(.57)
    local ring=s.sin(tau*frequency*t)*s.exp(-decay*t)
    local wood=.35*s.sin(tau*frequency*2.342*t)*s.exp(-31*t)+.29*s.sin(tau*frequency*1.419*t)*s.exp(-17*t)
    local click=s.air(rng(5514+at),#t,290,6500)*s.exp(-149*t)
    s.add("foley",(ring+wood+.39*click)*(1-s.exp(-880*t)),{frame=at,db=db,pan=pan,fade=.001})
end

local function kiss(s,at,tilt)
    local t=s.clock(.111)
    local breath=s.air(rng(5451+at),#t,345,2700)*s.exp(-43*t)
    local pop=s.sin(tau*(380+tilt)*t+2.8*s.sin(tau*37*t))*s.exp(-71*t)
    s.add("foley",breath+.49*pop,{frame=at,db=-37,pan=.11,fade=.002})
end

local function table(s)
    s.fx("room",{at=0,["until"]=1580,db=-49,seed=5441})
    s.fx("traffic",{at=4,["until"]=1568,db=-54,seed=4426})
    s.fx("cloth",{at=181,db=-46,pan=.1,seconds=.27})
    china(s,228,727,-47,-.02,22)
    china(s,442,745,-46,.04,19)
    china(s,400,1335,-31,.08,8)
    s.fx("cloth",{at=402,seconds=.261,db=-43,pan=.14})
    china(s,746,782,-42,-.17,21)
    s.fx("cloth",{at=766,seconds=.442,db=-38,pan=-.14})
    s.fx("paper",{at=778,seconds=.183,db=-45,pan=.2})
    s.fx("knock",{at=796,db=-44,pan=.15})
    s.fx("cloth",{at=803,seconds=.733,db=-35,pan=-.05})
    s.fx("knock",{at=825,db=-41,pan=-.18})
    s.fx("cloth",{at=834,seconds=.48,db=-42,pan=.07})
    s.fx("cloth",{at=878,seconds=.42,db=-42,pan=.09})
    s.fx("cloth",{at=1139,seconds=.163,db=-45,pan=-.11,seed=579+1139})
    s.fx("cloth",{at=1274,seconds=.231,db=-39,pan=-.093})
    s.fx("knock",{at=1289,db=-38,pan=.1})
    s.fx("cloth",{at=1290,seconds=.421,db=-37,pan=-.123})
    s.fx("cloth",{at=1322,seconds=.47,db=-42,pan=.078})
    kiss(s,1361,17)
    kiss(s,1380,-11)
    s.fx("cloth",{at=1402,seconds=.412,db=-34,pan=.21})
    s.fx("cloth",{at=1426,seconds=.338,db=-39,pan=.21})
    s.fx("cloth",{at=1448,seconds=.27,db=-43,pan=-.12})
    s.fx("cloth",{at=1475,seconds=.265,db=-46,pan=-.16})
    s.fx("latch",{at="moment.brass",db=-29,pan=.12})
    s.fx("knock",{at=1576,db=-38,pan=.24})
    local stream=rng(5454)
    for _,step in ipairs(s.contacts({"B"})) do
        local sample=math.floor(step.frame*s.spf+.5)
        s.add("foley",s.shoe(stream,step.actor,113),{offset=sample,db=-44+3*ease(step.frame,1245,1350),pan=.18})
    end
end

local function outside(s)
    s.fx("traffic",{at=1570,seconds=1.4,db=-35,seed=1545})
    s.fx("door",{at="moment.shut",db=-28,pan=-.18})
    s.fx("room",{at=1593,db=-49,seed=7713})
    s.fx("cloth",{at=1601,db=-36,pan=-.1,seconds=.373})
    s.engine({at=1622,key=1608,leave="moment.leave",db=-32,heard="near",["then"]={{1749,"full",-24,3}}})
    s.fx("cloth",{at=1631,db=-27,seconds=.67,pan=-.13,seed=5612})
    s.fx("cloth",{at=1657,db=-31,seconds=.28,pan=-.23,seed=8331})
    s.fx("click",{at="moment.click",db=-27,pan=.09})
    s.radio("music/skyline_car.mp3",{at="moment.click",db=-21,start=19.26,heard="near",["then"]={{1749,"muffled",-26,6}}})
    s.fx("cloth",{at=1719,db=-31,seconds=.394,pan=.03,seed=1875})
    s.fx("traffic",{at=1749,db=-39,seed=8874})
end

function mix.design(s)
    table(s)
    outside(s)
end

return mix
