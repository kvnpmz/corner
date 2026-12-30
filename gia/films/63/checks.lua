local d=require("house.drawing")
local b=require("blocking")
local room=require("room")
local checks={
    cast=ordered{"M","shirt","G","shirt","K",{module="keith"},"R",{module="keith"}},
    hidden={
        page="The insert is framed on the holes just below the first question. Only Gus's mouth is above it.",
        writes="Only Gus's pen hand and his page are in the picture.",
        inside="The open lunch box fills the frame.",
        open="Profiles at opposite edges of the table, with Keith small at the far end.",
        copy="Wide view down the table so we see Keith put up his hand between them.",
        car="Gus is seen through the tinted windshield, below Marv's shadow.",
        dawn="The locked view through the glass now includes the audience above the car."
    },
    principal={mirror="M",rhyme="M"},
    silence={{"music",0,"shot.desk.start"},{"music","shot.dawn.start"},{"dialogue","line.rhyme.end"}},
    audible={{"music","shot.desk.start","shot.dawn.start"}},
    lands={{"foley","moment.bang"}},
    match={0,663,1185,1302,1639,1764}
}

function checks.floor(k,f,info)
    if k=="G" and f>=when("shot.car.start") then return info.car+b.car(f).pos[2] end
    return 0
end

--- Given the latched lunch box, when he guesses, then leave the door untouched until the single shot.
function checks.test_handle(play)
    local bang=when("moment.bang")
    local o,R=b.pistol(bang)
    local muzzle,way=o+R*b.MUZZLE,R*vec(1,0,0)
    local function clear(q)
        local v=q-muzzle
        return length(v-way*math.max(0,dot(v,way)))
    end
    local miss=clear(room.HANDLE+vec(.055,0,0))
    assert(miss<.025,"Barrel misses the brass by "..miss)
    local gap=3
    for _,key in ipairs{"M","K"} do
        local p=play.pose(key,bang).P
        for _,joint in ipairs{"head","neck01","spine01","root","wrist.L","wrist.R"} do
            gap=math.min(gap,clear(p[joint]))
        end
    end
    assert(gap>.15,"Shot too close to somebody at "..gap)
    assert(bang-when("line.ten.end")>=36,"Allow time for 10 minutes to pass without comment")
    return string.format("PASS shot within %.1f mm of the handle and %.0f mm clear of both men at frame %d",1000*miss,1000*gap,bang)
end

--- Given Keith's routine, when Marv reaches the interview, then his lid follows the same arc and the rhyme is over.
function checks.test_copy(play)
    local start=when("shot.desk.start")
    for t=0,17 do
        assert(b.lid(when("line.where.end")+3+t)==b.lid(start+1+t),"Marv misses Keith's timing")
        assert(b.lid(when("line.ten.start")+t)==0,"Keith can look up his last answer")
    end
    assert(play.events[#play.events].id=="rhyme" and when("line.rhyme.end")<start,"Marv must have the last word")
    return "PASS the first and last peeks match, Keith guesses with the lid closed and the ending has no speech"
end

return checks
