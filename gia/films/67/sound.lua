local a=require("house.audio")
local mix={gain=.32}
local tau=math.pi*2
function mix.levels(e)
    return {pan=e.speaker=="M" and .053 or -.055,db=e.speaker=="M" and -17.2 or -17,fade=.0018}
end
function mix.reflection(s,e,x)
    local air=a.filt(x,240,3590)
    s.add("atmosphere",air,{line=e.id,db=-37,offset=622,pan=.3,fade=.005})
    s.add("atmosphere",air,{line=e.id,db=-42,offset=1427,pan=-.4,fade=.005})
end
function mix.design(s)
    local r=rng(6701)
    local function lay(x,f,db,pan,fade)
        s.add("foley",x,{frame=f,db=db,pan=pan or 0,fade=fade or .002})
    end
    local function effect(name,f,secs,db,pan)
        s.fx(name,{at=f,seconds=secs,db=db,seed=7260+f,pan=pan or 0})
    end
    local function message(f)
        local t=a.clock(.525)
        local q=a.sin(tau*756*t)+.24*a.sin(tau*1526*t)+.16*a.sin(tau*2049*t)
        local bell=q*a.exp(-11*t)+.3*a.sin(tau*1121*t)*a.exp(-7*t)
        lay(bell,f,-26,-.114,.004)
        lay(a.filt(bell,300,2200),f+2,-39,.24,.005)
    end
    local function shoes(start,finish,period,vol,pan,freq)
        for f=start,finish,period do
            lay(s.shoe(r,"G",freq),math.floor(f+.5),vol,pan)
        end
    end
    effect("room",0,1690/30,-48)
    effect("traffic",4,12,-49,-.45)
    effect("cloth",189,.41,-38,-.081)
    effect("cloth",388,.44,-39,.092)
    effect("click",424,.11,-31,.13)
    effect("click",504,.07,-36,.1)
    message(513)
    s.radio("music/skyline_car.mp3",{at=577,["until"]=1061,db=-28,under=.48,start=19.26,heard="full",pan=.005,fade=.022})
    shoes(583,751,14.3,-34,-.268,115)
    shoes(590,750,15.1,-35,.216,133)
    shoes(601,750,13.5,-39,.034,142)
    shoes(753,811,13,-30,.065,132)
    shoes(756,811,13,-34,-.19,118)
    effect("room",857,2.24,-43,.14)
    effect("cloth",863,.638,-42,.112)
    effect("traffic",927,4.45,-39,-.28)
    shoes(928,1051,13.88,-32,.021,106)
    shoes(932,1051,14.9,-38,.173,130)
    shoes(941,1051,15.16,-39,-.162,136)
    effect("room",1061,2.185,-42,.22)
    message(1252)
    effect("cloth",1381,.578,-40,-.07)
    for _,foot in ipairs(s.contacts({"G"})) do
        if foot.frame>=1486 and foot.frame<1570 then
            local x=s.shoe(r,"G",127)
            local db=-29-.097*(foot.frame-1486)
            lay(x,math.floor(foot.frame+.5),db,foot.side=="L" and -.17 or .17)
            lay(a.filt(x,167,2465),math.floor(foot.frame+3.5),db-8,.24)
        end
    end
    effect("cloth",1492,.41,-39,-.07)
    effect("click",1642,.084,-30,.073)
    local t=a.clock(28/30)
    local air=a.air(r,#t,208,2821)*(.76+.24*a.cos(t*82))
    lay(air,1642,-34,0,.049)
    for f=1645,1669,4 do effect("click",f,.06,-38,.14) end
    effect("latch",1670,.146,-27,.06)
    effect("door",1671,.27,-31,-.13)
    effect("knock",1677,.114,-37,.09)
end
return mix
