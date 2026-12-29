local checks = {
    floor = function(key, frame, shoes) return frame >= 1724 and shoes.car or 0 end,
    hidden = {
        poised = "The spout above the fern, before the interruption.",
        echo = "Phone and knob in profile as Gus turns his head.",
        bell = "Both ends of the call in one profile.",
        busy = "Watch the two ends of the call in profile.",
        paris = "Side angle pairs Gus and the door.",
        orders = "Wide view of both hands on the approach.",
        speaker = "Follow the thumb and screen down into his pocket.",
        ride = "Car pulls away into the street behind the windshield.",
        shoe = "Only the shoe and the can precede Gus.",
        iron = "Insert on the base of the can, just off the fabric.",
        count = "Gus counts floorboards with his shoe.",
        draw = "Profile of the draw under the pocket.",
        heel = "Heel landing on the knot.",
        knock = "Only the tin spout and the door are in focus.",
        man = "Profile tilts off his face to the holster on the word gun.",
        back = "Repeat the long step in the same frame.",
        drink = "The spout and fern, through the curtain.",
        lift = "Match the pot to the passenger seat."
    },
    silence = {{"music","moment.off","moment.on"},{"dialogue","line.home.end",null}},
    match = {212,620,621,665,854,985,995,1544,1693,1707}
}

local function across(v)
    return math.sqrt(v.x*v.x + v.z*v.z)
end

--- Keep Marv behind the door, the blackouts on their words and the knocks inside the pause.
function checks.check(play)
    local b = require("blocking")
    local last = play.events[#play.events]
    assert(play.N == b.END and last.id == "home" and last.speaker == "M", "home must end the call")
    assert(when("line.denial.end") < b.OFF and b.OFF < when("line.there.start"), "lights off")
    assert(when("line.home.end") < b.SIGN and b.SIGN < b.ON and b.ON < b.BELT and b.BELT < b.DRIVE, "door reveal")
    for _,shot in ipairs(play.shots) do
        for _,key in ipairs(shot.visible) do assert(key ~= "M", "Marv in " .. shot.id) end
    end
    checks.speaker(play)
    checks.draw(play)
    checks.carry(play)
    assert(when("line.twice.end") < b.TAPS[1] and b.TAPS[1] < b.TAPS[2] and b.TAPS[2] < when("line.hang.start"), "knocks")
end

--- Leave a narrow gap under the can and change to speaker on the thumb press.
function checks.speaker(play)
    local st = require("set")
    local d = require("house.drawing")
    local gap = math.huge
    for f=192,240 do
        gap = math.min(gap, st.can(play.pose("G",f),f).y - .224 - .784)
    end
    assert(.024 <= gap and gap <= .030, "ironing board gap " .. gap)
    local p = play.pose("G",665)
    local o,r = st.cell(p,665)
    local thumb = (d.grip(p,"R",{1}) - o)*r
    assert(length(thumb - {0,.008,-.015}) < .012, "speaker")
    for f=655,687 do
        p = play.pose("G",f)
        local wrist = p.P["wrist.R"]
        local axis = norm(wrist - p.P["lowerarm01.R"])
        local lens = play.lens(f) - wrist
        assert(math.abs(dot(axis,lens))/length(lens) < .5, "cuff faces camera at " .. f)
        assert(dot(axis,d.hand_axes(p,"R")) > .4, "folded phone hand at " .. f)
    end
end

--- Keep the bore down, the wrist off the phone and both soles away from the muzzle.
function checks.draw(play)
    local st = require("set")
    local b = require("blocking")
    local apt = require("apartment")
    local prop = require("things")
    local muzzle = require("house.drawing").muzzle()
    for f=700,1285 do
        local p = play.pose("G",f)
        local o,r,w = st.pistol(p,f)
        local tip = o + r*muzzle
        local bore = r:col(1)
        assert(math.abs(bore.x) <= 1e-9 and math.abs(bore.y+1) <= 1e-5+1e-9 and math.abs(bore.z) <= 1e-9 and tip.y > .42, "bore at " .. f)
        if f >= 703 then assert(length(p.P["wrist.R"]-w) < .002, "pistol at " .. f) end
        assert(length(st.cell(p,f) - p.P["wrist.R"]) > .28, "phone at " .. f)
        if f >= 720 and f <= 1262 then
            for _,side in ipairs{"L","R"} do
                local center = p.P["foot."..side] + p.R["foot."..side]*{0,-.092,.065}
                assert(across(center-tip) > .113, "sole " .. side .. " at " .. f)
            end
        end
        if f >= 968 and f <= 1004 then
            local a,turn = st.can(p,f)
            local depth = (a+turn*prop.TIP).z - apt.DOOR - .0215
            assert(depth >= -.0001 and (depth < .001) == (f == b.TAPS[1] or f == b.TAPS[2]), "tap at " .. f .. " depth " .. depth)
        end
    end
end

--- Check the can handle, both long steps, the planted heel and the grip on the pot.
function checks.carry(play)
    local st = require("set")
    local d = require("house.drawing")
    local apt = require("apartment")
    local b = require("blocking")
    for _,f in ipairs{10,32,215,343,520,620,655,688,703,718,740,824,854,895,985,995,1100,1268,1284,1570,1615,1643} do
        local p = play.pose("G",f)
        assert(length(d.grip(p,"L")-st.can(p,f)) < .002, "handle at " .. f)
    end
    for _,span in ipairs{{332,353},{1555,1578}} do
        local low = math.huge
        for f=span[1],span[2] do
            local foot = play.pose("G",f).P["foot.R"]
            if f == span[1] then assert(foot.z < .125, "start of step at " .. f) end
            if f == span[2] then assert(foot.z > .73, "end of step at " .. f) end
            if foot.z > .42 and foot.z < .63 then low = math.min(low,foot.y) end
        end
        assert(low > .203 and low < math.huge, "foot over knot at " .. span[1])
    end
    local heel = play.pose("G",b.HEEL).P["foot.L"]
    assert(across(heel - apt.KNOT) < .025 and math.abs(heel.y-.092) < .001, "heel")
    for f=1657,1675 do
        local p = play.pose("G",f)
        for side,s in pairs{L=1,R=-1} do
            assert(length(d.grip(p,side) - st.pot(f) - {s*.117,.067,0}) < .002, "pot at " .. f .. " in " .. side)
        end
    end
end

return checks
