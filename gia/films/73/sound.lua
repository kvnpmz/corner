local a=require("house.audio")
local tau=math.pi*2
local mix={gain=.325}
local seat={G=-.068,M=.072,R=-.015}
function mix.levels(e)
    local levels={keyhole=-16.58,price=-16.92,around=-17.47,bald=-17.39,staring=-16.98}
    return {db=levels[e.id] or -17.18,pan=seat[e.speaker],fade=.0014}
end
function mix.reflection(s,e,x)
    local y=a.filt(x,216,3220)
    s.add("atmosphere",y,{line=e.id,offset=654,pan=-.29,db=-36.7,fade=.004})
    s.add("atmosphere",y,{line=e.id,offset=1650,pan=.42,db=-41.4,fade=.003})
end
function mix.design(s)
    local r=rng(73021)
    local function put(x,f,db,pan,fade)
        s.add("foley",x,{frame=f,pan=pan or 0,db=db,fade=fade or .002})
    end
    local function tap(f,hz,db,decay,pan)
        local t=a.clock(.21)
        local y=a.air(r,#t,880,5600)*a.exp(-125*t)
        local v=a.sin(t*tau*hz)+.39*a.sin(tau*2.73*hz*t)+.2*a.sin(tau*3.62*hz*t)
        put(y*1.42+v*a.exp(-decay*1.5*t),f,db,pan,.0009)
    end
    local function brush(f,dur,db,pan,high)
        local t=a.clock(dur)
        local y=a.air(r,#t,182,high or 2100)
        put(y*(.6+.4*a.sin(tau/dur*t*.7))*(1+.26*a.sin(t*47)),f,db,pan,.043)
    end
    local function drawer(f,dur,level,rev)
        local t=a.clock(dur)
        local u=rev and 1-t/dur or t/dur
        local grain=a.air(r,#t,67,942)
        local rails=a.sin(tau*(176*t+7*a.sin(2.24*u))+.45*a.sin(53*t))
        local x=(.39*rails+.48*grain)*(.32+.68*a.sin(math.pi*u))
        put(x,f,level,.085,.039)
    end
    s.fx("room",{db=-52,seed=7344})
    s.fx("traffic",{at=5,seconds=7.5,db=-51,pan=-.28,seed=7302})
    s.fx("traffic",{at=231,seconds=1.4,db=-44,pan=.18,seed=7313})
    s.fx("traffic",{at=596,seconds=6,db=-51,pan=-.19,seed=7316})
    s.fx("traffic",{at=1191,seconds=12.9,db=-50,pan=-.13,seed=7326})
    s.radio("music/skyline_car.mp3",{at=231,["until"]=273,start=19.26,db=-32,under=.48,heard="muffled",fade=.062,pan=.1})
    brush(21,.21,-48,-.14)
    brush(113,.37,-42,.17)
    brush(210,.24,-46,-.23)
    tap(273,472,-34,47,-.12)
    brush(274,.94,-38,-.11,1510)
    for i,f in ipairs{275,280,284,288,293,300} do tap(f,395+13*i,-45+i*.54,66,-.06) end
    tap(302,272,-31,42,0)
    brush(441,.49,-37,-.17)
    tap(459,303,-30,36,.025)
    drawer(471,22/30,-36,false)
    tap(493,117,-27,25,.06)
    tap(494,225,-36,50,-.03)
    s.fx("latch",{at=493,seconds=.16,db=-36,seed=7377})

    brush(657,.43,-41,.11)
    brush(896,.38,-42,-.08)
    for j,f in ipairs{999,1018,1035} do
        tap(f,211+76*j,-31.6,38,-.16+.08*j)
        s.fx("paper",{at=f,seconds=.186,db=-38,seed=182+j,pan=.12*j-.17})
    end
    brush(1206,.32,-41,-.22)
    s.fx("latch",{at=1322,seconds=.15,db=-36,seed=7340})
    drawer(1324,19/30,-36,true)
    tap(1343,154,-31,40,.06)
    brush(1342,.69,-35,-.13)
    tap(1352,378,-35,39,-.15)
    tap(1428,249,-29.7,36,.09)
    tap(1430,335,-37,49,.12)
    tap(1581,474,-32,65,-.03)
    tap(1589,762,-37,68,-.03)
end
return mix
