local list=require("list")
local hall=require("hall")
local checks={
    cast=ordered{"M",{module="pencil"},"G","shirt"},
    match={10,62,161,292,398,449,607,754,767,784,900,1056,1124,1393,1495,1573,1609},
    silence={{"music","line.proof.start"},{"dialogue","line.trade.end+1"}},
    audible={{"music",0,"line.maid.end"},{"atmosphere","shot.evacuate.start","shot.evacuate.end"}},
    lands={{"foley","moment.ring"},{"foley","moment.unlatch"}}
}
for _,id in ipairs(list.ticks) do table.insert(checks.lands,{"foley","line."..id..".end-3"}) end
--- Given a loaned checklist, when Marv finishes a reply, then both pen strokes and the finished mark play before the cut.
function checks.test_marks(play)
    assert(list.push(214)==0 and list.push(302)==1)
    for j,id in ipairs(list.ticks) do
        local at=list.check(j)
        for f=at,at+16 do assert(play.shot(f).id=="box"..j,id) end
        if j>1 then assert(list.row(j-1)>list.row(j)) end
    end
    return "PASS 5 answers, 5 strokes down the page with at least 7 pictures of the completed mark."
end
--- Given a request for privacy, when housekeeping hears the terms, then the cart reverses and clears the door.
function checks.test_retreat(play)
    local a=when("shot.retreat.start")
    assert(a>list.check(3) and a<when("line.other.start"))
    assert(hall.reverse(a)<hall.reverse(a+6) and hall.reverse(a+30)<-1.39)
    return "PASS the cart noses in then wheels clear of room 606."
end
--- Given a partner who can leave, when the desk bargains for him, then both palms are raised for his exit.
function checks.test_exit(play)
    local last=play.events[#play.events]
    assert(last.id=="trade" and last.speaker=="M" and last.text=="You walk out alive. I goon till 5.")
    local first=when("shot.released.start")
    assert(last["end"]<=first and play.N-first>=50)
    for f=first,play.N-1 do
        local p=play.pose("G",f)
        for _,side in ipairs{"L","R"} do
            assert(p.P["wrist."..side].y>1.46,"Low palm at "..f)
        end
        if f==first then assert(p.H.z<0) end
        if f>=1583 then assert(p.H.z>.15) end
    end
    return "PASS Marv finishes alone on alive and 5. Gus crosses the sill with both hands up."
end
return checks
