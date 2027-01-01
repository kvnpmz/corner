local court=require("belfry")
local chase=require("chase")
local van=require("wagon")
local checks={cast=ordered{"M","shirt","G","shirt"},
    hidden={switch="Insert of the key fob in Marv’s hand.",bang="Over Marv's wrist to the deserted tower.",raise="Marv turns in profile toward the bell.",parade="Street section with driver in profile through the wide window.",brake="The van hides the driver as the coupe brakes in the section."}}
function checks.floor(k,f,info)
    if k=="M" and f>=1101 then return info.car end
    return 0
end
checks.silence={{"music","moment.mute+1","moment.tune-1"}}
checks.lands={{"foley","moment.mute"},{"foley","moment.fire"},{"atmosphere","moment.clang"},{"foley","moment.slam"}}
checks.audible={{"music","line.dig.start","line.test.end"},{"music","shot.parade.start+5","shot.patient.end"}}
checks.match={30,132,333,386,542,755,840,851,857,897,955,1212,1342,1398,1453,1576,1610}
--- Given a muted radio, when Marv fires, then the axis goes uphill to the bell and the horn and drill reverse together.
function checks.test_bell(play)
    assert(play.shot(851).id=="bang" and play.shot(858).id=="chime")
    assert(when("moment.fire")==court.shot and court.test(),"Keep the muzzle aligned with the bell.")
    for f=345,850 do assert(chase.rig(f)==chase.rig(345),"The muted drill must wait.") end
    assert(chase.direction(920)-chase.direction(867)>815)
    assert(chase.rig(963)>chase.rig(913)+.82)
    return "PASS the radio stops, the drill halts, the shot points uphill to the empty bell and the rig turns right."
end
--- Given the transport is backed up over the hole, when the coupe passes, then there is room for both thieves before the doors shut.
function checks.test_capture(play)
    for f=1101,1331 do
        local car=chase.car(f)
        if car.pos.x<chase.trap+3.6 then assert(car.pos.z-1.105>van.at(f).z+.25,"Separate the driving lane and the open transport.") end
    end
    assert(math.abs(chase.rig(1318)-chase.trap)<.13 and chase.travel(1331)==chase.travel(1425))
    assert(van.up(1367,1)>.96 and van.up(1367,2)<.1)
    assert(van.up(1398,2)>.96 and van.open(1398,1)>100 and van.open(1398,-1)>100)
    assert(van.open(1466,1)<.01 and van.open(1466,-1)<.01)
    assert(play.events[#play.events].id=="rhyme" and play.shot(1570).id=="credit")
    return "PASS two separate arrivals under the prison sign, then both doors, then Marv has the final word."
end
--- Given Marv's finger starts clear, when he silences the radio, then it touches the music button on the click.
function checks.test_switch(play)
    local d=require("house.drawing")
    local remote=require("switch")
    local function gap(f)
        return length(remote.contact(f)-d.grip(play.pose("M",f),"R",{2}))
    end
    local f=when("moment.mute")
    assert(play.shot(f).id=="switch" and gap(f-9)>.05)
    assert(gap(f)<.006,string.format("Check index tip at mute, distance %.2f mm",gap(f)*1000))
    return string.format("PASS music button to index distance %.2f mm at mute.",gap(f)*1000)
end
return checks
