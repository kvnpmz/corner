local u=require("upstairs")
local tau=math.pi*2
local mix={gain=.65}
function mix.levels(e)
    return {db=(e.id=="price" or e.id=="deal") and -16.6 or -17.05,pan=e.speaker=="G" and -.075 or .075,fade=.0015}
end
function mix.reflection(s,e,x)
    local tail=s.filt(x,200,2750)
    s.add("atmosphere",tail,{line=e.id,offset=790,pan=-.39,db=-36,fade=.003})
    s.add("atmosphere",tail,{line=e.id,offset=1617,pan=.33,db=-42,fade=.003})
end
--- The drum and belt speed up under the demonstration. The room above hears neither.
local function machine(s,r)
    local pulse=s.clock(2.13)
    local rumble=s.air(r,#pulse,81,498)*(.59+.41*s.sin(17*pulse))+.19*s.sin(tau*92*pulse)
    for j=0,14 do
        s.add("atmosphere",rumble,{frame=60*j,db=(j==9 and -34 or -42),fade=.12,pan=.12})
    end
    local first=879
    local n=(when("moment.ding")-first)/30
    local t=s.clock(n)
    local speed=s.interp(t,{0,.26,1.35,5.49,6.16,6.65,n},{.28,.28,1,1,.53,0,0})
    local g=s.interp(t,{0,.1,1.52,2.18,4.07,4.1,5.499,5.501,6.24,6.64,n},
        {.16,.16,.45,.96,1,0,0,.92,.57,.01,0})
    local phase=s.cumsum(speed)*tau*11.3/48000
    local b=s.sin(phase+.11*s.sin(t*10))
    local motor=s.sin(phase*9)+.39*s.sin(phase*18)+.25*s.sin(phase*32+.31*b)
    local low=s.air(r,#t,64,330)
    local fabric=s.air(r,#t,440,1330)
    local wash=(motor*.48+low*.5+fabric*.17)*(.7+.22*b)+.16*s.air(r,#t,100,680)*(b+.8)^2
    s.add("atmosphere",wash*g,{frame=first,pan=.124,db=-28,fade=.01})
end
local function pistol(s,r,lay)
    local boom=when("moment.bang")
    local shot=s.slice(s.raw("marv_pistol/sync.wav"),31*s.spf,54*s.spf)
    lay(shot,boom,-21,.036,.0005)
    local t=s.clock(.51)
    local blast=s.air(r,#t,62,285)*s.exp(-12*t)
    lay(blast,boom,-29,.13,.002)
    local grains=s.air(r,#t,1200,6200)*s.exp(-6.1*t)*(.55+.33*s.sin(t*148))
    lay(grains,boom+3,-35,-.07,.006)
end
local function rubber(s,r,lay)
    local t=s.clock(.32)
    local hz=s.interp(t,{0,.055,.17,.246,.29},{638,1056,1228,805,669})
    local p=tau*s.cumsum(hz*(1+.037*s.sin(112*t)))/s.rate
    local squeak=s.sin(p)+.42*s.sin(2*p)+.14*s.sin(3*p)+.24*s.air(r,#t,660,2560)
    local env=s.interp(t,{0,.028,.082,.11,.175,.28,.32},{0,.77,.49,.77,1,.18,0})
    lay(s.tanh(1.4*squeak)*env,"moment.ek",-28,.1,.003)
end
function mix.design(s)
    local r=rng(7717)
    local function lay(x,f,db,pan,fade)
        s.add("foley",x,{frame=f,db=db,pan=pan or 0,fade=fade or .002})
    end
    local function fx(name,f,db,n,pan)
        s.fx(name,{at=f,db=db,seconds=n,pan=pan or 0,seed=7790+f})
    end
    local function ring(f,hz,k,db)
        local t=s.clock(1.03)
        local a=s.sin(tau*hz*t)+.37*s.sin(tau*hz*2.64*t)+.26*s.sin(tau*hz*1.022*t)
        lay(s.exp(-k*t)*a,f,db,.14)
    end
    local function soft(f,hz,k,db)
        local t=s.clock(.42)
        local phase=tau*hz*(t+.004*(1-s.exp(-88*t)))
        lay((s.sin(phase)+.21*s.sin(2.3*phase)+s.air(r,#t,70,670)*.45)*s.exp(-k*t),f,db,-.1)
    end
    s.fx("room",{db=-51})
    fx("traffic",0,-48,19,-.31)
    s.radio("music/neon_drive.wav",{at=0,start=0,["until"]=879,db=-30.2,heard="near",pan=-.13,fade=.25,under=.49})
    machine(s,r)
    fx("cloth",33,-42,.39,-.12)
    fx("cloth",336,-37,.46,.12)
    fx("click",357,-39,.08,.15)
    fx("cloth",752,-41,.43,.08)
    fx("latch",899,-35,.16,.19)
    fx("cloth",938,-37,.25,.1)
    fx("latch",957,-31,.18,.12)
    pistol(s,r,lay)
    fx("click",1072,-36,.106,.08)
    ring(1080,869,5.18,-32)
    rubber(s,r,lay)
    fx("click",1156,-38,.106,.18)
    for i,h in ipairs{when("moment.thump"),when("moment.second")} do
        fx("cloth",h-6,-36,.19,-.15)
        fx("knock",h,-24,.19,-.08)
        soft(h,107-9*i,22,-28)
        ring(h+(i==1 and 7 or 9),1678,19,-38)
    end
    fx("latch",1221,-27,.25,-.15)
    fx("door",1229,-31,.24,-.155)
    for i=1,6 do
        local f=u.land(i)
        fx("cloth",f-6,-31,.37,.025*i-.14)
        soft(f,148-9*i,21,-32+i*.59)
    end
    fx("latch",1288,-32,.16,-.08)
    fx("traffic",1295,-47,8,.17)
end
return mix
