--- The clerk's keys are the sound of the room. They stop once, and that is the loudest moment in the film.
local a = require("house.audio")
local b = require("blocking")
local T = 2*math.pi
local mix = {gain=.5}

local whisper = {weight=true,goon=true}
local side = {M=.065,G=-.065,K=0}
mix.BASS = 19.25          -- where the bass comes in on the record

--- Every line gets the same house treatment and the same gentle ceiling, whoever is speaking.
function mix.process(e,x)
    local y = a.speech(x)
    local limit = 4.7*a.std(y)
    local peak = a.peak(a.abs(y),509)
    return y*a.gaussian(a.minimum(1,limit/a.maximum(peak,.00001)),67)
end

function mix.levels(e)
    return {db=whisper[e.id] and -17.9 or -17.3, pan=side[e.speaker], fade=.0018}
end

--- Marv answers from inside the machine, so its tin walls answer first. The hall is wide and late. The car is small.
function mix.reflection(s,e,x)
    local list,low,high = {{1490,.32,-41},{3120,-.36,-43.5},{5350,.15,-47}},190,2700
    if e.id=="front" then list,low,high = {{231,.12,-29},{407,-.16,-31},{689,.2,-34},{1120,-.2,-38}},320,2300
    elseif e.id=="rhyme" then list,low,high = {{170,.14,-37},{298,-.12,-39}},260,2400 end
    local wall = a.filt(x,low,high)
    for _,v in ipairs(list) do s.add("atmosphere",wall,{line=e.id,offset=v[1],pan=v[2],db=v[3],fade=.004}) end
end

------------------------------------------------------------------ the sounds of plastic, rubber and steel

--- A small knock that rings in whatever was struck. Each mode is its pitch, how fast it dies and how loud it is.
local function struck(random,seconds,size,modes,snap)
    local t = a.clock(seconds)
    local x = snap*a.air(random,#t,1100,5200)*a.exp(-780*t)
    for _,m in ipairs(modes) do
        x = x+m[3]*random:uniform(.55,1)*a.sin(T*m[1]*size*random:uniform(.97,1.03)*t)*a.exp(-m[2]*t)
    end
    return x*a.minimum(1,t*5200)
end

--- One slip of tight plastic. It rubs as it moves, and its pitch sags as the skin lets go.
local SKIN = {{395,70,.9},{720,95,1},{1170,135,.8},{1880,200,.5},{2840,300,.28}}
local function slip(random,seconds,size)
    local t = a.clock(seconds)
    local sag = a.cumsum(1+.16*a.exp(-85*t))/a.rate
    local x = .22*a.air(random,#t,1100,4200)*a.exp(-420*t)
    for _,m in ipairs(SKIN) do
        local hz = m[1]*size*random:uniform(.93,1.07)
        x = x+m[3]*random:uniform(.4,1)*(.55*a.sin(T*hz*sag)+.95*a.air(random,#t,hz*.78,hz*1.28))*a.exp(-m[2]*t)
    end
    return x*a.minimum(1,t*1500)
end

--- Plastic that sticks, slips and sticks again. No 2 slips are the same size or evenly spaced. They come faster and
--- higher as the skin tightens, over a dry rub.
local function creak(random,seconds,from,to,size)
    local tail = a.clock(seconds)*0
    local made = {}
    for i=1,9 do made[i] = a.concat(slip(random,.070,size*(.80+.036*i)),tail) end
    local x = made[1]*0
    local at = .002
    while at<seconds do
        local u = at/seconds
        local loud = math.sin(math.pi*math.min(1,.06+.94*u))^.6*random:uniform(.28,1)
        local tight = math.max(0,math.min(1,u+random:uniform(-.25,.25)))
        x = x+a.shift(made[1+math.floor(8.99*tight)],math.floor(at*a.rate))*loud
        at = at+random:uniform(.45,1.6)/mix.lerp(from,to,u)
    end
    local rub = a.air(random,#x,480,2300)*a.gaussian(a.abs(x),260)
    return x+1.1*rub
end

--- A thumb across a balloon.
local function squeak(random,seconds,hz)
    local t = a.clock(seconds)
    local at = {}
    for i=1,#hz do at[i] = seconds*(i-1)/(#hz-1) end
    local f = a.interp(t,at,hz)*(1+.018*a.sin(T*41*t+random:uniform(0,6))+.013*a.sin(T*87*t))
    local p = T*a.cumsum(f)/a.rate
    local x = a.tanh(1.9*(a.sin(p)+.45*a.sin(2*p+.4)+.28*a.sin(3*p+.9)))
    x = x*(1-.42*(.5+.5*a.sin(T*63*t)))+.10*a.air(random,#t,1200,5200)
    return a.filt(x,300,4600)*a.sin(math.pi*t/seconds)^.6
end

function mix.lerp(p,q,u) return p+(q-p)*u end

--- One key: the finger lands, the key hits the bottom, and it clicks back up.
local CAP = {{275,58,.9},{610,105,.75},{1130,165,.7},{1980,250,.5},{3150,370,.32},{4500,520,.16}}
local function key(random,deep)
    local size = (deep and .68 or 1)*random:uniform(.90,1.12)
    local down = struck(random,.150,size,CAP,.55)
    local pad = a.shift(struck(random,.150,size*.8,CAP,.2),0)*.22
    local up = a.shift(struck(random,.150,size*1.42,CAP,.5),math.floor(random:uniform(2900,4300)))*.34
    return pad+a.shift(down,math.floor(random:uniform(260,420)))+up
end

--- Steel on steel.
local function ring(random,seconds,hz,decay)
    local t = a.clock(seconds)
    return (a.sin(T*hz*t)+.62*a.sin(T*hz*1.483*t+.5)+.41*a.sin(T*hz*2.117*t+1)+.22*a.sin(T*hz*2.903*t))*a.exp(-decay*t)+.6*a.air(random,#t,2600,9000)*a.exp(-decay*7*t)
end

------------------------------------------------------------------ the film

function mix.design(s)
    local random = rng(5858)
    local function put(x,f,db,pan,fade,offset) s.add("foley",x,{frame=f,offset=offset or 0,db=db,pan=pan or 0,fade=fade or .0012}) end
    local function cloth(f,db,seconds,pan) s.fx("cloth",{at=f,db=db,seconds=seconds or .3,pan=pan or 0}) end
    local ON = b.at
    local out = ON("shot.ride.start")
    local dead,pull = b.STOP(),b.AGAIN()

    -- The hall. A big soft room with people a long way off.
    local function hall(first,last,db,fade)
        local n = (last-first)*1600
        local x = a.air(random,n,170,980)
        local t = a.time(x)
        x = x*(1+.22*a.sin(T*.31*t+1)+.16*a.sin(T*.83*t))+.35*a.air(random,n,1000,2600)*(.6+.4*a.sin(T*.47*t+2))
        s.add("atmosphere",x,{frame=first,db=db,fade=fade or .05})
    end
    hall(0,ON("shot.belt.start"),-52,.02)
    hall(ON("shot.belt.start"),dead,-46.5,.03)
    hall(dead,pull,-57,.012)
    hall(pull,out,-46.5,.05)
    s.fx("room",{at=0,["until"]=out,db=-52,seed=5801})

    -- The clerk's keys. Her hands and this loop read the same list, so we hear every key we see and the hall answers it.
    local keys,deep = {},{}
    for i=1,14 do keys[i] = key(random,false) end
    for i=1,3 do deep[i] = key(random,true) end
    local close = {clerk=5.0,clerk2=5.0,look=4.6,goon=2.2,which=1.2}
    local function type(first,last,level)
        for f=first+(-first)%3,last,3 do
            local what = b.typed(f)
            if what then
                local shot = b.shot(f)
                local db = level+(close[shot] or 0)+random:uniform(-3.4,1.6)+(what=="space" and 2 or 0)
                if b.speaking(s.events,f) then db = db-2.2 end
                local x = what=="space" and deep[1+f%2] or keys[1+math.floor(random:uniform(0,13.99))]
                local late = math.floor(random:uniform(0,900))
                put(x,f,db,b.group(f)=="desk" and .03 or .16,.0006,late)
                s.add("atmosphere",a.filt(x,260,1700),{frame=f,offset=late+1500,db=db-13,pan=-.22,fade=.002})
            end
        end
    end
    type(0,ON("shot.belt.start")-1,-49)
    type(ON("shot.belt.start"),dead-1,-44)
    type(pull,out-3,-44)

    -- 1. The machine, from the inside and then from outside, until the belt stops.
    local belt = ON("shot.belt.start")
    local stop = belt+56
    local function motor(first,last,db,body,fade)
        local t = a.clock((last-first)/30)
        local x = a.sin(T*50*t)+.8*a.sin(T*100*t+.6)+.5*a.sin(T*150*t)+.30*a.sin(T*299*t+.4*a.sin(T*6*t))+.16*a.sin(T*613*t+.8*a.sin(T*11*t))
        x = x*.5+body*a.air(random,#t,130,1500)*(1+.35*a.sin(T*9.2*t))
        s.add("foley",x,{frame=first,db=db,pan=.02,fade=fade or .02})
    end
    motor(0,belt,-39.5,.5,.03)
    motor(belt,stop+3,-37.5,.9,.05)
    local q = a.clock(.10)
    put(a.sin(T*1180*q)*a.sin(math.pi*q/.10)^.5,0,-37,0,.004)
    s.fx("knock",{at=stop+1,db=-31,pan=.05,seed=5802})
    for i,v in ipairs{{5,-33,-.2},{9,-35,.2},{17,-33,-.2},{27,-32,.05},{34,-34,.25},{42,-33,-.15},{47,-35,.2},{52,-33,0}} do
        local u = a.clock(.16)
        put((a.air(random,#u,90,620)*a.exp(-30*u)+.5*a.air(random,#u,700,2600)*a.exp(-70*u))*a.sin(math.pi*u/.16)^.3,belt+v[1],v[2],v[3],.003)
    end
    -- His hand arrives over her ear.
    local ear = ON("line.doll.end")
    cloth(ear-21,-35,.36,.1)
    put(squeak(random,.17,{520,690,610}),ear-7,-33.5,-.05,.004)

    -- 2. On the belt.
    local three = ON("shot.three.start")
    cloth(three-1,-36,.3,.1)
    put(squeak(random,.24,{430,390,520,450}),three+4,-36,-.05,.004)
    put(creak(random,.30,26,44,1.0),ON("word.letgo.go"),-35,.04,.004)

    -- 3. The counter, the chime and the badge.
    cloth(ON("shot.trio.start"),-38,.25,.1)
    local flip = ON("shot.board.start")+7
    for i,v in ipairs{{0,659.26},{13,523.25}} do
        local t = a.clock(1.25)
        local x = (a.sin(T*v[2]*t)+.26*a.sin(T*v[2]*2*t)+.12*a.sin(T*v[2]*3.01*t))*a.exp(-4.1*t)*a.minimum(1,t*180)
        s.add("atmosphere",x,{frame=flip+v[1],db=-30,pan=.05,fade=.004})
        s.add("atmosphere",a.filt(x,300,1900),{frame=flip+v[1],offset=4100,db=-39,pan=-.3,fade=.01})
    end
    for i=0,3 do s.fx("click",{at=flip-3+i,db=-37,pan=.03,seed=5810+i}) end
    s.fx("knock",{at=ON("shot.badge.start")+10,db=-31,pan=-.12,seconds=.12,seed=5815})
    cloth(ON("shot.badge.start"),-37,.3,-.1)

    -- 4. The screen goes round and stops.
    local screen = ON("shot.screen.start")
    cloth(screen-3,-35,.3,-.1)
    put(creak(random,.44,40,74,.72),screen+2,-31,.02,.006)
    s.fx("knock",{at=screen+16,db=-28.5,seconds=.14,seed=5820})
    motor(ON("shot.plate2.start"),ON("shot.weight.start"),-47,.25,.03)

    -- 5. What he noticed, and what he goons with.
    local weight = ON("shot.weight.start")
    cloth(weight-2,-35,.34,.1)
    put(squeak(random,.15,{600,720}),weight+5,-35,-.02,.004)
    local drop = ON("shot.sweat.start")
    put(squeak(random,.52,{880,840,760,690}),drop+24,-41.5,.03,.03)
    cloth(ON("shot.goon.start")-1,-35,.36,.1)
    cloth(ON("shot.goon.start")+93,-40,.2,.1)
    local lift = ON("line.thisone.start")
    cloth(lift-9,-34,.34,.08)
    put(squeak(random,.18,{470,560,520}),lift-6,-34,.02,.004)

    -- 6. Nothing. Then the plastic, one slip at a time.
    local head = ON("shot.head.start")
    for _,v in ipairs{{7,.40,9,17,-32.5},{19,.46,12,24,-29.5},{33,.52,15,34,-27}} do
        put(creak(random,v[2],v[3],v[4],1.0),head+v[1],v[5],-.05,.004)
    end
    put(squeak(random,.20,{395,430,415}),head+21,-37,-.05,.012)
    put(squeak(random,.38,{400,470,540,505}),head+35,-33.5,-.05,.014)

    -- 7. She pulls, he doesn't.
    local tug = ON("shot.tug.start")
    put(squeak(random,.34,{430,760,900,640}),tug+2,-29,-.08,.004)
    cloth(tug+2,-32,.45,0)
    s.fx("knock",{at=tug+17,db=-27.5,seconds=.14,pan=.04,seed=5830})
    put(squeak(random,.12,{820,700}),tug+17,-31,.04,.003)
    for i=0,6 do
        local f = tug+13+15*i
        if f<ON("shot.cuff.start")-3 then
            local soft = b.speaking(s.events,f+3) and -36.5 or -32
            put(creak(random,.36,28+2*i,52+3*i,.96+.03*i),f,soft,-.08,.005)
            if i%2==1 then put(squeak(random,.20,{560+20*i,720+15*i,610}),f+5,soft-1.5,-.1,.005) end
        end
    end
    local cuff = ON("shot.cuff.start")
    for i,c in ipairs(b.CLICK) do
        for k=0,3 do put(ring(random,.05,3350+140*k,90),cuff+c-3,-34+1.2*k,-.05+.1*i,.0008,k*1150) end
        put(ring(random,.34,i==1 and 2480 or 2210,19),cuff+c,-27.5,-.05+.1*i,.0008)
        s.fx("latch",{at=cuff+c,db=-28.5,seconds=.14,pan=-.05+.1*i})
    end
    put(creak(random,.30,34,56,1.05),cuff+8,-35,-.08,.005)
    local bag = ON("shot.bag.start")
    s.fx("latch",{at=bag+1,db=-27,seconds=.16,pan=-.02})
    put(creak(random,.22,34,48,.60),bag+2,-34,0,.005)
    s.fx("paper",{at=bag+12,db=-31,seconds=.55,pan=-.08})
    local lost = ON("shot.lost.start")
    put(squeak(random,.16,{640,760}),lost-1,-34,.03,.004)
    cloth(lost-3,-36,.3,.05)

    -- 8. Outside. The bass lands as the car clears Gus.
    local clear = b.CLEAR()
    s.fx("traffic",{at=out,db=-43,seed=5840})
    s.engine({at=out,leave="line.rhyme.end-3",db=-35,heard="muffled",["then"]={{"shot.kerb.start","full",-30.5,3}}})
    s.radio("music/skyline_car.mp3",{at=out,start=mix.BASS-(clear-out)/30,db=-29,under=.62,heard="near",pan=.04,fade=.05,["then"]={{clear-1,"full",-19.6,1}}})
    s.fx("latch",{at=out+3,db=-31,seconds=.14,pan=-.1})
    local up = ON("word.rhyme.this")
    put(squeak(random,.18,{500,640,600}),up-5,-35,-.02,.004)
    cloth(up-7,-36,.3,.05)
    for i,v in ipairs{{6,-36},{17,-37},{29,-38}} do
        for k=0,2 do put(ring(random,.10,2900+430*k,46),clear+v[1],v[2]-k,.0,.001,k*1300+i*170) end
    end
    put(creak(random,.42,26,46,1.0),clear+13,-34,-.1,.006)
    for i=0,7 do s.fx("knock",{at=clear-7+math.floor(3.2*i+.24*i*i),db=-39-.5*i,pan=-.25+.05*i,seconds=.07,seed=5850+i}) end
end

return mix
