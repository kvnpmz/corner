local a=require("house.audio")
local tau=2*math.pi
local mix={gain=.21}
function mix.levels(e)
    return {db=e.speaker=="M" and -17.3 or -17.04,pan=e.speaker=="G" and -.068 or .065,fade=.0015}
end
function mix.reflection(s,e,x)
    local y=a.filt(x,230,2770)
    s.add("atmosphere",y,{line=e.id,offset=1030,pan=-.32,db=-39.6,fade=.004})
    s.add("atmosphere",y,{line=e.id,offset=2054,pan=.4,db=-43,fade=.004})
end
function mix.design(s)
    local r=rng(8319)
    local function add(x,f,db,p,fade)
        s.add("foley",x,{frame=f,db=db,pan=p or 0,fade=fade or .001})
    end
    local function effect(name,f,db,duration,pan)
        s.fx(name,{at=f,seed=8318+f,db=db,seconds=duration,pan=pan or -.12})
    end
    local function shutter(f)
        effect("latch",f,-24,.097,.115)
        effect("click",f+3,-23,.075,.115)
        local t=a.clock(.218)
        add(a.air(r,#t,890,5700)*a.exp(-13*t)+.23*a.sin(tau*t*(721-853*t))*a.exp(-13*t),f+3,-36,.119)
    end
    local function wipe(f,d,sweep)
        local t=a.clock(d)
        local chamois=a.air(r,#t,1100,4550)
        local rub=a.sin(tau*(520*t+sweep*t*t)+.86*a.sin(215*t))
        add(chamois+.039*rub,f,-35.8,-.17,.064)
    end
    local function ring(f)
        local t=a.clock(.374)
        local motor=a.sin(tau*t*151)+.37*a.sin(tau*t*302)+.18*a.sin(tau*t*453)
        local buzz=a.tanh(motor*1.45)+a.air(r,#t,710,2040)*.18
        add(buzz,f,-29,-.099,.032)
        add(a.slice(buzz,0,11500),f+14,-31,-.099,.035)
    end
    local function strike(f,hz,level)
        local t=a.clock(.348)
        local brass=a.air(r,#t,870,7200)*a.exp(-200*t)
        for _,v in ipairs{{1,1,21},{1.91,.43,33},{2.47,.14,43},{.51,.34,25}} do
            brass=brass+v[2]*a.sin(hz*tau*t*v[1])*a.exp(-v[3]*t)
        end
        add(brass,f,level,-.046,.00055)
    end
    s.fx("room",{db=-52,seed=83})
    effect("traffic",0,-43.5,20.66,.27)
    effect("traffic",633,-49,32.89,-.23)
    effect("cloth",3,-39,.51,-.16)
    wipe(177,.57,318)
    wipe(203,.62,-213)
    shutter(205)
    effect("cloth",245,-41,.48)
    effect("paper",354,-36,.53,.17)
    s.radio("music/skyline_car.mp3",{at=396,start=19.26,["until"]=620,db=-22.8,heard="near",pan=.046,fade=.025,under=.37,["then"]={{468,"near",-26.7,6},{513,"near",-33,6},{565,"distant",-36,16}}})
    effect("cloth",625,-36,.49,.11)
    effect("click",639,-31,.074,.09)
    local blast=a.slice(a.raw("marv_pistol/sync.wav"),30*1600,46*1600)
    add(blast,"moment.bang",-21,.055,.001)
    s.add("atmosphere",a.filt(blast,145,2470),{frame=654,db=-34,pan=-.23,fade=.001})
    local earth=a.clock(.412)
    add(a.air(r,#earth,177,1224)*a.exp(-11*earth),652,-29,.22)
    strike(655,1942,-34)
    effect("paper",687,-31,.235,-.06)
    strike(690,1578,-26)
    effect("knock",690,-31,.11,-.044)
    strike(694,1327,-34.5)
    effect("cloth",863,-41,.44)
    wipe(1041,.386,124)
    wipe(1062,.46,-182)
    ring(1167)
    effect("cloth",1176,-39,.551)
    effect("cloth",1454,-44,.62)
    effect("cloth",1589,-36,.511)
    shutter(1613)
end
return mix
