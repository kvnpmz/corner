local a=require("house.audio")
local tau=2*math.pi
local mix={gain=.4}
function mix.levels(e)
    return {db=e.id=="dot" and -16.5 or -17.1,pan=e.speaker=="G" and -.056 or .056,fade=.0016}
end
function mix.reflection(s,e,x)
    local y=a.filt(x,181,2911)
    s.add("atmosphere",y,{line=e.id,offset=551,pan=.33,db=-35.5,fade=.003})
    s.add("atmosphere",y,{line=e.id,offset=1378,pan=-.46,db=-41,fade=.003})
end
function mix.design(s)
    local r=rng(6603)
    local function lay(x,f,level,pan,fade)
        s.add("foley",x,{frame=f,db=level,pan=pan or 0,fade=fade or .001})
    end
    local function effect(name,f,db,seconds,pan,seed)
        s.fx(name,{at=f,db=db,seconds=seconds,pan=pan or 0,seed=seed or 6610+f})
    end
    local function strike(f,hz,fall,db)
        local t=a.clock(.29)
        local x=a.air(r,#t,600,4700)*a.exp(-210*t)
        x=x+(.68*a.sin(tau*hz*t)+.27*a.sin(tau*hz*2.647*t))*a.exp(-fall*t)
        lay(x,f,db,.07)
    end
    local function slam(f)
        effect("latch",f,-29,.18,.12,6617)
        effect("door",f+1,-27,.29,.11,6627)
    end
    local function horn(f,n)
        local t=a.clock(n/30)
        local y=a.air(r,#t,470,3200)*.053
        for _,hz in ipairs{385,479} do
            local p=t*tau*hz+.31*a.sin(t*79)+.21*a.exp(-100*t)
            y=y+a.sin(p)+.47*a.sin(p*2)+.34*a.sin(p*3)+.11*a.sin(6*p)
        end
        lay(a.tanh(y*1.09),f,-21.9,-.09,.009)
    end
    effect("room",0,-49,1184/30)
    effect("traffic",15,-47,8,-.43)
    effect("paper",88,-40,.28,-.19,6674)
    effect("paper",187,-41,.35,-.13,6781)
    effect("paper",222,-36,.32,-.21,6856)
    effect("cloth",259,-39,.44,.16,6914)
    lay(s.shoe(r,"M",114),316,-33,.12)
    effect("cloth",328,-40,.37,.25,6983)
    slam(342)
    for _,f in ipairs{376,385} do
        effect("knock",f,-30,.121,.07,6619)
        strike(f,932,32,-34)
    end
    effect("latch",421,-30,.18,.14,7076)
    effect("cloth",424,-38,.24,.16,7079)
    effect("knock",433,-36,.16,.15,7088)
    effect("cloth",598,-41,.43,-.09,7222)
    effect("cloth",705,-39,.33,.06,7329)
    local t=a.clock(18/30)
    lay(a.sin(1032*tau*t)+.22*a.sin(2064*tau*t),"moment.beep",-22,.075,.007)
    lay(s.shoe(r,"M",114),739,-33,.14)
    effect("knock",775,-35,.14,-.17,5516)
    effect("cloth",782,-36,.69,-.15,7387)
    effect("click",811,-38,.1,nil,7416)
    effect("cloth",819,-39,.43,-.1,7589)
    effect("latch",834,-37,.21,nil,7604)
    strike(848,688,47,-37)
    effect("cloth",909,-39,.46,-.11,7679)
    lay(s.shoe(r,"G",131),926,-37,-.1)
    s.radio("music/skyline_car.mp3",{at=1184,start=19.26,["until"]=1338,db=-26,heard="near",pan=-.04,fade=.006,under=.24})
    local blast=a.slice(a.raw("marv_pistol/sync.wav"),30*1600,46*1600)
    lay(blast,1213,-22,.06,.001)
    strike(1214,1842,16,-28)
    effect("latch",1230,-30,.2,.1,7936)
    strike(1231,301,28,-32)
    effect("cloth",1242,-37,.28,.11,7948)
    effect("latch",1294,-30,.128,.12,6617)
    effect("door",1295,-28,.117,.11,6627)
    horn(1303,5)
    horn(1312,26)
    effect("room",1338,-51,462/30,nil,8044)
    effect("cloth",1344,-42,.42,-.12,8050)
    effect("cloth",1403,-36,.62,.07,8102)
    effect("cloth",1519,-37,.48,.07)
    local ring=a.clock(.42)
    local glass=a.air(r,#ring,930,8050)*.72*a.exp(-278*ring)
    local modes={{598,33,.37},{711,24,.39},{1396,43,.31},{1977,22,.6},{2134,19,.46},{3239,44,.35},{4883,61,.31},{6112,130,.19}}
    for _,mode in ipairs(modes) do
        glass=glass+mode[3]*a.sin(tau*mode[1]*ring)*a.exp(-mode[2]*ring)
    end
    lay(glass,"moment.cheers",-29,.01,.0003)
    lay(a.slice(glass,0,9800),when("moment.cheers")+1,-36,-.09)
    effect("paper",1618,-36,.47,.1,8161)
    effect("paper",1645,-33,.38,-.12,8191)
    effect("cloth",1678,-39,.29,.12,8234)
    effect("click",1706,-26,.12,.04,6623)
    strike(1706,1977,107,-32)
    effect("paper",1738,-38,.23,nil,8305)
    local q=a.clock(.236)
    lay(a.air(r,#q,1900,5300)*(.36+.33*a.sin(61*q)),1739,-37,0,.025)
end
return mix
