local a=require("house.audio")
local mix={gain=.33}
local tau=math.pi*2
function mix.levels(e)
    return {db=-17.35,pan=e.speaker=="M" and -.055 or .055,fade=.0017}
end
function mix.reflection(s,e,x)
    if e.startSample>=1370*s.spf then return end
    local y=a.filt(x,222,3910)
    s.add("atmosphere",y,{line=e.id,offset=955,pan=-.37,db=-35,fade=.002})
    s.add("atmosphere",y,{line=e.id,offset=2063,pan=.43,db=-40,fade=.003})
end
function mix.design(s)
    local r=rng(8022)
    local function effect(name,f,db,len,pan)
        s.fx(name,{at=f,db=db,seconds=len,pan=pan or 0,seed=8025+f})
    end
    local function add(x,f,db,pan,fade)
        s.add("foley",x,{frame=f,db=db,pan=pan or 0,fade=fade or .001})
    end
    local function clink(f,hz,fall,db,pan)
        local t=s.clock(.38)
        local clang=s.sin(t*tau*hz)+.34*s.sin(t*tau*2.855*hz)+.156*s.sin(t*tau*3.76*hz)
        add(clang*s.exp(-fall*t)+s.air(r,#t,1020,8312)*s.exp(-211*t),f,db,pan)
    end
    local function spring(f,time,pan)
        local t=s.clock(time)
        local h=s.sin(tau*(56*t+63*t*t/time))
        local swish=s.air(r,#t,228,2780)*(.81+.21*h)
        add(swish+.057*h,f,-34,pan,.041)
        local endframe=f+math.floor(30*time)
        effect("latch",endframe,-30,.168,pan)
        clink(endframe,408,44,-35,pan)
    end
    effect("room",0,-46,1370/30)
    effect("cloth",20,-39,.57,-.14)
    effect("cloth",55,-41,.34,-.14)
    effect("knock",147,-36,.145,-.12)
    for i=145,205,30 do
        effect("click",i,i==175 and -31 or -40,.107,0)
    end
    effect("cloth",242,-41,.35,.14)
    effect("paper",401,-42,.37,.09)
    effect("paper",492,-37,.47,.1)
    effect("knock",526,-38,.105,.06)
    effect("paper",545,-39,.204,.07)
    effect("cloth",585,-40,.374,.15)
    effect("cloth",651,-39,.357,-.078)
    effect("knock",855,-38,.142,-.09)
    effect("cloth",1002,-38,.49,-.17)
    effect("latch",1020,-30,.18,-.17)
    local shot=when("moment.bang")
    local gun=s.slice(s.raw("marv_pistol/sync.wav"),30*1600,53*1600)
    add(gun,shot-1,-21.6,-.03,.002)
    clink(shot+1,791,21,-29,.08)
    effect("paper",shot+3,-34,.29,.106)
    spring(shot+5,.403,.075)
    clink(shot+21,1282,8,-30,.072)
    effect("cloth",1291,-38,.62,-.11)
    effect("click",1311,-38,.133,-.095)
    effect("traffic",1370,-47,217/30,.15)
    effect("door",1370,-32,.283,-.12)
    s.radio("music/neon_drive.wav",{at=1370,start=0,heard="near",db=-27,under=.43,fade=.023})
    effect("click",1546,-34,.132,-.265)
    spring(1548,.409,-.25)
end
return mix
