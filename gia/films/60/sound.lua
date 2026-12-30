--- Skyline on the coupe's radio until the shot, then nothing but air until it comes back for the last picture.
local a = require("house.audio")
local b = require("blocking")
local mix = {gain=.5}
local T = 2*pi
local side = {M=-.05,G=.06,B=0}
local soft = {happens=-18.2,deliver=-18.8,million=-17.0,cleaned=-17.0,showme=-17.2,neither=-17.9}

function mix.levels(e)
    return {db=soft[e.id] or -17.5,pan=side[e.speaker] or 0,fade=.0018}
end

--- Gus gets a little more edge so that he and Barbara don't blur, and Barbara keeps his chest.
function mix.process(e,x)
    local y = a.speech(x)
    if e.speaker=="G" then y = .90*y+.55*a.filt(y,2400,7200) end
    if e.speaker=="B" then y = .86*y+.34*a.filt(y,95,230)+.42*a.filt(y,1500,4200) end
    local limit = 4.7*a.std(y)
    local peak = a.peak(a.abs(y),501)
    return y*a.gaussian(a.minimum(1,limit/a.maximum(peak,.00001)),67)
end

--- One quick answer from the houses across the road.
function mix.reflection(s,e,x)
    local wall = a.filt(x,210,2600)
    for _,v in ipairs{{2310,.30,-42},{4120,-.24,-47}} do
        s.add("atmosphere",wall,{line=e.id,offset=v[1],pan=v[2],db=v[3],fade=.004})
    end
end

function mix.design(s)
    local random = rng(6060)
    local function foley(x,f,db,pan,fade) s.add("foley",x,{frame=f,db=db,pan=pan or 0,fade=fade or .003}) end
    local bang = b.at("moment.bang")

    local later,away = b.at("shot.villa.start"),b.at("shot.away.start")
    s.fx("traffic",{at=0,["until"]=later,db=-49})
    local day = a.clock(later/30)
    s.add("atmosphere",a.air(random,#day,120,620)*(1+.35*a.sin(T*.11*day)),{frame=0,db=-52,fade=.02})
    for _,v in ipairs{{22,.7},{62,-.6},{148,.5},{262,-.7},{351,.6},{470,.7},{548,-.5},{676,.6},{806,-.7},{880,.5},{1002,-.6},{1258,.6},{1300,-.6},{1371,.7}} do
        local t = a.clock(.42)
        local note = 0
        local hz = random:uniform(3300,4600)
        for i=0,random:choice{1,2,3} do
            local u = a.maximum(0,t-.095*i)
            note = note+a.sin(T*(hz*u+5200*u*u))*a.sin(T*.5*a.clip(u/.075,0,1))^2
        end
        s.add("atmosphere",note,{frame=v[1],db=-47,pan=v[2],fade=.004})
    end
    local dusk = a.clock((s.samples/1600-later)/30)
    s.add("atmosphere",a.air(random,#dusk,130,700),{frame=later,db=-53,fade=.02})
    local pulse = a.clip(a.sin(T*31*dusk),0,1)*a.clip(3*a.sin(T*1.65*dusk),0,1)
    s.add("atmosphere",pulse*a.sin(T*4350*dusk),{frame=later,db=-50,pan=.45,fade=.05})
    s.add("atmosphere",a.clip(a.sin(T*27*dusk),0,1)*a.clip(3*a.sin(T*1.31*dusk+1.1),0,1)*a.sin(T*3910*dusk),{frame=later,db=-54,pan=-.55,fade=.05})

    s.radio("skyline_car.mp3",{at=0,["until"]=bang,start=57-bang/30,heard="near",db=-31,under=.60,pan=.16,fade=.004,
        ["then"]={{b.at("shot.gold.start"),"near",-29.5,14},{b.at("shot.whisper.start")+34,"near",-27.4,40}}})
    s.radio("skyline_car.mp3",{at=away,start=57.5,heard="full",db=-22.7,under=1,fade=.012})

    local function blip(f,db)
        local t = a.clock(.11)
        foley((a.sin(T*1870*t)+.30*a.sin(T*3740*t))*a.exp(-26*t),f,db,.10,.002)
    end
    local seen = {}
    for _,f in ipairs(b.blips()) do
        local shot = b.shot(f)
        blip(f,shot=="neither" and -36 or shot=="tuck" and seen.tuck and -41 or -28.5)
        seen[shot] = true
    end
    s.fx("cloth",{at="line.tracker.start+4",db=-37,seconds=.45})
    s.fx("knock",{at="line.tracker.start+23",db=-40})

    local arrive,stop = b.at("shot.car.start"),b.at("shot.car.end")+6
    local t = a.clock((stop-arrive)/30)
    local long = (stop-arrive)/30
    local swell = a.sin(T*.25*a.clip(t/(.55*long),0,1))^1.6*(1-.72*a.clip((t-.62*long)/(.38*long),0,1))
    local turn = T*a.cumsum(46-13*t/long)/a.rate
    local motor = a.sin(turn)+.55*a.sin(2*turn+.4)+.35*a.sin(3.02*turn)+.20*a.sin(5.1*turn)
    foley(motor*swell,arrive,-31,-.10,.03)
    foley(a.air(random,#t,240,1500)*swell*(1+.4*a.sin(T*11*t)),arrive,-35,-.10,.03)
    s.fx("latch",{at="shot.pov.start-10",db=-30,pan=-.15})
    s.fx("door",{at="shot.pov.start+30",db=-28,pan=-.18})
    local function creak(f,hz,seconds,db,pan)
        local u = a.clock(seconds)
        local p = T*a.cumsum(hz*(.80+.24*a.sin(u*7.3))*(1+.026*a.sin(u*271)))/a.rate
        foley((a.sin(p)+.42*a.sin(1.99*p)+.26*a.air(random,#u,380,1900))*a.sin(pi*u/seconds)^2,f,db,pan,.004)
    end
    creak("shot.pov.start+10",148,.62,-34,-.15)
    foley(a.shoe(random,"M",62),"shot.pov.start+20",-31,-.12)

    local rub = a.clock(1.62)
    foley(a.air(random,#rub,820,3600)*a.sin(pi*rub/1.62)^.8*(.7+.3*a.sin(T*17*rub+2*a.sin(T*2.3*rub))),"shot.finger.start+2",-34,.10,.02)
    s.fx("cloth",{at="shot.inspect.start+4",db=-38,seconds=.5})
    s.fx("cloth",{at="shot.bottle.start+3",db=-31,seconds=.34,pan=-.08})
    s.fx("cloth",{at="shot.bottle.start+13",db=-32,seconds=.30,pan=-.08})
    creak("line.bottle.start-16",203,.50,-37,-.05)
    s.fx("cloth",{at="line.onhands.start-8",db=-35,seconds=.36,pan=.10})

    s.fx("paper",{at="shot.offer.start+4",db=-30,seconds=.40,pan=.10})
    s.fx("cloth",{at="shot.offer.start+20",db=-37,seconds=.40,pan=.14})
    s.fx("knock",{at="shot.offer.start+33",db=-34,pan=.18})

    s.fx("cloth",{at="shot.gold.start+1",db=-31,seconds=.46,pan=-.12})
    local ring = a.clock(.52)
    foley((a.sin(T*2310*ring)+.5*a.sin(T*3877*ring)+.34*a.sin(T*5420*ring))*a.exp(-13*ring),"shot.gold.start+16",-35,-.12,.001)
    s.fx("latch",{at="shot.gold.start+16",db=-30,seconds=.2,pan=-.12})
    s.fx("cloth",{at="shot.whisper.start+12",db=-34,seconds=.75,pan=-.08})

    local start,stop2 = b.at("shot.whisper.start")+37,bang-7
    local n = (stop2-start)*1600
    local breath = 0
    for _,v in ipairs{{"give",0,900,2100,.55},{"teach",3,2100,4200,.95},{"wanted",5,4200,8600,.80}} do
        local from = b.at("line."..(v[1]=="wanted" and "hands" or v[1])..".start")+v[2]
        local said = a.channel(a.slice(s.stem("dialogue"),from*1600,from*1600+40*1600),1)
        local shape = a.gaussian(a.abs(a.filt(said,v[3]*.6,v[4])),410)
        local one = a.concat(shape,a.shift(shape,7300),shape)
        breath = breath+v[5]*a.norm(a.air(random,n,v[3],v[4])*a.slice(one,0,n),-24)
    end
    local w = a.time(breath)
    foley(breath*a.interp(w,{0,.08,(n/a.rate)-.12,n/a.rate},{0,1,1,0}),start,-32.5,-.02,.02)

    local shot = a.slice(a.raw("marv_pistol/sync.wav"),30*1600,48*1600)
    foley(shot,bang,-21.8,-.10,.002)
    for _,v in ipairs{{4,.35,-33},{8,-.40,-38},{13,.25,-43}} do
        s.add("atmosphere",a.filt(shot,150,1900),{frame=bang+v[1],db=v[3],pan=v[2],fade=.004})
    end
    local pop = a.clock(.22)
    foley((a.sin(T*(150*pop-190*pop*pop))+.7*a.air(random,#pop,300,2600))*a.exp(-24*pop),bang+1,-25,-.16,.001)

    local d = 74/30
    local h = a.clock(d)
    local u = h/d
    local bright,middle,low = a.air(random,#h,4300,10500),a.air(random,#h,1900,4600),a.air(random,#h,800,2100)
    local gust = 1+a.clip(5*(u-.62),0,1)*.75*a.sin(T*(15*h-1.9*h*h))
    local hiss = (bright*a.interp(u,{0,.5,1},{1,.42,.06})+middle*a.interp(u,{0,.45,1},{.55,.85,.34})+low*a.interp(u,{0,.6,1},{.12,.42,.62}))*gust
    foley(hiss*a.interp(u,{0,.02,.35,.8,.96,1},{0,1,.72,.42,.20,0}),bang+2,-28.2,-.18,.004)
    foley(a.sin(T*(1280*h-205*h*h))*a.interp(u,{0,.12,.6,.94,1},{0,.6,1,.4,0})*(1+.2*a.sin(T*6.2*h)),bang+2,-41,-.18,.01)
    creak(bang+17,171,.72,-34,-.20)
    creak(bang+47,133,.80,-35,-.20)
    foley(a.shoe(random,"M",48),bang+73,-33,-.20)

    local flutter = a.clock(1.15)
    foley(a.air(random,#flutter,700,3300)*a.clip(a.sin(T*11.5*flutter)+.55*a.sin(T*13.7*flutter+1),0,2)*a.exp(-3.1*flutter),bang+4,-40,.18,.01)

    s.fx("cloth",{at="line.happens.end+3",db=-32,seconds=.5,pan=-.10})
    s.fx("cloth",{at="shot.deliver.start+9",db=-37,seconds=.4})
    s.fx("cloth",{at="line.deliver.start-7",db=-37,seconds=.5})

    local roll = a.clock(1.30)
    local slow = a.interp(roll,{0,.9,1.14,1.30},{1,.45,.10,0})
    foley(a.air(random,#roll,170,1100)*slow*(1+.3*a.sin(T*9*roll)),later,-33,-.20,.01)
    s.engine({at=later-14,["until"]="shot.villa.start+38",db=-36,fade=.09})
    s.fx("click",{at="shot.villa.start+38",db=-36,pan=-.12})
    s.fx("cloth",{at="shot.neither.start+3",db=-42,seconds=.35})
    s.fx("paper",{at="shot.free.start+6",db=-41,seconds=.50,pan=.15})
    creak("shot.free.start+3",518,.55,-43,.18)
    s.fx("cloth",{at="shot.roof.start+13",db=-38,seconds=.4,pan=.08})

    s.engine({at=away-20,leave=away,db=-34,fade=.02})
    creak("shot.away.start+6",236,.40,-36,.08)
    creak("shot.away.start+30",211,.40,-39,.06)
end

return mix
