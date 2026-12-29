local b = require("blocking")
local d = require("house.drawing")
local checks = {
    cast = {
        C={adapter="women",seed=5301,band="a9142a",locks_tint={3.18,2.4,1.73},dress=true},
        F={adapter="women",seed=5302,band="185cd3",dress=true}
    },
    silence = {{"dialogue","line.date.end",null}},
    hidden = {
        desk="Seated in profile beyond the mouse and his raised shoes.",
        log="Over his shoulder, only the paper and fingertip matter.",
        mouse="Marv's finger and mouse in extreme closeup.",
        draw="The gun and his eyes are in profile.",
        size="The scale of two men relative to the display.",
        passenger="We see the passenger from outside as she ducks into the car."
    }
}

function checks.floor(k,f,xyz)
    if (1480<=f and f<1550) or (k=="C" and 1433<=f and f<1480) then return xyz.car end
    return 0
end

--- Check who speaks, the rhyme, the offer and the approaching profile.
function checks.check(play)
    local lines,cast = {},{}
    for _,e in ipairs(play.events) do
        assert(e.speaker=="G" or e.speaker=="M","unexpected voice "..e.speaker)
        cast[e.speaker]=true
        lines[e.id]=e.text
    end
    assert(cast.G and cast.M and lines.trust=="It's called trust, Gus.","trust")
    assert(when("line.password.end")<when("line.trust.start") and when("line.trust.start")<when("line.trust.end")
        and when("line.trust.end")<=when("line.meet.start"),"password before trust")
    local ending = {
        {"G","hacker","That's the hacker."},
        {"M","fate","You call her a hacker. I call it fate."},
        {"M","date","First time gooning ever got me a date."}
    }
    for i,expected in ipairs(ending) do
        local e = play.events[#play.events-3+i]
        assert(e.speaker==expected[1] and e.id==expected[2] and e.text==expected[3],expected[2])
    end
    assert(when("line.fate.end")<when("line.date.start") and when("line.date.start")<when("line.date.end")
        and when("line.date.end")<when("moment.shut"),"the door closes after the rhyme")
    local profiles = b.profile(0)
    for _,f in ipairs(b.CHANGE) do profiles=profiles..b.profile(f) end
    assert(profiles=="4321HF","profile order")
    assert(when("line.nobody.end")<when("moment.here") and when("moment.here")<when("shot.wave.start"),"arrival")
end

--- Stay on the paper while following the rows of the click log.
function checks.test_report(play)
    local ops = require("operations")
    local count, worst = 0, 0
    for _,f in ipairs{451,461,478,490,506} do
        local p = play.pose("G",f)
        local o,r = ops.paper(f)
        local u = r.T*(d.grip(p,"R",{2})-o)
        local miss = length(u-{.068,ops.list_y(f),.008})
        assert(miss<.003,"index at "..f)
        count, worst = count+1, math.max(worst,miss)
    end
    return string.format("PASS click log, %d finger positions, largest gap %.3f mm",count,1000*worst)
end

--- Keep both wrists on the grip and the muzzle in line with the close button.
function checks.test_button(play)
    local hit = when("moment.bang")
    local count, worst, error = 0, 0
    assert(when("moment.click")<hit and hit<when("line.twice.start"),"shot after click")
    assert(when("shot.button.start")<hit and hit<when("shot.hole.start"),"shot before hole")
    for f=623,732 do
        assert(b.profile(f)=="3","three miles at "..f)
        for _,k in ipairs(play.shot(f).visible) do assert(k=="M","only Marv at "..f) end
    end
    for f=hit-6,hit+3 do
        local p = play.pose("M",f)
        local o,r = b.prop("pistol",f)
        for side,spot in pairs{R=b.GRIP,L={-.17,-.044,-.083}} do
            local miss = length(o+r*spot-p.P["wrist."..side])
            assert(miss<.002,side.." wrist at "..f)
            count, worst = count+1, math.max(worst,miss)
        end
        if f==hit then
            local delta = b.TARGET-(o+r*b.MUZZLE)
            local aim = r:col(1)
            error = length(cross(delta,aim))
            assert(dot(delta,aim)>.27 and error<.001,"muzzle")
        end
    end
    for _,f in ipairs{175,758,1654} do
        local o = b.prop("pistol",f)
        for i=1,3 do assert(abs(o[i]-b.REST[i])<=1e-8+1e-5*abs(b.REST[i]),"holster at "..f) end
    end
    return string.format("PASS close button, %d wrist samples, gap %.3f mm at most, aim within %.3f mm on frame %d",count,1000*worst,1000*error,hit)
end

--- Keep the linked arms together and type each of the eight dots on screen.
function checks.test_choice(play)
    for _,f in ipairs{1366,1377,1392,1405} do
        local p,q = play.pose("M",f),play.pose("C",f)
        local elbow = .42*p.P["wrist.L"]+.58*p.P["lowerarm01.L"]
        assert(length(d.grip(q,"R")-elbow)<.09,"elbow at "..f)
    end
    assert(b.door(1434)>54 and b.door(1478)==0,"coupe door")
    assert(when("line.date.end")<when("moment.olga") and when("moment.olga")<when("shot.type.start")
        and when("shot.type.start")<b.KEYS[1],"Olga")
    assert(#b.KEYS==8 and b.KEYS[1]==when("moment.first") and b.KEYS[#b.KEYS]==when("moment.last"),"password")
    for _,f in ipairs(b.KEYS) do
        local key = d.grip(play.pose("G",f),"R",{2})
        assert(.068<key.x and key.x<.41 and abs(key.y-.785)<.005 and .399<key.z and key.z<.539,"key at "..f)
    end
    local hold = play.N-b.KEYS[#b.KEYS]
    assert(hold==13,"hold after the last key")
    return string.format("PASS linked arms, door and Olga, %d keys followed by a %d frame hold",#b.KEYS,hold)
end

--- Follow the radio outside and verify the two matching computer errors.
function checks.check_stems(events,s)
    local music = s.stem("music")
    local first = s.slice(music,0,when("moment.shut")*1600)
    assert(s.min(first)==0 and s.max(first)==0,"radio before the door closes")
    assert(s.std(s.slice(music,1490*1600,1540*1600))>.025,"radio in the street")
    local late = s.std(s.slice(music,1724*1600,1773*1600))
    assert(0<late and late<.02,"radio back inside")
    local effects = s.stem("foley")
    local function bonk(f)
        local x = s.channel(s.slice(effects,f*1600+700,f*1600+6700),1)
        return (x-s.mean(x))/s.std(x)
    end
    assert(s.mean(bonk(645)*bonk(717))>.96,"the click and the shot give the same error")
end

return checks
