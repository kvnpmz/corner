local a = require("house.audio")
local sound = {gain=.65}
local pan = {M=.04,G=-.045,R=-.065}

function sound.levels(e)
    return {pan=pan[e.speaker]}
end

--- Catch the radio from outside, dry up under the reply and cut to the other record after the slam.
function sound.design(s)
    local random = rng(470047)
    local slam = when("shot.exit.start")+13
    s.add("music",a.raw("skyline_car.mp3"),{frame=slam+3,db=-24.6,fade=.055})
    s.fx("room",{db=-51})
    s.fx("traffic",{db=-42,fade=.18})
    local t = a.clock(1.47)
    local d = 2*math.pi*(648*t+96*a.sin(t*3.1))
    s.add("atmosphere",a.filt((a.sin(d)+.24*a.sin(2*d))*a.exp(-2.9*t),340,1800),{db=-37,fade=.09,pan=.21})
    local function puff(at,db,lo,hi,hz,decay,p)
        local t = a.clock(decay*6)
        local air = a.air(random,#t,lo,hi)
        local body = a.sin(2*math.pi*hz*t)*(1+.4*a.sin(t*86))
        s.add("foley",(.78*body+.66*air)*a.exp(-t/decay),{frame=at,db=db,pan=p,fade=.0017})
    end
    s.fx("paper",{at=16,db=-35,seconds=.39,pan=.09})
    s.fx("cloth",{at=25,db=-34,seconds=.29,pan=.09})
    puff(53,-41,600,4300,1421,.038,-.12)
    s.fx("cloth",{at=60,db=-35,seconds=.32})
    puff(69,-31,130,1383,225,.049,.08)
    for _,f in ipairs{89,104,118} do puff(f,-36,122,660,102,.066,.13) end
    local offer = when("line.welcome.end-6")
    local hands,goon = when("line.hands.start"),when("line.gooning.start")
    local rhyme,reply = when("line.rhyme.end"),when("line.you.start")
    for _,f in ipairs{242,303,offer-26,offer,when("line.today.start+26"),goon+8,rhyme-18} do
        s.fx("paper",{at=f,db=f==offer and -34 or -39,seconds=.44,pan=-.09})
    end
    s.fx("paper",{at=hands+24,db=-47,seconds=.44,pan=-.09})
    s.fx("cloth",{at=hands+40,db=-49,seconds=.51})
    puff(reply+15,-34,405,4358,511,.039,-.15)
    puff(reply+18,-35,115,1126,145,.057,-.15)
    s.fx("cloth",{at=reply+13,db=-38,seconds=.55,pan=-.1})
    puff(slam,-25,108,1622,94,.069,-.04)
    puff(slam+1,-28,78,339,68,.12,-.04)
    puff(slam+1,-35,757,4257,603,.058,-.04)
    t = a.clock((s.samples//1600-slam)/30)
    local p = 2*math.pi*(61*t+30*t*t)
    local x = .48*a.sin(p)+a.sin(2*p)+.36*a.sin(3*p)+.46*a.air(random,#t,100,440)
    s.add("atmosphere",x/(1+1.7*(t-.6)^2),{frame=slam,db=-32,fade=.145,pan=.17})
    local radio = a.slice(a.raw("neon_drive.wav"),0,reply*1600)
    local frames = a.linspace(0,(#radio-1)/1600,#radio)
    local ramp = a.interp(frames,{0,13,24,46,53,70,89,hands-14,hands,goon-6,goon+5,rhyme-31,reply-2},
        {1.91,1.68,1,1,.54,.54,1,1,.61,.61,1,1,0})
    s.add("music",a.filt(radio,184,4730)*ramp,{db=-34,fade=.036,pan=-.12})
end

return sound
