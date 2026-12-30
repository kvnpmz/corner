local aim=require("aim")
local mix={gain=0}
local pan={M=-.034,G=.067,A=-.091}
function mix.levels(e)
    return {pan=pan[e.speaker],db=e.id=="order" and -17.5 or -18}
end

function mix.design(s)
    local function fx(name,f,db,p) s.fx(name,{at=f,db=db,pan=p or 0}) end
    local function put(x,f,db,p,offset)
        s.add("foley",x,{frame=f,db=db,pan=p or 0,offset=offset or 0,fade=.0016})
    end
    local function strike(hz,f,db,p,decay)
        local t=s.clock(.26)
        local a=2*pi*hz*t
        local x=(s.sin(a)+.49*s.sin(2.77*a)+.22*s.sin(4.72*a))*s.exp(-decay*t)
        put(x,f,db,p)
    end
    local function shuffle(f,len,low,high,db,p)
        local t=s.clock(len)
        put(s.air(rng(f+651),#t,low,high)*s.sin(pi*t/len)^2,f,db,p)
    end
    local function keys(f,l)
        for i,a in ipairs{0,2,3,6} do strike(1133+i*236,f+a,l-i*.8,-.1,18+6*i) end
        fx("latch",f,l+1)
    end
    local function bang(f)
        local shot=s.slice(s.raw("marv_pistol/sync.wav"),30*1600,48*1600)
        put(shot,f-1,-25.4,-.084)
        s.add("atmosphere",s.filt(shot,190,3320),{frame=f+2,offset=321,db=-36,pan=.31,fade=.004})
        for i=1,7 do strike(1354+134*i,f+i*2,-40-i,.24,62) end
    end
    s.fx("room",{db=-52})
    s.radio("music/neon_drive.wav",{start=.75,at=0,["until"]="moment.bang",db=-33.4,under=.67,heard="near",fade=.004,pan=-.1})
    local knock=s.effect("knock",.24,rng(6502))
    for _,f in ipairs{125,when("moment.knock")} do
        put(knock,f,-29,-.14)
        strike(463,f,-34,-.12,33)
    end
    for i=1,11 do
        local p=.44*sin(i*4)
        put(s.effect("knock",.22,rng(66+i)),124+i%8,-39,p,123*i)
    end
    fx("cloth",173,-37)
    fx("cloth",201,-34)
    strike(108,209,-31,0,18)
    fx("knock",209,-31)
    for _,f in ipairs{385,397,421,984,997,1009,1022,1034} do strike(826,f,-43,-.21,82) end
    shuffle(463,.37,144,755,-36,-.21)
    shuffle(554,1.92,311,1800,-43,.34)
    for i=0,9 do strike(82,554+i*7,-44,-.2,30) end
    for _,v in ipairs(aim.views) do
        if v.draw then shuffle(v.draw,.25,341,3818,-39,-.21) end
        shuffle(v.start,.36,220,1260,v.draw and -38 or -31,.29*v.direction)
        if v.person=="P" then fx("cloth",v.start,v.draw and -39 or -35) end
    end
    fx("latch",750,-32)
    fx("click",760,-32)
    fx("knock",767,-33)
    for _,f in ipairs{879,993,1298} do fx("click",f,-35,-.15) end
    for i,f in ipairs{776,780,785,791,797} do fx("click",f,-36,.37*sin(i*4)) end
    keys(1214,-29)
    bang(when("moment.bang"))
    keys(1303,-36)
    shuffle(1466,.25,341,3818,-30,-.21)
    fx("click",1517,-30)
    fx("paper",1522,-32)
    fx("latch",1529,-34)
    fx("knock",1610,-35)
    shuffle(1611,.38,133,873,-35,.4)
    fx("cloth",1733,-36)
    shuffle(1746,.053,1450,3720,-36,-.12)
    strike(1183,1747,-39,-.12,65)
    for _,f in ipairs{1770,1783} do
        shuffle(f-3,.19,160,1060,-38,.16)
        shuffle(f,.042,320,3400,-31,.16)
        strike(213,f,-33,.16,48)
    end
end
return mix
