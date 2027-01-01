local a=require("house.audio")
local mix={gain=.13}
local tau=math.pi*2
function mix.levels(e)
    return {db=e.id=="shake" and -16.7 or -17.1,pan=e.speaker=="M" and -.057 or .054,fade=.0015}
end
function mix.process(e,x)
    local dry=a.speech(x)
    if e.id=="backup" then
        local air=a.filt(dry,220,5060)
        local u=a.interp(a.time(x),{1.997,2.263},{0,1})
        return (1-u)*(.69*dry+.41*air+.23*a.filt(air,1550,3950))+u*dry
    end
    if e.id=="olive" or e.id=="intact" then return .68*dry+.38*a.filt(dry,220,5010) end
    return dry
end
function mix.reflection(s,e,x)
    local wall=a.filt(x,204,3030)
    local booth=e.speaker=="G"
    s.add("atmosphere",wall,{line=e.id,offset=booth and 465 or 925,db=booth and -39 or -35.6,pan=.365,fade=.002})
    if not booth then s.add("atmosphere",wall,{line=e.id,offset=2013,db=-42,pan=-.31,fade=.003}) end
end
function mix.design(s)
    local r=rng(8409)
    local function fx(key,f,db,n,p)
        s.fx(key,{at=f,seconds=n,seed=8417+f,pan=p or 0,db=db})
    end
    local function spot(clip,f,db,pan,fade)
        s.add("foley",clip,{frame=f,db=db,pan=pan or 0,fade=fade or .001})
    end
    local function burst(f,n,low,high,db,fall)
        local t=a.clock(n)
        spot(a.air(r,#t,low,high)*a.exp(-fall*t),f,db,.06,.003)
    end
    local function ring(f,hz,n,fall,db)
        local t=a.clock(n)
        local tap=a.air(r,#t,520,6500)*.82*a.exp(-153*t)
        local note=a.sin(tau*hz*t)+.28*a.sin(hz*2.579*tau*t)
        spot(tap+note*a.exp(-fall*t),f,db,.13,.0008)
    end
    local function thump(f,n,hz,db)
        local t=a.clock(n)
        local y=a.air(r,#t,91,1063)*a.exp(-26*t)+a.sin(hz*tau*t-8*a.exp(-66*t))*a.exp(-16*t)
        spot(y,f,db,-.043)
    end
    s.fx("room",{db=-49,seed=8407})
    fx("traffic",0,-44,6.4,-.12)
    s.radio("music/skyline_car.mp3",{at=0,["until"]=202,start=19.26,db=-25.3,under=.43,heard="near",pan=-.086,fade=.014,["then"]={{64,"distant",-40,9},{137,"near",-30,7},{179,"distant",-41,14}}})
    burst(0,.114,1260,6650,-35,12)
    fx("cloth",14,-38,.61,-.21)
    fx("click",40,-34,.073)
    burst(135,.07,1000,5170,-38,15)
    fx("cloth",142,-40,.25)
    fx("latch",216,-34,.187,.09)
    local twang=a.clock(.44)
    local buzz=a.sin(226*tau*twang+4*a.sin(103*twang))+a.sin(547*tau*twang)*.23
    spot(buzz*a.exp(-11*twang),267,-33,.1)
    fx("cloth",345,-40,.34,.12)
    spot(buzz*a.exp(-14*twang),386,-37,-.04)
    fx("room",424,-43,2.3)
    fx("cloth",530,-36,.37)
    fx("latch",556,-30,.145,.14)
    fx("click",566,-35,.11,.14)
    thump(586,.27,93,-31)
    local gas=a.clock(.884)
    local env=a.interp(gas,{0,.084,.435,.651,.83},{.24,.97,.78,.17,.0})
    local bag=(a.air(r,#gas,148,5138)+a.air(r,#gas,208,791)*.86)*env
    spot(bag,586,-25.1,.02,.009)
    thump(605,.319,93,-26.8)
    fx("cloth",609,-33,.283)
    fx("click",677,-36,.091)
    fx("cloth",850,-42,.186)
    fx("traffic",937,-47,3.9,.23)
    burst(1084,.106,1230,4668,-38,9)
    fx("cloth",1160,-28,.71,-.172)
    fx("latch",1168,-26,.20,-.16)
    fx("click",1187,-26,.114,-.1)
    local blast=a.slice(a.raw("marv_pistol/sync.wav"),30*1600,48*1600)
    spot(blast,1199,-17.9,-.027,.0006)
    local hall=a.filt(blast,165,3730)
    s.add("atmosphere",hall,{frame=1200,offset=896,db=-27.6,pan=.43,fade=.003})
    s.add("atmosphere",hall,{frame=1203,offset=1074,db=-33,pan=-.40,fade=.003})
    ring(1208,1739,.424,18,-26.5)
    spot(buzz*a.exp(-8*twang),1211,-26,.072)
    burst(1223,.233,365,1325,-34,3)
    thump(1230,.31,117,-24.7)
    burst(1232,.21,372,6260,-34,14)
    thump(1244,.129,148,-35)
    local t=a.clock(.233)
    spot((a.sin(402*tau*t-18*a.exp(-98*t))+.21*a.sin(1370*tau*t))*a.exp(-37*t),1254,-25,.028)
    ring(1254,1196,.249,25,-34)
    fx("cloth",1381,-38,.352)
    fx("traffic",1485,-46,3.78,-.15)
    fx("cloth",1562,-38,.36)
    fx("click",1577,-30,.103,-.12)
    burst(1579,.092,925,4617,-37,13)
    s.radio("music/skyline_car.mp3",{at=1578,["until"]=1600,start=20.46,db=-25,heard="near",pan=-.069,fade=.036})
end
return mix
