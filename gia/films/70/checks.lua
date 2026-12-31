local d=require("house.drawing")
local checks={
 cast=ordered{"M","shirt","G","shirt"},
 lands={{"foley","moment.paws"},{"foley","moment.collar"},{"foley","moment.buckle"}},
 audible={{"music","shot.driver.start","shot.exhibit.start"}},
 silence={{"dialogue","shot.middle.start"}},
 match={0,58,99,201,381,810,1068,1085,1233,1248,1264,1291,1375,1540,1591,1669,1711}
}
function checks.floor(k,f,info)
    if k=="M" or f>=1661 then return info.car end
    return 0
end
function checks.crossings(f,people)
    if people.M and people.G then return {{"Driver",people.M.mesh,"Partner",people.G.mesh}} end
    return {}
end
--- Given the resignation, when Daisy is called, then the viewer gets the jump before Gus supplies the answer.
function checks.test_daisy(play)
    local lines={}
    for _,e in ipairs(play.events) do lines[e.id]=e end
    assert(lines.split.start<4 and lines.hair["end"]<300 and lines.move.text:find("goon"))
    assert(lines.meet["end"]<lines.call.start)
    assert(when("shot.arrive.start")>lines.call["end"])
    assert(play.shot(when("moment.paws")).id=="arrive" and when("moment.collar")<lines.dog.start-12)
    assert(play.shot(lines.front.start).id=="claim")
    assert(play.events[#play.events].id=="back" and lines.bust.text:find("Cadillac") and lines.back.text:find("hair. Get in the back."))
    assert(lines.back["end"]<when("shot.middle.start"))
    return "PASS The command precedes both paws. Daisy settles before Gus names the new partner. The back seat follows Marv's last word."
end
return checks
