--- A quiet corridor where every small thing is loud, 1 cheap speaker, and a radio that thinks better of it.
local a = require("house.audio")
local b = require("blocking")
local T = 2*math.pi
local mix = {gain=.5}

local screen = {put=true,hi=true}

--- The voice of the keypad. Narrow, a little boxy and still easy to follow.
local function speaker(x)
    local y = a.filt(x,330,4300)
    return y+.55*a.filt(y,1300,3200)
end

--- The same gentle ceiling for everybody, and a small speaker for this morning's Marv.
function mix.process(e,x)
    local y = a.speech(x)
    if screen[e.id] then y = speaker(y) end
    local limit = 4.7*a.std(y)
    local peak = a.peak(a.abs(y),509)
    return y*a.gaussian(a.minimum(1,limit/a.maximum(peak,.00001)),67)
end

function mix.levels(e)
    local pan = e.speaker=="G" and .055 or screen[e.id] and .12 or -.055
    return {db=screen[e.id] and -17.0 or -17.4,pan=pan,fade=.0018}
end

--- Hard walls and a long floor. This morning's Marv says thank you as well, from the wall.
function mix.reflection(s,e,x)
    local wall = a.filt(x,170,2500)
    for _,v in ipairs{{1390,.34,-37},{2710,-.38,-41},{4630,.22,-46}} do
        s.add("atmosphere",wall,{line=e.id,offset=v[1],pan=v[2],db=v[3]-(screen[e.id] and 4 or 0),fade=.004})
    end
    if e.id=="thanks" then
        local other = speaker(a.resample(x,104,100))
        s.add("foley",other,{line="thanks",offset=1500,pan=.52,db=-21.5,fade=.004})
    end
end

function mix.design(s)
    local random = rng(5959)
    local function at(name,add) return when(name)+(add or 0) end
    local function put(x,f,db,pan,fade) s.add("foley",x,{frame=f,db=db,pan=pan or 0,fade=fade or .0015}) end
    local function cloth(f,db,seconds,pan) s.fx("cloth",{at=f,db=db,seconds=seconds or .3,pan=pan or 0}) end

    --- Struck metal. Each partial is pitch, share and how fast it dies.
    local function metal(rows,seconds,air)
        local t = a.clock(seconds)
        local x = (air or .2)*a.air(random,#t,900,7200)*a.exp(-150*t)
        for i,r in ipairs(rows) do x = x+r[2]*a.sin(T*r[1]*t+.7*i)*a.exp(-r[3]*t) end
        return x*(1-a.exp(-2600*t))
    end
    local function jingle(f,db,pan,size)
        local k = size or 1
        put(metal({{2130*k,1,26},{3480*k,.7,31},{5210*k,.45,38},{7350*k,.2,55}},.32,.3),f,db,pan)
    end
    local function beep(f,hz,db,seconds)
        local t = a.clock(seconds or .115)
        local x = a.sin(T*hz*t)+.32*a.sin(T*2*hz*t)+.12*a.sin(T*3*hz*t)
        put(x,f,db,.12,.007)
    end
    local function wood(rows,seconds,low,high)
        local t = a.clock(seconds)
        local x = .8*a.air(random,#t,low,high)*a.exp(-95*t)
        for i,r in ipairs(rows) do x = x+r[2]*a.sin(T*r[1]*t+.5*i)*a.exp(-r[3]*t) end
        return x
    end
    --- Let a heavy sound come back off the far end of the corridor.
    local function hall(x,f,db,pan)
        for _,v in ipairs{{3,2400,-9,.35},{7,1700,-13,-.4},{12,1200,-17,.3},{19,900,-22,-.2}} do
            s.add("atmosphere",a.filt(x,120,v[2]),{frame=f+v[1],db=db+v[3],pan=(pan or 0)+v[4]*.8,fade=.012})
        end
    end

    -- the corridor at night, then the street
    local out = at("shot.leaves.start")
    s.fx("room",{at=0,["until"]=out,db=-49,seed=5901})
    do
        local x = a.air(random,out*1600,96,210)
        s.add("atmosphere",x,{frame=0,db=-53,pan=-.2,fade=.05})
    end
    s.fx("traffic",{at=out,db=-43,seed=5904})
    do
        local x = a.air(random,s.samples-out*1600,180,900)
        s.add("atmosphere",x,{frame=out,db=-50,pan=.1,fade=.06})
    end

    -- 1. The detective
    cloth(1,-40,.35,-.1)
    cloth(27,-38,.3,.05)
    put(metal({{1650,1,60},{2700,.5,80}},.09,.6),47,-39,.15)
    cloth(at("line.hook.start",60),-40,.3,-.05)
    cloth(at("line.me.end",-8),-35,.45,.1)
    beep(at("shot.rule.start"),311,-36,.10)
    beep(at("shot.rule.start",4),233,-36,.16)

    -- the key
    local key = at("line.insult.end")
    cloth(key+1,-35,.35,-.1)
    jingle(key+6,-33,-.12)
    jingle(key+15,-30,-.12,1.06)
    cloth(at("moment.take",-9),-37,.3,.05)
    jingle(at("moment.take"),-31,.1,.97)
    cloth(at("moment.take",3),-36,.28,-.1)
    local drop = at("moment.drop")
    do
        local t = a.clock(.17)
        put(a.air(random,#t,1500,6400)*(.6+.4*a.sin(T*61*t))*a.exp(-9*t),drop,-31,.05,.006)
        jingle(drop+1,-35,.05,1.1)
        local clang = metal({{171,1,4.6},{268,.8,5.4},{417,.75,7},{655,.5,10},{1015,.35,15},{1510,.2,22}},1.25,.5)
        local far = a.filt(clang,90,2300)
        for i,v in ipairs{{0,0},{6,-8},{10,-14},{13,-20}} do put(far,at("moment.clunk",v[1]),-23.5+v[2],.05,.002) end
        hall(far,at("moment.clunk"),-26)
    end

    -- the pistol
    local bang = at("moment.bang")
    s.fx("latch",{at=bang-12,db=-33,pan=-.1,seconds=.12})
    cloth(bang-10,-34,.3,-.05)
    s.fx("click",{at=bang-7,db=-38,pan=-.05})
    local shot = a.slice(a.raw("marv_pistol/sync.wav"),30*1600,48*1600)
    s.add("foley",shot,{frame=bang-1,db=-22.6,pan=-.03,fade=.003})
    hall(shot,bang,-24)
    put(metal({{880,1,24},{1390,.8,30},{2210,.5,42}},.30,.3),bang+1,-29,.2)
    local land = at("moment.land")
    for i,v in ipairs{{0,-29},{6,-34},{10,-38}} do
        put(metal({{3150,1,17},{4890,.6,22},{6840,.4,30}},.42,.15),land+v[1],v[2],.04)
    end
    do
        local t = a.clock(.36)
        local fast = a.sin(T*a.cumsum(a.interp(t,{0,.36},{17,54}))/a.rate)
        put(a.sin(T*4120*t)*a.maximum(0,fast)^3*a.exp(-7*t),land+12,-41,.04,.004)
    end

    -- this morning, through a cheap speaker
    local lit,dark = at("moment.lit"),at("line.thanks.end",3)
    beep(lit,660,-31,.07)
    beep(lit+3,988,-31,.10)
    do
        local x = a.air(random,(dark-lit)*1600,420,3400)
        s.add("atmosphere",x,{frame=lit,db=-47,pan=.12,fade=.02})
        for _,v in ipairs{{9,3100},{13,3420},{44,2900},{47,3250},{50,3080},{101,3350},{105,2980},{138,3200}} do
            if lit+v[1]<dark-5 then
                local t = a.clock(.085)
                local sing = a.sin(T*(v[2]*t+2600*t^2+4.5*a.sin(T*31*t)/T))*a.sin(math.pi*t/.085)^1.5
                s.add("atmosphere",sing,{frame=lit+v[1],db=-42,pan=.16,fade=.004})
            end
        end
    end
    cloth(at("line.put.end",2),-34,.32,-.08)
    s.fx("latch",{at=at("line.put.end",9),db=-37,pan=-.08,seconds=.12})
    cloth(at("shot.good.start"),-36,.3,.1)
    cloth(at("line.good.start",12),-38,.3,.1)
    beep(dark,494,-34,.05)
    beep(dark+2,330,-35,.08)

    -- 2. The handover
    local give = at("line.become.start")
    cloth(give-4,-37,.35,-.1)
    s.fx("latch",{at=give+20,db=-32,seconds=.12,pan=.05})
    cloth(give+30,-36,.35,.1)
    local shut = at("moment.shut")
    s.fx("latch",{at=shut-25,db=-37,pan=.25,seconds=.12})
    do
        local t = a.clock(.68)
        local p = T*a.cumsum(a.interp(t,{0,.32,.68},{205,248,190}))/a.rate
        put((a.sin(p)+.5*a.sin(2*p+.4)+.3*a.sin(3*p))*(.6+.4*a.sin(T*23*t))*a.sin(math.pi*t/.68)^1.3,shut-21,-43,.25,.01)
    end
    s.fx("door",{at=shut,db=-25,pan=.22})
    s.fx("latch",{at=shut+2,db=-30,pan=.22,seconds=.14})

    -- 3. 2 hours later
    -- The big clock turns over.
    do
        local flap = wood({{172,1,22},{388,.8,34},{790,.45,52},{1560,.2,80}},.26,240,2300)
        put(flap,at("shot.wait.start"),-27,-.2)
        put(flap,at("shot.wait.start",3),-32,-.2)
        hall(flap,at("shot.wait.start"),-31,-.1)
    end
    local mop = at("moment.mop")
    do
        -- A wooden handle knocks the shelf, goes over and rattles itself still on the floor.
        for i,v in ipairs{{0,-23,1.18},{5,-23.5,.84},{8.3,-28,.90},{10.4,-32,.95},{11.8,-35.5,.99},{12.8,-39,1.03}} do
            local k = v[3]
            local clack = wood({{305*k,1,46},{735*k,.75,62},{1390*k,.45,85},{2240*k,.25,120}},.16,320,3400)
            s.add("foley",a.filt(clack,120,2900),{offset=math.floor((mop+v[1])*1600+.5),db=v[2],pan=.26,fade=.0015})
        end
        put(a.filt(metal({{241,1,30},{517,.6,38},{883,.35,48}},.3,.5),120,1800),mop+5,-33,.28)
    end
    s.fx("latch",{at=at("moment.out",-2),db=-29,pan=.24,seconds=.15})
    do
        local t = a.clock(.40)
        local p = T*a.cumsum(a.interp(t,{0,.4},{182,262}))/a.rate
        put((a.sin(p)+.4*a.sin(2*p+.4)+.15*a.sin(3*p))*(.86+.14*a.sin(T*9*t))*a.sin(math.pi*t/.40)^1.2,at("moment.out"),-41,.24,.01)
    end
    local tap = at("moment.tap")
    cloth(tap-9,-37,.25,.05)
    s.fx("knock",{at=tap,db=-27,pan=.12,seconds=.1,seed=5921})
    s.fx("knock",{at=tap+4,db=-29,pan=.12,seconds=.1,seed=5922})
    s.fx("paper",{at=tap+1,db=-39,pan=.12,seconds=.18})

    -- the code goes up, and the new one comes down
    local notes = {523.25,587.33,659.26,698.46}
    local one,four = at("moment.one"),at("moment.four")
    for i=1,4 do
        beep(one+(i-1)*b.STEP,notes[i],-25.5)
        beep(four+(i-1)*b.STEP,notes[5-i],-30)
        s.fx("click",{at=one+(i-1)*b.STEP,db=-36,pan=.1})
        s.fx("click",{at=four+(i-1)*b.STEP,db=-39,pan=.1})
    end
    for i,hz in ipairs{784,1046.5,1318.5} do beep(one+4*b.STEP-3+(i-1)*2,hz,-27.5,i==3 and .26 or .10) end
    beep(four+4*b.STEP+3,261.6,-33,.22)

    -- the vault
    local bolt = at("moment.bolt")
    for i=0,4 do put(metal({{740,1,60},{1220,.6,75}},.09,.6),bolt-6+3*i,-36+.6*i,-.2) end
    do
        local t = a.clock(.34)
        local p = T*a.cumsum(a.interp(t,{0,.34},{92,44}))/a.rate
        local thud = a.sin(p)*a.exp(-13*t)+.35*a.air(random,#t,90,900)*a.exp(-30*t)
        local lock = metal({{147,1,13},{236,.8,16},{381,.6,22},{602,.4,30}},.5,.4)
        put(thud,bolt+6,-28,-.2)
        put(lock,bolt+6,-31,-.2)
        local swing = a.clock(1.05)
        put(a.air(random,#swing,55,190)*a.sin(math.pi*swing/1.05)^1.2,bolt+8,-33,-.22,.02)
        local close = a.clock(.45)
        local shutting = at("line.imgood.end",-3)
        put(a.air(random,#close,55,210)*(close/.45),shutting,-31,-.2,.02)
        put(thud,shutting+15,-24,-.18)
        put(lock,shutting+15,-27.5,-.18)
        hall(thud+.6*a.slice(lock,0,#thud),shutting+15,-30,-.1)
        for i=0,2 do put(metal({{700,1,60},{1160,.6,75}},.09,.6),shutting+20+3*i,-38,-.2) end
    end
    -- The key skates out over the tiles, ticking slower and slower, and stops against his shoe.
    local slide = at("moment.slide")
    do
        local t = a.clock(.53)
        local ring = a.air(random,#t,2450,2800)+.7*a.air(random,#t,3950,4350)+.4*a.air(random,#t,6100,6600)
        put(ring*(1-a.exp(-90*t))*(1-t/.55)^1.6,slide,-39,-.05,.006)
        for i,g in ipairs{0,1.2,2.5,3.9,5.5,7.4,9.6,12.2} do
            local k = 1+.035*((i*3)%5-2)
            s.add("foley",metal({{2130*k,1,58},{3480*k,.8,70},{5210*k,.45,90}},.09,.12),{offset=math.floor((slide+g)*1600+.5),db=-34-.7*i,pan=-.15+.03*i,fade=.001})
        end
        jingle(slide,-34,-.1,1.05)
        jingle(slide+16,-31,.05,1.12)
        put(wood({{190,1,48},{330,.5,62}},.1,200,1500),slide+16,-29,.06)
    end
    jingle(at("shot.beat.start",1),-37,.1,1.02)

    -- 4. The message
    beep(at("shot.last.start",1),880,-34,.07)
    jingle(at("word.rhyme.threw",11),-34,.2,1.04)
    beep(at("line.rhyme.end",2),440,-36,.06)

    -- 5. Outside
    local brake,fling,back = at("moment.brake"),at("moment.fling"),at("moment.back")
    s.radio("music/neon_drive.wav",{at=out,["until"]=brake,db=-21,heard="full",under=1,pan=0,fade=.004,
        ["then"]={{out+16,"near",-22,10}}})
    do
        local song = a.filt(a.slice(a.raw("music/neon_drive.wav"),(brake-out)*1600-7200,(brake-out)*1600),220,2400)
        song = song*a.exp(-19*a.time(song))
        s.add("atmosphere",song,{frame=brake,offset=260,db=-35,pan=.25,fade=.003})
    end
    --- The motor, from its turns and its loudness at a few frames.
    local function motor(first,last,rows,db)
        local t = a.clock((last-first)/30)
        local at_,hz,loud = {},{},{}
        for i,r in ipairs(rows) do at_[i],hz[i],loud[i] = (r[1]-first)/30,r[2],r[3] end
        local p = T*a.cumsum(a.interp(t,at_,hz)+1.6*a.sin(24*t))/a.rate
        local x = .39*a.air(random,#t,78,345)
        for j=1,13 do x = x+a.sin(j*p+.11*j*j)/j^.9 end
        put(x*a.interp(t,at_,loud),first,db,-.04,.012)
    end
    local last = s.samples//1600
    motor(out,back-4,{{out,74,1},{out+10,118,.95},{out+20,104,.62},{brake-3,120,.40},{brake+3,66,.22},{brake+14,52,.15},{back-4,52,.15}},-30.5)
    motor(back-4,last,{{back-4,52,.16},{back+4,78,.24},{back+22,92,.52},{back+42,74,.86},{back+51,54,.92},{last,51,.70}},-32.5)
    do
        local t = a.clock(.24)
        local p = T*a.cumsum(a.interp(t,{0,.24},{1240,1010}))/a.rate
        put((a.sin(p)+.4*a.sin(2.01*p)+.35*a.air(random,#t,900,3200))*a.sin(math.pi*t/.24)^.8,brake-3,-34,-.03,.01)
        s.fx("latch",{at=back-4,db=-35,seconds=.14})
        local whine = a.clock(1.72)
        local h = a.interp(whine,{0,.35,.9,1.45,1.72},{260,520,760,420,210})
        local q = T*a.cumsum(h)/a.rate
        put((a.sin(q)+.45*a.sin(2*q+.3)+.2*a.sin(3*q))*a.interp(whine,{0,.2,1.0,1.6,1.72},{0,.4,1,.5,0}),back,-35,-.04,.02)
        local squeak = a.clock(.13)
        put(a.sin(T*(1860*squeak-900*squeak^2))*a.sin(math.pi*squeak/.13),back+48,-39,-.05,.01)
    end
    cloth(fling-13,-34,.28,-.05)
    cloth(fling-4,-30,.24,.08)
    do
        local t = a.clock(.30)
        put(a.air(random,#t,420,2600)*(.55+.45*a.sin(T*13*t))*a.sin(math.pi*t/.30)^2.4,fling+2,-27,.18,.01)
        for i,v in ipairs{{20,-33},{23,-36},{25,-41}} do
            put(metal({{1720,1,58},{2650,.8,66},{4100,.5,80}},.12,.5),fling+v[1],v[2],.3)
        end
    end
    cloth(back+1,-35,.4,-.12)
    jingle(back+9,-31,-.05,1.04)
    jingle(back+16,-35,.02,1.08)

    -- Every step they take, on hard floor inside and on stone outside.
    local stream = rng(5933)
    for _,step in ipairs(s.contacts({"M","G"})) do
        if not (step.actor=="M" and step.frame>=out) then
            local far = step.frame>=at("shot.hear.start") and step.frame<at("shot.mom.start") and -3 or 0
            s.add("foley",s.shoe(stream,step.actor),{offset=math.floor(step.frame*s.spf+.5),db=(step.actor=="M" and -34 or -35)+far,pan=step.actor=="M" and .1 or -.1})
        end
    end
end

return mix
