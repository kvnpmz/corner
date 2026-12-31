local flight=require("flight")
local checks={
    cast=ordered{"M","shirt","G","shirt"},
    hidden={out="Gus leaves through the exit with his back to the camera."},
    silence={{"music",0,"shot.money.start"},{"music","shot.gone.start"},{"dialogue","line.mile.end+1"}},
    audible={{"music","shot.money.start+4","shot.gone.start-4"}},
    lands={{"foley","moment.first"},{"foley","moment.second"},{"foley","moment.twelve"},{"foley","moment.blind"}},
    match={0,53,130,200,245,401,425,524,604,658,722,772,897,946,981,1050,1063,1218,1273,1383,1435,1544,1614,1653,1689}
}
--- Given the warning and a walking rule, when the reminder reaches Gus, then he too asks for directions before the rhyme.
function checks.test_witness(play)
    local e={}
    for _,event in ipairs(play.events) do e[event.id]=event end
    assert(e.fired["end"]<120 and e.class["end"]<190 and e.lesson.start<205,"Give the danger and the class up front")
    assert(e.subject.start>when("moment.first") and e.subject["end"]<when("shot.money.start"),"Read the mail first")
    assert(e.cleared["end"]<e.almost.start and e.almost["end"]<when("moment.second"),"Let almost correct the claim")
    assert(e.route.start-e.immune["end"]>=35,"Let Gus reconsider in silence")
    assert(e.left["end"]<when("shot.out.start") and e.mile.start>when("shot.out.end"),"Get the last witness out")
    assert(play.events[#play.events].id=="mile" and e.mile.speaker=="M" and e.mile.text=="A mile a day keeps the witnesses away.")
    return "PASS two messages, a change of heart, an exit, then Marv alone with the last rhyme."
end
--- Given a measured flight, when a shoe bears weight, then it stays on one tread for thirteen frames.
function checks.test_stairs(play)
    for j=0,3 do
        local x,y=flight.shoe(j,j%2)
        for f=1,13 do
            local u,v=flight.shoe(j+f/13,j%2)
            assert(math.abs(u-x)<.001 and math.abs(v-y)<.001,"A planted foot drifted on the stairs")
        end
    end
    return "PASS four consecutive stances on separate treads."
end
return checks
