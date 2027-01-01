local b=require("service")
local checks={
    cast=ordered{"M","shirt","G","shirt","T",{module="customer"}},
    unaudited={T="test_cape checks the seated customer under his single continuous striped drape."},
    hidden={
        dome="The thief wears opaque sunglasses throughout his service.",
        reflection="We see the gum beneath the smoked lenses of the silent customer.",
        safety="Marv speaks from above the frame. Only his arm, striped cup and the waiting customer are in the closeup.",
        catch="A tight insert of the gum falling into the cup. Only Marv's supporting hand is present.",
        tip="The customer's eyes are behind opaque sunglasses when his chair tips back.",
        latch="Looking over Marv's forearm and the pistol into the high latch on the brick pier."
    },
    audible={{"music","shot.curb.start","shot.curb.end"},{"foley","moment.bang","moment.bang+9"},{"foley","moment.spit+5","moment.spit+9"}},
    silence={{"dialogue","line.mine.end+3"}},
    match={1,17,67,222,273,312,549,825,975,1152,1247,1250,1253,1332,1434,1435,1461,1512,1571,1611},
    principal={partners="M",washed="G",inspection="G",courtesy="M"}
}
function checks.test_cape(play)
    local n=0
    for _,s in ipairs(play.shots) do
        for _,k in ipairs(s.visible) do
            if k=="T" then
                for f=s.start,s["end"]-1 do
                    local p=play.pose(k,f)
                    local neck=p.H-p.R.head*vec(0,.064,0)
                    assert(length(neck-p.S)<.29 and length(p.S-p.P.root)<.62,"Neck or cape separation at "..f)
                    assert(length(p.P.root-vec(0,.554,.38))<.018,"Customer slipping out of chair at "..f)
                    n=n+1
                end
            end
        end
    end
    return "PASS customer stays seated and the cape reaches his collar for "..n.." frames"
end
function checks.test_drop(play)
    local f=when("moment.spit")
    local cup=b.cup("M",f)
    local start=b.flight(f,play.pose("T",f))
    local finish=b.flight(f+7,play.pose("T",f+7))
    assert(start.y>cup.y+.073 and finish.y<cup.y,"Gum must leave the mouth above the cup and finish inside")
    local passed=false
    for i=f,f+7 do
        local delta=b.flight(i,play.pose("T",i))-b.cup("M",i)
        if delta.y<=.065 and delta.y>.015 then
            assert(delta.x*delta.x+delta.z*delta.z<.032*.032,"Gum brushes the lip on "..i.." offset "..delta.z)
            passed=true
        end
    end
    assert(passed and play.shot(f).id=="catch" and play.shot(f+7).id=="catch","See the whole catch")
    assert(when("shot.taxi.start")>f+7 and play.shot(when("line.car.start")).visible[1]=="G","Gus takes the cup")
    return "PASS gum crosses the inside of the rim in a continuous closeup before the handoff"
end
function checks.test_catch(play)
    local f=when("moment.bang")
    local _,r=b.aim(f)
    local muzzle=play.pose("M",f).P["wrist.R"]+r*(vec(.108,.1197,0)-b.grip)
    local dir=r*vec(1,0,0)
    local hit=muzzle+dir*((b.target.z-muzzle.z)/dir.z)
    local shot=play.shot(f)
    assert(shot.set=="window" and #shot.visible==1 and shot.visible[1]=="M","Keep everyone beyond the muzzle off the set")
    assert(muzzle.y>1.71 and dir.y>.2 and length(hit-b.target)<.032,"Keep the line of fire on the brass catch, error "..length(hit-b.target))
    assert(when("line.car.end")<f and when("shot.perk.start")>f+27,"Close up only after the customer leaves")
    assert(play.events[#play.events].id=="mine" and play.events[#play.events].speaker=="M","Marv has the last word")
    return string.format("PASS upward into the catch %.2f m high, %.1f mm from centre before the private recline",hit.y,length(hit-b.target)*1000)
end
return checks
