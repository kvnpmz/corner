--- A low car radio, 1 shot, a very quiet car, and then a lot of hands.
local a = require("house.audio")
local crowd = require("crowd")
local man = require("man")
local T = 2*math.pi
local mix = {gain=.5}

--- The same gentle ceiling for both of them.
function mix.process(e,x)
    local y = a.speech(x)
    local limit = 4.7*a.std(y)
    local peak = a.peak(a.abs(y),509)
    return y*a.gaussian(a.minimum(1,limit/a.maximum(peak,.00001)),67)
end

--- Gus sits on the right of the picture and Marv on the left.
function mix.levels(e)
    return {db=e.id=="rhyme" and -16.8 or -17.2,pan=e.speaker=="G" and .06 or -.06,fade=.0018}
end

--- A small car with cloth seats answers early and softly.
function mix.reflection(s,e,x)
    local near = a.filt(x,260,2600)
    local side = e.speaker=="G" and 1 or -1
    for _,v in ipairs{{271,-.20,-34.5},{463,.24,-37},{811,-.10,-41}} do
        s.add("atmosphere",near,{line=e.id,offset=v[1],pan=side*v[2],db=v[3],fade=.004})
    end
end

--- Two palms and then the fingers, a few thousandths of a second apart, and what the houses give back.
--- Everybody has a size of hand, and no 2 claps come out the same.
local function clap(random,hz,snap)
    local t = a.clock(.36)
    local n = #t
    local pitch = hz*random:uniform(.93,1.08)
    local hit = a.exp(-165*t)
    for _=1,3 do hit = hit+random:uniform(.25,.6)*a.exp(-190*a.abs(t-random:uniform(.0012,.0068))) end
    local x = 1.30*a.air(random,n,pitch*.68,pitch*1.5)*hit
    x = x+.62*a.air(random,n,1400,3600)*hit
    x = x+.20*snap*a.air(random,n,3600,8200)*hit
    local street = a.air(random,n,420,2300)*(.115*a.exp(-34*t)+.050*a.exp(-11*t))*(1-a.exp(-190*t))
    return (x+street)*(1-a.exp(-3600*t))
end

--- Every clap of one person as a list of frames. The picture closes the palms on the same frames.
function mix.claps(i,last)
    local start,period = crowd.beat(i)
    local list = {}
    local f = start
    while f<last do list[#list+1] = f; f = f+period end
    return list
end

function mix.design(s)
    local random = rng(6202)
    local N = s.samples//1600
    local function at(name,add) return when(name)+(add or 0) end
    local function put(x,f,db,pan,fade) s.add("foley",x,{frame=f,db=db,pan=pan or 0,fade=fade or .0015}) end
    local function cloth(f,db,seconds,pan) s.fx("cloth",{at=f,db=db,seconds=seconds or .3,pan=pan or 0}) end
    --- Something short that rings. Each partial is pitch, share and how fast it dies.
    local function ring(rows,seconds,air,low,high)
        local t = a.clock(seconds)
        local x = (air or .2)*a.air(random,#t,low or 900,high or 7200)*a.exp(-150*t)
        for i,r in ipairs(rows) do x = x+r[2]*a.sin(T*r[1]*t+.7*i)*a.exp(-r[3]*t) end
        return x*(1-a.exp(-2600*t))
    end

    local rhyme,first,beams = at("line.rhyme.end"),at("moment.first"),at("moment.beams")
    local off,bang = at("moment.off"),at("moment.bang")

    -- a street at night, and the song at one level until he turns it off
    do
        local x = a.air(random,rhyme*1600,170,820)
        s.add("atmosphere",x,{frame=0,db=-52,pan=.08,fade=.05})
        local y = a.air(random,(N-rhyme)*1600,170,700)
        s.add("atmosphere",y,{frame=rhyme,db=-57,pan=.08,fade=.05})
    end
    s.fx("traffic",{at=30,seconds=7,db=-50,pan=-.3,seed=6210})
    s.fx("traffic",{at="line.years.start",seconds=8,db=-52,pan=.3,seed=6211})
    s.radio("music/neon_drive.wav",{at=0,start=.2,["until"]="moment.off",db=-32.5,under=1,heard="near",pan=.02,fade=.004})

    cloth("word.joined.marv-6",-43,.3,.08)
    cloth("shot.gripe.start-1",-43,.35,-.08)
    cloth("shot.watch.start-2",-41,.35,.10)
    cloth("line.desert.start-12",-40,.32,.08)
    cloth("shot.poor.start-3",-43,.3,-.08)

    -- the black door, a bolt, a dry hinge and a man in leather soles
    local door = at("moment.door")
    s.fx("latch",{at=door-3,db=-31,seconds=.2,pan=.12,seed=6203})
    do
        local t = a.clock(.62)
        local slip = a.sin(T*a.cumsum(a.interp(t,{0,.2,.62},{31,54,38}))/a.rate)
        local x = (a.sin(T*(610*t+150*t^2))+.6*a.sin(T*(1240*t+260*t^2)))*a.maximum(0,slip)^2
        put(x*a.interp(t,{0,.06,.45,.62},{0,1,.6,0}),door+1,-42,.12,.02)
    end
    for i,t in ipairs(man.falls(bang-door-4)) do
        local f = door-2+t
        if f>=door then s.add("foley",s.shoe(random,"M",118),{offset=math.floor(f*1600),db=-36+.7*i,pan=.12}) end
    end
    cloth("shot.scope.start-3",-37,.3,.1)
    s.fx("click",{at="shot.scope.start+3",db=-39,pan=.05,seed=6204})

    -- 1 shot, the lamp, the street's answer
    cloth("shot.bang.start-2",-35,.3,-.12)
    s.fx("latch",{at=bang-5,db=-34,seconds=.13,pan=-.12,seed=6205})
    local shot = a.slice(a.raw("marv_pistol/sync.wav"),30*1600,48*1600)
    s.add("foley",shot,{frame=bang-1,db=-23.2,pan=-.10,fade=.003})
    do
        local q = a.clock(.05)
        put(a.air(random,#q,1900,8200)*a.exp(-95*q),bang,-24.5,-.10,.0005)
    end
    for _,v in ipairs{{3,2300,-33,.4},{7,1600,-36,-.4},{12,1150,-39,.35},{19,820,-43,-.3},{29,600,-47,.1}} do
        s.add("atmosphere",a.filt(shot,130,v[2]),{frame=bang+v[1],db=v[3],pan=v[4],fade=.012})
    end
    -- the lantern breaks at once and its glass is down before anybody speaks
    put(ring({{2870,1,21},{4130,.8,26},{5690,.6,33},{7420,.35,40}},.34,.9,2400,9500),bang+1,-27.5,-.12,.001)
    for i=1,15 do
        local f = bang+9+random:uniform(0,15)
        local k = random:uniform(.75,1.5)
        local bit = ring({{3300*k,1,48},{4720*k,.7,60},{6900*k,.35,80}},.13,.35,3000,9800)
        s.add("foley",bit,{offset=math.floor(f*1600),db=-38-.42*(f-bang-9),pan=-.2+random:uniform(-.2,.2),fade=.001})
    end
    -- quick footsteps, further away each time
    do
        local f,i = bang+7,0
        while f<bang+120 do
            local far = (f-bang)/120
            local step = a.filt(s.shoe(random,"M",124),90,3900-2900*far)
            s.add("foley",step,{offset=math.floor(f*1600),db=-32-17*far,pan=.10+.34*far})
            i = i+1
            f = f+6.3+random:uniform(-.35,.35)
        end
    end
    cloth(bang+12,-36,.35,-.12)
    s.fx("latch",{at=bang+20,db=-33,seconds=.14,pan=-.12,seed=6206})
    cloth("line.lamp.end-2",-41,.5,.1)

    -- the phone lights up and shivers on the dash
    do
        local t = a.clock(.40)
        local gate = a.interp(t,{0,.012,.13,.16,.20,.215,.36,.40},{0,1,1,.05,.05,1,1,0})
        local x = a.sin(T*158*t)+.65*a.sin(T*316*t+.4)+.42*a.sin(T*474*t+1)+.25*a.sin(T*790*t)
        x = x+.5*a.air(random,#t,900,3400)*a.maximum(0,a.sin(T*158*t))^3
        put(x*gate,at("moment.buzz"),-33,0,.004)
    end
    cloth("word.hugs.shake-9",-41,.4,.08)
    cloth("line.hugs.end+7",-45,.3,-.08)

    -- the song goes off and the car is quiet
    cloth(off-13,-42,.3,.06)
    s.fx("click",{at=off,db=-25.5,pan=.03,seed=6207})
    local call = at("shot.call.start")
    s.fx("latch",{at=call-1,db=-32,seconds=.16,pan=-.04,seed=6208})
    cloth(call+1,-41,.35,-.04)
    s.fx("click",{at=call+12,db=-40,pan=.03,seed=6209})
    cloth(call+14,-41,.35,.06)
    cloth("line.director.end+5",-42,.3,.06)
    s.fx("latch",{at="line.director.end+17",db=-29.5,seconds=.18,pan=.02,seed=6212})

    -- the paper comes off the sticker, mostly before he starts to speak
    local peel = at("line.rhyme.start")
    cloth("shot.peel.start",-39,.3,-.08)
    s.fx("paper",{at="shot.peel.start+5",db=-39,seconds=.26,pan=-.06,seed=6213})
    do
        local t = a.clock(1.15)
        local grain = a.air(random,#t,1500,6800)*(.22+a.maximum(0,a.sin(T*(43*t+9*t^2)))^4)
        put(grain*a.interp(t,{0,.05,.24,.42,1.0,1.15},{0,1,.8,.30,.22,0}),peel-7,-41,-.06,.01)
    end
    s.fx("paper",{at=peel+33,db=-46,seconds=.25,pan=-.12,seed=6214})
    do
        -- a palm on cotton, low so that it stays under the last word
        local t = a.clock(.14)
        local x = a.sin(T*(104*t+2.2*(1-a.exp(-40*t))))*a.exp(-34*t)+.7*a.air(random,#t,110,460)*a.exp(-48*t)
        put(x,at("moment.stick"),-33,-.06,.002)
    end
    cloth(rhyme+3,-52,.3,-.06)

    -- 1 pair of hands in the dark, then another, then everybody who works there
    local bright,seat,last = at("shot.crowd.start"),at("shot.chest.start"),at("shot.last.start")
    for i,c in ipairs(crowd.staff) do
        local own = rng(6300+i)
        local hz = (c.woman and 1080 or 820)*own:uniform(.82,1.22)
        local snap = own:uniform(.35,.8)
        local kinds = {}
        for k=1,4 do kinds[k] = clap(own,hz,snap) end
        local far = -(c.at[2]-4.9)*1.7+own:uniform(-1.2,1.2)
        local pan = math.max(-.6,math.min(.6,-.30*c.at[1]))
        local solo = i==4 and 3.2 or i==5 and 2.2 or i==1 and 1.0 or 0
        for k,f in ipairs(mix.claps(i,N-.6)) do
            local x = kinds[own:integers(1,5)]
            local start = math.floor(f*1600+.5)
            if start+#x>s.samples then x = a.slice(x,0,s.samples-start) end
            local alone = solo*(1-ease(f,first+50,beams))
            local view = f>=last and 1.5 or f>=seat and -1.0 or f>=bright and 2.2 or f>=beams and .6 or 0
            s.add("foley",x,{offset=start,db=-36.0+far+alone+view+own:uniform(-1.5,1.5),pan=pan,fade=.0006})
            -- the houses on both sides
            if k%2==1 or f<first+40 then
                s.add("atmosphere",a.filt(x,320,2500),{offset=math.min(start+2650+90*i,s.samples-#x-1),db=-48.5+far+alone+view,pan=-pan,fade=.004})
            end
        end
    end
    do
        -- so many hands that a street full of houses hums with them
        local from = first+44
        local n = s.samples-from*1600
        local t = a.clock(n/48000)
        local long = n/48000
        local x = a.air(random,n,560,2700)*(1+.30*a.sin(T*2.7*t)*a.sin(T*1.13*t+1))
        s.add("atmosphere",x*a.interp(t,{0,.55,1.6,long},{0,.55,1,1}),{frame=from,db=-38.5,pan=0,fade=.002})
    end

    -- the headlight knob, and 3 pats that see to it that it stays on
    cloth(beams-12,-44,.3,.05)
    s.fx("latch",{at=beams-1,db=-28.5,seconds=.14,pan=.04,seed=6215})
    cloth("shot.chest.start",-40,.3,-.05)
    for i,f in ipairs{0,9,18} do
        local t = a.clock(.16)
        local x = a.sin(T*(118*t+2.4*(1-a.exp(-44*t))))*a.exp(-31*t)+.8*a.air(random,#t,130,900)*a.exp(-52*t)
        put(x,at("moment.swap",f),-25-(i==3 and .8 or 0),.04,.001)
    end
end

return mix
