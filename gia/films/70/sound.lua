local a=require("house.audio")
local race=require("sprint")
local mix={gain=.38}
local tau=2*math.pi
function mix.levels(e)
    return {db=e.id=="fine" and -16.65 or -17.13,pan=e.speaker=="G" and -.067 or .067,fade=.0017}
end
function mix.reflection(s,e,x)
    local q=a.filt(x,250,3120)
    local side=e.speaker=="G" and 1 or -1
    s.add("atmosphere",q,{line=e.id,offset=608,db=-35.2,pan=.37*side,fade=.002})
    s.add("atmosphere",q,{line=e.id,offset=1524,db=-42.5,pan=-.47*side,fade=.003})
end
function mix.design(s)
    local r=rng(7031)
    local function fx(name,f,v,d,p)
        s.fx(name,{at=f,seconds=d,db=v,pan=p or -.11,seed=8372+(f>=1661+race.extra and f-race.extra or f)})
    end
    local function play(t,f,db,p,fade)
        s.add("foley",t,{frame=f,db=db,pan=p or -.14,fade=fade or .0006})
    end
    local function ring(f,hz,db)
        local t=a.clock(.21)
        local q=a.air(r,#t,1400,8300)*a.exp(-255*t)
        for _,mode in ipairs{{1,.94,33},{1.62,.46,39},{2.31,.59,47},{3.82,.32,62}} do
            q=q+mode[2]*a.sin(t*hz*tau*mode[1])*a.exp(-t*mode[3])
        end
        play(q,f,db)
    end
    local function foot(f,db,hz)
        local t=a.clock(.144)
        local p=a.sin((hz*t+1.2*(1-a.exp(-157*t)))*tau)
        play((p*.83+.34*a.air(r,#t,85,890))*a.exp(-t*39)+.29*a.air(r,#t,580,4514)*a.exp(-t*133),f,db)
    end
    fx("traffic",0,-45.5,s.samples/48000,.17)
    fx("room",0,-51,s.samples/48000,.08)
    s.radio("music/neon_drive.wav",{at=0,["until"]=1531,db=-34.4,heard="near",under=.49,pan=.17,fade=.033,
        ["then"]={{47,"near",-30.8,11},{145,"near",-33.7,10},{477,"near",-31.2,7},{620,"near",-33.6,8},
        {798,"near",-30.9,9},{875,"near",-33.9,8},{1068,"muffled",-45,3},{1100,"near",-32,6},
        {1160,"near",-38,6},{1227,"near",-35,7},{1278,"near",-32.7,12}}})
    s.radio("music/neon_drive.wav",{at=1531+race.extra,start=1531/30,db=-37,heard="near",under=.49,pan=.17,fade=.033,
        ["then"]={{1661+race.extra,"near",-26.7,7}}})
    fx("cloth",5,-40,.39)
    fx("paper",111,-40,.35)
    fx("cloth",137,-41,.48)
    fx("cloth",303,-41,.38)
    fx("cloth",394,-36,.62)
    fx("click",476,-36,.113,.25)
    fx("cloth",529,-40,.27)
    fx("cloth",752,-37,.62)
    fx("cloth",865,-38,.55)
    fx("click",1077,-29,.1,.02)
    ring(1081,840,-38)
    fx("cloth",1160,-40,.4)
    foot(1234,-34,176)
    foot(1238,-35,242)
    fx("cloth",1242,-37,.46)
    foot(1248,-28,112)
    foot(1250,-33,139)
    foot(1258,-34,154)
    foot(1264,-32,130)
    for _,strike in ipairs{{1252,1641,-33},{1254,1954,-36},{1264,1535,-32},{1266,2340,-36},{1271,1635,-39},{1352,1620,-40},{1537,1541,-37}} do
        ring(table.unpack(strike))
    end
    for _,f in ipairs{1270,1356,1533} do
        local t=a.clock(.21)
        local q=a.air(r,#t,490,2690)+.21*a.air(r,#t,2600,4000)
        play(q*a.exp(-t*16),f,-39,-.14,.018)
    end
    fx("cloth",1410,-39,.55)
    fx("click",race.ready,-32,.092,.03)
    fx("click",race.ready+7,-32,.092,.03)
    local pop=a.slice(a.raw("marv_pistol/sync.wav"),30*1600,44*1600)
    play(pop,race.pop-1,-22,.01,.003)
    local t=a.clock(.308)
    local dash=a.air(rng(7016),#t,320,3920)*a.sin(t*math.pi/.308)^3
    play(dash,race.gone-3,-30,.19)
    fx("latch",race.click,-23,.166,.21)
    ring(race.click+2,1275,-32)
    fx("door",1661+race.extra,-28,.27,-.22)
    fx("cloth",1666+race.extra,-34,.29,.08)
    fx("latch",1679+race.extra,-27,.18,.02)
    ring(1680+race.extra,915,-35)
    s.engine({key=1683+race.extra,at=1696+race.extra,db=-29,pan=.02,heard="near",seed=7066})
end
return mix
