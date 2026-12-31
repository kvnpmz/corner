local bird=require("mallard")
local b=require("bureau")
local c={
    cast=ordered{"M",{module="pencil"},"G","shirt","R",{adapter="women",seed=1806}},
    principal={business="G"},
    match={0,66,120,254,281,397,486,517,825,950,1036,1171,1264,1362,1533,1583,1603},
    lands={{"foley",273*1600},{"foley",493*1600},{"foley",1343*1600},{"foley",1581*1600}},
    silence={{"music",0,"shot.lodgings.start"},{"music","shot.spin.start"},{"dialogue","line.price.end+1"}},
    audible={{"music",232*1600,272*1600},{"foley",471*1600,495*1600}}
}
--- Given a witness without a bed, when Marv rejects the house, then the cost of delay is clear before the first ten seconds.
function c.test_tour(play)
    local lines={}
    for _,e in ipairs(play.events) do lines[e.id]=e end
    assert(lines.wood.speaker=="G" and lines.wood.text:find("goon") and lines.witness["end"]<300)
    assert(play.shot(when("word.witness.car")).id=="lodgings")
    assert(lines.tomorrow["end"]<lines.agent.start and lines.bald["end"]<lines.twice.start)
    assert(lines.same.start<when("shot.first.start") and when("shot.third.end")<lines.yours.start)
    assert(lines.partner["end"]<lines.supper.start and lines.supper["end"]<lines.house.start and lines.house["end"]<lines.sold.start)
    return "PASS the car lands in the first ten seconds, the three earlier listings precede recognition, dinner and sale."
end
--- Given the decoy, when the realtor turns and shuts him away, then his keyhole stays visible until Marv calls it.
function c.test_decoy(play)
    assert(b.spin(273)<23 and b.spin(302)>180)
    assert(play.shot(when("word.mirror.mirror")).id=="reflection")
    assert(b.slide(471)>.4 and b.slide(493)<.002)
    assert(play.shot(when("line.keyhole.start")).id=="watchful")
    assert(b.slide(1343)>.4 and play.shot(1353).id=="releaseBird")
    return "PASS turned before the reflection, shut for Keyhole, open for the return."
end
--- Given an unblinking witness, when the price is paid, then only a silent wink follows the rhyme.
function c.test_wink(play)
    local n=#play.events
    local cost=play.events[n]
    assert(cost.speaker=="M" and cost.text=="I bought a duck for $2.99.")
    assert(play.events[n-1].text:find("wine") and cost["end"]<1570)
    for f=0,1577 do assert(bird.shut(f)==0) end
    assert(play.shot(1581).id=="wink" and bird.shut(1581)==1 and bird.shut(play.N-1)==0)
    return "PASS wine, two ninety nine, then the eyelid closes and reopens without more dialogue."
end
return c
