--- One radio that stops and picks up where it left off, and the air of the lot in between.
local a = require("house.audio")
local b = require("blocking")
local T = 2*math.pi
local mix = {gain=.5}

-- Begin 25 frames into the song. Every cut and every return then lands on a note.
local START = 25
local GAIN,UNDER = 4.6,.66
local low = {word=true,belgium=true}
local killer = {goodbye=true,glovebox=true}

function mix.process(e,x)
    local y = a.speech(x)
    if killer[e.id] then y = .92*y+.62*a.filt(y,1900,6800)-.28*a.filt(y,130,330) end
    if e.id=="when" or e.id=="promise" or e.id=="rhyme" then
        -- The word that does it. Lift it a little, since it always comes at the end of a breath.
        local at = (when("word."..e.id..".goon")-when("line."..e.id..".start"))/30
        local lift = a.interp(a.time(y),{0,at-.05,at+.03,at+2},{0,0,1,1})
        y = y+lift*(.24*y+.30*a.filt(y,1500,5200))
    end
    local limit = 4.7*a.std(y)
    local peak = a.peak(a.abs(y),509)
    return y*a.gaussian(a.minimum(1,limit/a.maximum(peak,.00001)),67)
end

function mix.levels(e)
    return {db=low[e.id] and -18.2 or -17.4, pan=e.speaker=="M" and -.055 or .055, fade=.0018}
end

--- The wall behind them answers once, a little late.
function mix.reflection(s,e,x)
    local wall = a.filt(x,190,2700)
    for _,v in ipairs{{1487,.31,-40},{2963,-.34,-44}} do
        s.add("atmosphere",wall,{line=e.id,offset=v[1],pan=v[2],db=v[3],fade=.004})
    end
end

--- Keep the song's level and its place across every gap, and hold it under the voices.
local function radio(s)
    local song = a.raw("music/neon_drive.wav")
    local place = START*1600
    for i=1,#b.OFF do
        local first = i==1 and 0 or when(b.ON[i-1])
        local last = when(b.OFF[i])
        local lead = 4800
        local x = a.filt(a.slice(song,place-lead,place+(last-first)*1600),150,5800)
        x = x-.35*a.filt(x,600,3300)
        x = a.slice(x,lead,#x)
        place = place+(last-first)*1600
        local at,gain = {},{}
        for f=first,last do
            local g = 1
            local since = f-when("moment.bang")
            if since>=0 then g = .7+.3*ease(since,1,9) end
            for _,e in ipairs(s.events) do
                local from,to = e.startSample/1600,e.endSample/1600
                g = math.min(g,1-(1-UNDER)*math.min(ease(f,from-7,from),1-ease(f,to,to+11)))
            end
            at[#at+1],gain[#gain+1] = (f-first)/30,g
        end
        x = x*a.interp(a.time(x),at,gain)
        s.add("music",x,{frame=first,db=a.db(x)+GAIN,pan=.10,fade=.003})
        -- What the walls still have of it when the speaker stops.
        local tail = a.filt(a.slice(x,#x-7200,#x),220,2600)
        tail = tail*a.exp(-26*a.time(tail))
        s.add("atmosphere",tail,{frame=last,offset=300,db=-41,pan=-.2,fade=.002})
    end
end

--- Wind over the lot in short lengths that run into each other.
local function wind(s,random,db)
    for i=0,math.floor(s.samples/480000) do
        local first = i*480000
        local long = math.min(504000,s.samples-first)
        if long>24000 then
            local x = a.air(random,long,150,820)
            local swell = a.interp(a.time(x),{0,2.4,5.1,7.7,10.5},{.9,1.12,.84,1.05,.9})
            s.add("atmosphere",x*swell,{offset=first,db=db,fade=.5})
        end
    end
end

--- A pigeon on the roof, 4 low notes with a roll in the throat. A short gap gets fewer of them.
local function pigeon(s,random,f,first,last,db,pan)
    local notes = {
        {0,.30,{270,292,310},.35,.8}, {.33,.50,{300,350,300},.30,1},
        {.90,.18,{330,340,350},0,.7}, {1.13,.45,{350,336,270},0,1}
    }
    for i=first,last do
        local at,long,hz,roll,loud = table.unpack(notes[i])
        local t = a.clock(long)
        local p = T*a.cumsum(a.interp(t,{0,.4*long,long},hz))/a.rate
        local x = a.sin(p)+.55*a.sin(2*p+.3)+.25*a.sin(3*p)+.12*a.air(random,#t,240,420)
        x = x*(1-roll*(.5-.5*a.cos(T*17*t)))*a.sin(math.pi*t/long)^.6
        s.add("atmosphere",x,{frame=f,offset=math.floor((at-notes[first][1])*48000),db=db+20*math.log(loud,10),pan=pan or .28,fade=.01})
    end
end

--- Wings, going away.
local function wings(s,random,f,count,db)
    for i=0,count-1 do
        local t = a.clock(.082)
        local x = a.air(random,#t,330,2400)*a.sin(math.pi*t/.082)^1.6+.5*a.sin(T*(190-3*i)*t)*a.exp(-44*t)
        s.add("atmosphere",x,{frame=f,offset=math.floor(4350*i+36*i*i),db=db-1.35*i,pan=-.1+.055*i,fade=.004})
    end
end

function mix.design(s)
    local random = rng(5757)
    local function put(x,f,db,pan,fade) s.add("foley",x,{frame=f,db=db,pan=pan or 0,fade=fade or .0015}) end
    local function cloth(f,db,seconds,pan) s.fx("cloth",{at=f,db=db,seconds=seconds or .3,pan=pan or 0}) end
    --- A full plastic bottle against a palm, a carton or a tray.
    local function tok(f,db,hz,pan)
        local t = a.clock(.13)
        local x = (a.sin(T*hz*t)+.45*a.sin(T*hz*1.83*t)+.2*a.sin(T*hz*3.1*t))*a.exp(-52*t)
        put(x+.5*a.air(random,#t,420,3600)*a.exp(-120*t),f,db,pan)
    end
    --- A sleeve in a hurry. Low and soft, because in all that quiet anything brighter is static.
    local function sleeve(f,db,pan)
        local u = a.clock(.13)/.13
        put(a.air(random,#u,140,620)*a.sin(math.pi*u^1.36)^2,f,db,pan,.004)
    end
    --- The same small sound for every change. Cloth goes tight and 2 heels meet.
    local function stiffen(f,pan)
        sleeve(f+3,-35,pan)
        s.fx("knock",{at=f+7,db=-32,pan=pan,seed=5701})
        s.fx("click",{at=f+7,db=-38,pan=pan,seed=5702})
    end
    local function tin(f,db,hz,pan)
        local t = a.clock(.24)
        put((a.sin(T*hz*t)+.6*a.sin(T*hz*1.52*t)+.3*a.sin(T*hz*2.41*t))*a.exp(-31*t),f,db,pan,.0008)
    end

    -- the lot
    wind(s,random,-46)
    s.fx("traffic",{at=b.OFF[1],seconds=3.5,db=-41,seed=5704})
    s.fx("traffic",{at=b.OFF[3],seconds=5.2,db=-38,seed=5705})
    radio(s)

    -- 1. when, goodbye, lotion
    local off = when(b.OFF[1])
    stiffen(off,-.05)
    pigeon(s,random,off+4,1,2,-31)
    cloth(off+9,-35,.2,-.1)
    s.fx("latch",{at=off+17,db=-29,pan=-.08,seconds=.15})
    local bang = when("moment.bang")
    local shot = a.slice(a.raw("marv_pistol/sync.wav"),30*1600,48*1600)
    s.add("foley",shot,{frame=bang-1,db=-22.8,pan=-.05,fade=.003})
    -- A crack on top of the recording, then the shot comes back off the walls around the lot.
    local q = a.clock(.05)
    put(a.air(random,#q,1900,8200)*a.exp(-95*q),bang,-25,-.05,.0005)
    for _,v in ipairs{{4,2600,-33,.3},{9,1900,-36,-.35},{15,1400,-39.5,.4},{23,1000,-43,-.2}} do
        s.add("atmosphere",a.filt(shot,150,v[2]),{frame=bang+v[1],db=v[3],pan=v[4],fade=.012})
    end
    tin(bang+11,-36,3270,.15)
    tin(bang+16,-41,3410,.2)
    wings(s,random,bang+5,9,-31)
    local swap = when("shot.disarm.start")
    cloth(swap-3,-34,.24,.05)
    s.fx("latch",{at=swap+5,db=-32,seconds=.14})
    cloth(swap+13,-36,.26,.02)
    tok(swap+25,-27,540,-.05)
    cloth(swap+29,-35,.3,.1)
    local figure = when("line.figure.start")
    cloth(figure+8,-39,.3,-.1)
    tok(figure+25,-31,310,-.1)
    s.fx("cloth",{at=figure+25,db=-36,seconds=.2})

    -- 2. promise, lotion
    local check = when("shot.whisper.start")
    put(a.shoe(random,"G"),check+2,-35,.05)
    put(a.shoe(random,"G"),check+9,-37,.03)
    cloth(check+3,-37,.4,.05)
    cloth("line.promise.start",-38,.33,-.1)
    off = when(b.OFF[2])
    stiffen(off,-.05)
    tok(off+5,-31,480,.08)
    cloth(off+6,-28,.24)
    local on = when(b.ON[2])
    cloth(on+2,-34,.2)
    cloth(on+10,-33,.2,-.05)
    cloth(on+17,-35,.2,.05)
    local mind = when("line.mind.start")
    tok(mind+8,-31,520,-.05)
    cloth(mind+24,-34,.32,-.1)

    -- 3. gooned, lotion, glove box
    off = when(b.OFF[3])
    stiffen(off,-.05)
    pigeon(s,random,off+5,1,4,-29)
    for i,v in ipairs{52,61,70,79,87} do
        s.fx("knock",{at=off+v,db=-33-(i%2)*4,pan=.1,seconds=.09,seed=5710+i})
    end
    cloth(off+45,-28,.26)
    local window = when("shot.window.start")
    cloth(window-1,-33,.4,.1)
    s.fx("latch",{at=window+18,db=-26,seconds=.2})
    s.fx("door",{at=window+31,db=-31,seconds=.2,pan=.02})
    for i,v in ipairs{{32,-33,610},{33,-35,655},{35,-37,585},{37,-41,630}} do tok(window+v[1],v[2],v[3],.12-.06*i) end
    tok(when("shot.count.start")+35,-31,560,-.08)
    local phone = when("shot.phone.start")
    for i=0,1 do
        local q = a.clock(.27)
        local x = a.sin(T*157*q)+.7*a.sin(T*314*q+.4)+.55*a.sin(T*471*q)+.4*a.sin(T*785*q+1)
        put(x*(.8+.2*a.sin(T*39*q))*a.sin(math.pi*q/.27)^.35,phone-20+11*i,-29,.12,.006)
    end
    cloth(phone-2,-36,.3,.1)

    -- 4. nobody
    cloth("shot.clean.start",-38,.3,.1)
    local peel = when("shot.peel.start")
    for i,v in ipairs{{6,-29,-.1},{15,-28,.1}} do
        local q = a.clock(.14)
        local x = a.air(random,#q,1300,6200)*a.maximum(0,a.sin(T*(41+9*i)*q))^3*(q/.14)
        put(x,peel+v[1]-3,v[2]-4,v[3])
        q = a.clock(.05)
        put(a.sin(T*(760*q+5200*q^2))*a.exp(-70*q),peel+v[1]+1,v[2],v[3])
    end

    -- 5. goon
    off = when(b.OFF[4])
    pigeon(s,random,off+3,1,2,-29)
    stiffen(off+b.TURN-1,.05)
    sleeve(off+b.TURN+7,-32,.05)
    tok(off+b.TURN+12,-33,520,.02)
    tok(when(b.ON[4])-4,-28,540,-.05)
    cloth(b.ON[4],-37,.3,-.05)
    off = when(b.OFF[5])
    sleeve(off+1,-32,.05)
    s.fx("knock",{at=off+7,db=-32,pan=.05,seed=5701})
    pigeon(s,random,off+9,4,4,-29)
end

return mix
