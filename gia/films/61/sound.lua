--- A car radio, a valley full of horns, then so little that 2 knocks are plenty.
local a = require("house.audio")
local b = require("blocking")
local T = 2*math.pi
local mix = {gain=.2}

--- Where the g of gooning starts in the locked reading, in seconds, and the 3 times the valley says it.
mix.WORD = 2.052
mix.AGAIN = {{9,-25.4,-.34,360,2300},{29,-28.5,.38,330,1700},{50,-33,-.12,300,1250}}

--- One treatment for every line. The last thing he tells the road goes through the megaphone.
function mix.process(e,x)
    local y = a.speech(x)
    if e.id=="zero" then
        local horn = a.filt(y,430,3300)
        horn = horn/(a.std(horn)+1e-6)
        horn = a.tanh(horn*.62)
        horn = horn+.55*a.filt(horn,1100,2100)
        y = a.filt(horn,380,3600)*(a.std(y)/1.02)
    end
    local limit = 4.7*a.std(y)
    local peak = a.peak(a.abs(y),509)
    return y*a.gaussian(a.minimum(1,limit/a.maximum(peak,.00001)),67)
end

function mix.levels(e)
    local pan = e.speaker=="M" and .045 or -.055
    if e.startSample>=when("shot.mega.start")*1600 then pan = -pan end
    return {db=e.id=="zero" and -16.5 or -16.9, pan=pan, fade=.0018}
end

--- Outdoors only the trunk answers. The megaphone gets the whole valley, and the valley keeps one word.
function mix.reflection(s,e,x)
    if e.id~="zero" then
        s.add("atmosphere",a.filt(x,220,2400),{line=e.id,offset=1130,pan=e.speaker=="M" and .2 or -.2,db=-43,fade=.004})
        return
    end
    local word = a.slice(x,math.floor(mix.WORD*48000),#x)
    for _,v in ipairs(mix.AGAIN) do
        local at,db,pan,low,high = table.unpack(v)
        local far = a.filt(word,low,high)
        for i,w in ipairs{{0,0},{1310,-6},{2890,-9.5},{5170,-14}} do
            s.add("atmosphere",far,{frame="line.zero.end+"..at,offset=w[1],db=db+w[2],pan=pan*(1-.25*i),fade=.012})
        end
    end
end

--- Air in the pines, in short lengths that run into each other.
local function wind(s,random,first,last,db)
    local at = first*1600
    while at<last*1600 do
        local long = math.min(504000,last*1600-at)
        if long<24000 then break end
        local x = a.air(random,long,170,900)
        local swell = a.interp(a.time(x),{0,2.1,4.6,7.2,10.5},{.85,1.1,.8,1.08,.88})
        s.add("atmosphere",x*swell,{offset=at,db=db,fade=.4})
        at = at+480000
    end
end

--- A horn far down the road. It comes off the other side of the valley a little later.
local function horn(s,f,hz,seconds,db,pan)
    local t = a.clock(seconds)
    local x = a.sin(T*hz[1]*t)
    for _,h in ipairs(hz) do
        for k=1,5 do x = x+(1/k)*a.sin(T*h*k*(1+.0011*k)*t+k) end
    end
    local shape = a.minimum(1,t*42)*a.minimum(1,(seconds-t)*24)
    x = a.filt(x*shape,300,1750)
    s.add("atmosphere",x,{frame=f,db=db-1.5,pan=pan,fade=.008})
    s.add("atmosphere",a.filt(x,300,900),{frame=f,offset=13400,db=db-11.5,pan=-pan,fade=.02})
end

--- Every cricket has its own note and its own idea of when to start.
local function cricket(s,first,last,hz,period,pan,db,phase)
    local n = (last-first)/30
    local t = a.clock(n)
    local pulse = a.maximum(0,a.sin(T*31*t))^2
    local at,gain = {0},{0}
    local u = phase
    while u+.5<n do
        for _,p in ipairs{{0,0},{.035,1},{.29,.9},{.33,0}} do at[#at+1],gain[#gain+1] = u+p[1],p[2] end
        u = u+period
    end
    at[#at+1],gain[#gain+1] = n+1,0
    local x = (a.sin(T*hz*t)+.22*a.sin(T*hz*1.5*t))*pulse*a.interp(t,at,gain)
    s.add("atmosphere",x,{frame=first,db=db,pan=pan,fade=.004})
end

function mix.design(s)
    local random = rng(6161)
    local function put(x,f,db,pan,fade) s.add("foley",x,{frame=f,db=db,pan=pan or 0,fade=fade or .0015}) end
    local function cloth(f,db,seconds,pan) s.fx("cloth",{at=f,db=db,seconds=seconds or .3,pan=pan or 0}) end
    local night = when("shot.night.start")
    local off,bang = when("moment.off"),when("moment.bang")

    -- the song, low until the beat, and off
    s.radio("music/skyline_car.mp3",{at=0,start=.79,["until"]="moment.off",db=-33.5,under=.64,heard="near",pan=.12,fade=.004,
        ["then"]={{"shot.road.start","near",-30,2}}})
    wind(s,random,0,night,-47)

    cloth("word.using.that-9",-38,.32,-.08)
    cloth("word.using.goon+3",-41,.3,-.06)
    cloth("word.math.only-7",-42,.25,.06)
    cloth("word.backed.backed-7",-39,.3,-.05)
    cloth("word.backed.slowly",-42,.5,.02)

    -- the road
    local road = when("shot.road.start")
    s.fx("traffic",{at=road,seconds=(bang+14-road)/30,db=-38.5,fade=.25,seed=6102})
    horn(s,road+3,{349,440},.42,-37,.25)
    horn(s,road+37,{311,392},.20,-41,-.2)
    horn(s,road+45,{311,392},.34,-40,-.2)
    horn(s,road+101,{415,523},.5,-39,.3)
    s.fx("paper",{at="shot.paper.start-3",db=-31,seconds=.45,pan=-.05})
    s.fx("paper",{at="shot.again.start-3",db=-29,seconds=.5,pan=.05})
    s.fx("paper",{at="shot.knocking.start-1",db=-37,seconds=.35,pan=-.05})
    horn(s,"line.occupied.end",{349,440},.36,-37,.2)
    for _,v in ipairs{{8,{311,392},.55,-38,-.3},{30,{415,523},.26,-40,.3},{41,{415,523},.6,-39,.3},{61,{262,330},.8,-37.5,-.1},{76,{349,440},.5,-36,.2},{94,{311,392},.42,-34,-.3},{101,{415,523},.7,-34,.3},{105,{277,349},.9,-33,0}} do
        horn(s,when("shot.door.start")+v[1],v[2],v[3],v[4],v[5])
    end
    -- 2 of them are still leaning on it when the shot goes off
    horn(s,bang-15,{349,440},.66,-31.5,.25)
    horn(s,bang-9,{311,392},.50,-32,-.25)

    cloth(when("shot.radio.start")-2,-36,.3,.15)
    s.fx("click",{at=off,db=-25,pan=.05,seed=6104})

    -- 1 shot, and the valley hears it out
    cloth("shot.pistol.start-2",-34,.3,-.1)
    s.fx("latch",{at="shot.pistol.start+6",db=-31,seconds=.14,pan=-.1})
    local shot = a.slice(a.raw("marv_pistol/sync.wav"),30*1600,48*1600)
    s.add("foley",shot,{frame=bang-1,db=-23.6,pan=-.08,fade=.003})
    local q = a.clock(.05)
    put(a.air(random,#q,1900,8200)*a.exp(-95*q),bang,-24.5,-.08,.0005)
    for _,v in ipairs{{5,1900,-33.5,.35},{12,1400,-35.5,-.35},{21,1000,-38.5,.4},{32,760,-41.5,-.3},{45,560,-45,.15}} do
        s.add("atmosphere",a.filt(shot,120,v[2]),{frame=bang+v[1],db=v[3],pan=v[4],fade=.012})
    end
    cloth("shot.holster.start-2",-35,.4,-.12)
    s.fx("latch",{at="shot.holster.start+14",db=-30,seconds=.16,pan=-.15})

    -- back to nothing
    local zero = when("moment.zero")
    for i,f in ipairs{-12,-9,-6,-3} do s.fx("click",{at=zero+f,db=-36+i*.6,pan=-.05,seed=6110+i}) end
    s.fx("latch",{at=zero,db=-27,seconds=.12,pan=.04})
    s.fx("click",{at="line.zero.start-3",db=-33,pan=-.05,seed=6120})
    local t = a.clock(.16)
    put(a.sin(T*(1930*t+260*t^2))*a.sin(math.pi*t/.16)^2,when("line.zero.start")-3,-41,.08,.01)

    -- a car thinks better of it, then all of them
    local first = when("moment.first")
    local function tyres(f,seconds,low,high,db,pan)
        local u = a.clock(seconds)
        s.add("atmosphere",a.air(random,#u,low,high)*a.sin(math.pi*(u/seconds)^.8)^2,{frame=f,db=db,pan=pan,fade=.02})
    end
    s.fx("traffic",{at="shot.halt.start+12",seconds=(first-when("shot.halt.start")-12)/30+.4,db=-48,fade=.4,seed=6103})
    tyres(first-1,.62,190,1100,-35,-.05)
    for i=0,6 do tyres(first+15+i*4,.75-.04*i,130+8*i,980-90*i,-35-1.2*i,(i%2==0 and -.3 or .3)) end
    s.fx("traffic",{at=first+16,seconds=(night-first-16)/30,db=-40,fade=.9,seed=6104})

    -- night
    wind(s,random,night,s.samples//1600,-51)
    local hush = when("line.rhyme.end")
    cricket(s,night,hush+4,4180,.93,-.45,-40,.12)
    cricket(s,night,hush+7,3890,1.27,.40,-42,.55)
    cricket(s,night,hush+12,4460,.71,.10,-45,.31)

    -- his knuckles, light and near
    local knock = when("moment.knock")
    cloth(knock-12,-44,.3,.05)
    for i,f in ipairs{knock,knock+7} do
        local t = a.clock(.11)
        local x = (a.sin(T*640*t)+.7*a.sin(T*1130*t+.4)+.35*a.sin(T*1870*t))*a.exp(-78*t)
        x = x+.8*a.air(random,#t,900,4200)*a.exp(-210*t)
        put(x,f,-24.5-(i==2 and .8 or 0),.10,.0006)
    end
    cloth(knock+17,-47,.35,.05)

    -- and from the other side of a very big tree. A beat apart, so they count the song in
    for i,f in ipairs{when("moment.answer"),when("moment.answer")+18} do
        local t = a.clock(.42)
        local x = .80*a.sin(T*(86*t+2.6*(1-a.exp(-38*t))))*a.exp(-17*t)+.80*a.sin(T*(151*t+1.4*(1-a.exp(-60*t)))+.3)*a.exp(-27*t)+.42*a.sin(T*233*t+.9)*a.exp(-44*t)
        x = x+1.30*a.air(random,#t,90,340)*a.exp(-36*t)+.17*a.air(random,#t,240,760)*a.exp(-110*t)
        put(x,f,-20.6-(i==2 and .3 or 0),0,.0008)
        for _,v in ipairs{{2310,-31.5,-.35},{4270,-34,.35},{7990,-38,0}} do
            s.add("atmosphere",a.filt(x,80,520),{frame=f,offset=v[1],db=v[2],pan=v[3],fade=.006})
        end
        -- needles, and the megaphone on its hook
        local u = a.clock(1.15)
        s.add("atmosphere",a.air(random,#u,2300,8800)*a.interp(u,{0,.10,.34,.70,1.15},{0,.35,1,.5,0}),{frame=f+3,db=-41.5,pan=.1,fade=.02})
        local v = a.clock(.2)
        put(a.air(random,#v,1300,3400)*a.exp(-60*v),f+3,-50,-.3,.0008)
    end

    -- Gus lets him have the song back
    s.fx("click",{at="moment.on",db=-25,pan=.05,seed=6104})
    s.radio("music/skyline_car.mp3",{at="moment.on",start=19.26,db=-21.0,under=1,heard="near",pan=.10,fade=.003})
end

return mix
