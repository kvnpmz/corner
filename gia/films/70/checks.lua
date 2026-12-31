local d=require("house.drawing")
local r=require("sprint")
local checks={
 cast=ordered{"M","shirt","G","shirt"},
 lands={{"foley","moment.paws"},{"foley","moment.collar"},{"foley","moment.pop"},{"foley","moment.snap"},{"foley","moment.buckle"}},
 audible={{"music","shot.driver.start","shot.exhibit.start"}},
 sights={{"G",{-.224,.554,.099},{1626,1627,1628,1629,1630,1631},6}},
 silence={{"dialogue","shot.starter.start","shot.tally.start"},{"dialogue","shot.middle.start"}},
 hidden={stay="The shot stays on Daisy and her belt. The door frame cuts Gus off at the shoulders, with his shoes still visible on the stripe.",marks="Shoes and paws on the stripe. Gus is framed below the waist.",left="Return to the same shoes, still on the stripe."},
 match={0,58,99,201,381,810,1068,1085,1233,1248,1264,1291,1375,1540,r.pop,r.gone,r.click,r.late+14,1591+r.extra,1669+r.extra,1711+r.extra}
}
function checks.floor(k,f,info)
    if k=="M" or f>=1661+r.extra then return info.car end
    return 0
end
function checks.crossings(f,people)
    if people.M and people.G then return {{"Driver",people.M.mesh,"Partner",people.G.mesh}} end
    return {}
end
--- Given a call of shotgun, when the track starter fires, then only Daisy leaves the stripe before the buckle clicks.
function checks.test_start(play)
    local race=require("race")
    local set=require("set")
    assert(when("line.dog.end")<r.line and when("line.front.end")<r.pop)
    assert(play.shot(r.line).id=="marks" and play.shot(r.gone).id=="left")
    for f=r.ready,r.gone-1 do
        local shot=play.shot(f)
        assert(shot.set=="sky" and #shot.visible==0 and not set.car(f),"Isolate the starter")
        assert(race.angle(f)>50 and race.angle(f)<90,"Point the starter into the sky")
    end
    assert(play.shot(r.click).id=="stay" and set.car(r.click) and r.late-r.click>=27)
    assert(when("shot.beaten.start")<r.late and when("line.bust.start")-r.late>=19)
    local ready=play.pose("G",r.ready-1).P
    for f=r.ready,r.late-1 do
        local p=play.pose("G",f).P
        for _,joint in ipairs{"foot.L","foot.R","wrist.R","head"} do
            assert(length(p[joint]-ready[joint])<.0001,"Gus moved his "..joint.." at "..f)
        end
    end
    return "PASS The starter fires up in an empty insert. Daisy clicks in "..(r.late-r.click).." frames before Gus moves."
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
    for f=0,play.N-1 do
        if f>=1661+r.extra or (f%6==0 and f<1548+r.extra) then
            local p=play.pose("G",f).P
            local w=p["wrist.R"]
            local k=p["finger3-1.R"]
            if f>=1661+r.extra then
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
