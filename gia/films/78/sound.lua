local a=require("house.audio")
local mix={gain=.1}
local tau=2*pi
function mix.levels(e)
    local db=(e.id=="did" or e.id=="cap") and -16.8 or -17.18
    return {db=db,pan=e.speaker=="G" and .071 or -.071,fade=.0016}
end
function mix.reflection(s,e,x)
    local bounce=a.filt(x,213,2824)
    s.add("atmosphere",bounce,{line=e.id,offset=1097,pan=.47,db=-37.7,fade=.002})
    s.add("atmosphere",bounce,{line=e.id,offset=2780,pan=-.4,db=-42.5,fade=.002})
end
function mix.design(s)
    local r=rng(782)
    local function put(stem,x,f,db,pan,fade)
        s.add(stem,x,{frame=f,db=db,pan=pan or 0,fade=fade or .003})
    end
    local function fx(name,f,db,seconds,pan)
        s.fx(name,{at=f,seconds=seconds,db=db,pan=pan or 0,seed=7841+f})
    end
    local function hit(f,hz,damp,level,pan)
        local t=a.clock(.49)
        local y=a.sin(tau*hz*t)+.57*a.sin(tau*hz*2.41*t)+.24*a.sin(tau*hz*4.77*t)
        put("foley",y*a.exp(-damp*t)+.2*a.air(r,#t,242,5381)*a.exp(-150*t),f,level,pan,.0012)
    end
    local function air(f,sec,level,pan)
        local t=a.clock(sec)
        local y=a.air(r,#t,110,830)*(.68+.29*a.sin(t*2.83)+.08*a.sin(t*7.301))
        put("atmosphere",y,f,level,pan,.35)
    end
    local function idle(f,sec,db)
        local t=a.clock(sec)
        local p=tau*27*t+.07*a.sin(t*17)
        local y=.77*a.sin(p*2)+.48*a.sin(p*4)+.229*a.sin(7*p)+.151*a.sin(p*8)+.086*a.sin(p*13)
        put("atmosphere",(y+.35*a.air(r,#t,64,360))*(.66+.28*a.sin(p*.41)+.07*a.sin(p*.103)),f,db,.082,.135)
    end
    local function horn(f,sec,level)
        local t=a.clock(sec)
        local y=a.air(r,#t,80,2499)*.084
        for _,hz in ipairs{148,222,277,333,439} do
            local b=tau*hz*t+.38*a.sin(t*17)+2.26*a.exp(-22*t)
            y=y+a.sin(b)+.59*a.sin(2*b)+.42*a.sin(4*b)+.24*a.sin(5*b)
        end
        local x=a.tanh(y*.459)*(.993-.46*a.exp(-7*t))
        put("atmosphere",x,f,level,.12,.052)
        put("atmosphere",a.filt(x,128,897),f+5,level-8,-.36,.071)
        put("atmosphere",a.filt(x,64,655),f+10,level-14,.4,.085)
    end
    local function bell(f,db,pan)
        local t=a.clock(.88)
        local y=a.sin(468*tau*t)+.44*a.sin(tau*713*t)+.49*a.sin(1162*tau*t)+.22*a.sin(1731*tau*t)
        put("atmosphere",y*a.exp(-4.8*t),f,db,pan,.002)
    end
    fx("room",0,-51,1608/30)
    for i=0,5 do air(i*270,math.min(9.9,(1608-i*270)/30),-46.3,(i%2-.5)*.77) end
    idle(0,15.6,-44)
    idle(450,6.343,-36)
    idle(629,10.148,-39.9)
    idle(953,5.042,-34.3)
    idle(1103,16.75,-43.3)
    horn(4,1.08,-34.8)
    bell(8,-37,-.414)
    bell(33,-38.5,-.415)
    bell(58,-41.6,-.416)
    s.radio("music/neon_drive.wav",{at=85,["until"]=461,start=0,db=-27,under=.42,fade=.07,heard="near",pan=-.16})
    fx("cloth",138,-41,.29,.21)
    fx("cloth",303,-37,.46,.17)
    fx("cloth",371,-40,.43,.17)
    fx("cloth",438,-40,.45,-.07)
    horn(463,.69,-31)
    local t=a.clock(1.41)
    put("foley",a.air(r,#t,542,3850)*a.exp(-1.97*t),479,-38,-.22,.041)
    hit(527,253,13,-39,.25)
    for _,f in ipairs{533,574,613,650,689,725,758,789,818,845,869,889,907} do
        local u=a.clock(.255)
        local y=a.sin(tau*(81*u+1.92*a.exp(-64*u)))*a.exp(-19*u)
        put("foley",y,f,f>850 and -31.2 or -39,.048,.003)
        put("foley",y,f+5,f>850 and -35 or -41,-.023,.003)
    end
    for _,f in ipairs{697,758,873,892,1005,1155,1322,1410} do fx("cloth",f,-38.8,.396,-.19) end
    fx("click",645,-39,.071,.13)
    fx("latch",911,-31.5,.132,-.19)
    hit(915,1452,24,-39,-.17)
    local blast=a.slice(a.raw("marv_pistol/sync.wav"),30*1600,47*1600)
    local bang=when("moment.bang")
    put("foley",blast,bang,-21,-.167,.0006)
    local tail=a.filt(blast,118,2066)
    for i,f in ipairs{3,6,11,17,23} do
        put("atmosphere",tail,bang+f,-27.6-i*2.95,(i%2-.5)*.94,.003)
    end
    fx("latch",947,-29,.168,.1)
    hit(955,143,13,-31,.19)
    fx("door",956,-29,.26,-.14)
    t=a.clock(1.52)
    put("foley",a.air(r,#t,450,4471)*a.exp(-1.74*t),961,-31,.12,.058)
    put("foley",a.air(r,#t,178,1426)*a.exp(-2.32*t),964,-32,-.36,.021)
    hit(968,102,8,-29,0)
    t=a.clock(2.89)
    local strain=tau*(53*t+8*t*t)+.18*a.sin(56*t)
    local torque=a.sin(strain)+.53*a.sin(strain*2)+.28*a.sin(strain*4)+.07*a.sin(strain*7.17)
    put("foley",torque*(1+.11*a.sin(t*59)),969,-30.6,.023,.101)
    hit(984,202,9,-32,.25)
    hit(1013,176,13,-33,.15)
    t=a.clock(1.12)
    local w=t*tau*472+44*a.sin(t*3.67)+.68*a.sin(t*142)
    local brake=a.tanh(a.sin(w)+.48*a.sin(w*2.02)+.29*a.sin(w*4.77)+.51*a.air(r,#t,230,1789))
    put("foley",brake,1024,-33,-.125,.079)
    hit(1056,116,13,-28.5,.077)
    fx("latch",1056,-29,.19,.07)
    t=a.clock(.45)
    put("foley",a.air(r,#t,532,3905)*a.exp(-6*t),1058,-32.1,-.21,.006)
    t=a.clock(.23)
    local q=tau*(315*t+2510*t*t-4900*t*t*t)
    put("foley",(a.sin(q)+.32*a.sin(q*2))*a.exp(-14*t),1083,-27,.039,.004)
    fx("click",1090,-38,.08,.073)
    s.radio("music/neon_drive.wav",{at=1254,["until"]=1536,start=6.24,db=-29,under=.41,fade=.057,heard="near",pan=-.11})
    horn(1546,.81,-28.5)
    bell(1540,-32,-.25)
    bell(1567,-30,-.25)
    bell(1594,-32,-.25)
end
return mix
