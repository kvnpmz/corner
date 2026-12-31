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
--- Given the strand in his right hand, when Gus sits, then his pinch and wrist clear the seat backs.
function checks.test_strand(play)
    local high,frame=0,0
    for f=0,1711 do
        if f>=1661 or (f%6==0 and f<1524) then
            local p=play.pose("G",f).P
            local w=p["wrist.R"]
            local k=p["finger3-1.R"]
            if f>=1661 then
                assert(abs(w.x)<.085 and abs(k.x)<.062 and w.z<-.62,
                    "Keep Gus's hand in the gap between the seats at frame "..f)
            end
            local a=deg(acos(clip(dot(norm(w-p["lowerarm01.R"]),norm(k-w)),-1,1)))
            if a>high then high,frame=a,f end
        end
    end
    local report=string.format("Gus's wrist reaches %.1f degrees at frame %d",high,frame)
    assert(high<55,report)
    return "PASS "..report..". His hand clears the seats."
end
return checks
