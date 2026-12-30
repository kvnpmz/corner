local checks={
    hidden={
        armour="The vest lands between Gus and Marv's shoes.",
        targets="A pan across the front tables, the two profiles share the cut.",
        stick="Focus moves from his face to the rubber foot.",
        cover="The hand hides his left eye.",
        retirement="The patch replaces his hand.",
        price="The high bid above the front of the lectern.",
        dollar="The auctioneer updates the board.",
        once="The board stays in the foreground.",
        letters="Only the two printed rows and the lot card are in frame.",
        shock="Tilt from his face to his chest.",
        keys="The auctioneer's fingers take the ring.",
        command="Gus closes his eyes before the order.",
        duck="Her eyes are squeezed shut behind the umbrella.",
        swap="Both eyes are obscured by his hand and patch.",
        kick="The shoe and vest fill the frame.",
        blind="The auctioneer sells with her eyes covered."
    },
    floor=function(k,f) if k=="G" and f>=1651 then return -.393 end return 0 end,
    cast={M="shirt",G="shirt",
        A={adapter="women",seed=651,band="13263e",locks_tint={9,9,10},dress=true},
        B={adapter="women",seed=652,band="854494",locks_tint={10,8,8},dress=true},
        P={adapter="formal",seed=653,tie="bow"},H={adapter="formal",seed=654,tie="bow"},
        W={adapter="women",seed=655,band="911b35",locks_tint={7,7,8},dress=true}}
}
checks.silence={{"music","moment.bang","moment.final"},{"dialogue","line.rest.end",null},{"foley","line.name.end","line.order.start"}}
checks.match={115,399,460,595,964,1090,1238,1468,1659,1698,1731}
function checks.test_pistol(play)
    local x=require("business")
    for f=1211,1704 do
        local _,r=x.pistol(play.pose("A",f),f)
        assert((r*vec(1,0,0)).y>.99,"muzzle left ceiling "..f)
    end
    return "PASS Every angle points at the ceiling throughout both sales."
end
function checks.test_order(play)
    assert(when("line.order.start")-when("line.name.end")==29,"leave the silence inside the order")
    assert(play.events[#play.events].speaker=="M" and play.events[#play.events].id=="rest","Marv closes")
    assert(when("moment.final")>when("line.rest.end")+60,"give the last bid time to read")
    local g=require("guests")
    for _,k in ipairs{"B","H","W","P"} do
        assert(g.raise(k,134)==1 and g.raise(k,1647)==(k=="B" and 1 or 0),"bidder "..k)
    end
    return "PASS Gus waits 29 frames. After Marv's rhyme only his partner's mother bids."
end
return checks
