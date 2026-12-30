local berlin=require("berlin")
local t=require("threshold")
local checks={
 cast=ordered{"M","shirt","G","shirt"},
 hidden={shut="The door shuts on Gus in profile.",wood="Gus in profile facing the wood.",waiting="He speaks to the shut door in profile.",shot="Gus aims out of the driver's window.",lowered="The barrel drops below the pink window frame.",horn="The close view is on Gus pressing the centre of the wheel.",lean="The roof cuts across the driver in the coupe.",minute="We see Marv only as the prison van door opens and closes."},
 silence={{"music",0,"shot.lock.start"},{"music","shot.swap.start"},{"dialogue","line.ankle.end+1","line.out.start"},{"dialogue","line.night.end+1"}},
 audible={{"music","shot.lock.start+1","shot.swap.start-1"}},
 lands={{"foley","moment.beep"},{"foley","moment.bang"},{"foley","moment.click"}},
 match={0,389,734,1026,1158,1309,1351,1503,1667,1763}
}
function checks.floor(k,f,info)
    if f>=1287 and f<1434 and k=="G" then return info.car end
    return 0
end
--- Given the first latch, when the door reopens, then the watch and both horn notes agree.
function checks.test_three(play)
    assert(when("moment.opens")-when("moment.shut")==90)
    assert(when("moment.honk")-when("moment.bang")==90)
    assert(when("shot.swap.start")-when("shot.lock.start")==147)
    assert(when("line.out.start")-when("line.ankle.end")>=65)
    assert(play.events[#play.events].id=="night" and play.N==1764)
    return "PASS 3 seconds at both doors, 147 frames in Berlin, the ID has room and the rhyme closes the dialogue."
end
--- Given an outboard padlock, when Gus fires, then the barrel points at the lock and then down before the door moves.
function checks.test_berlin(play)
    local o,r=berlin.pistol(1309)
    local q=berlin.target-(o+r*berlin.muzzle)
    assert(dot(q,r*X)>1 and length(cross(q,r*X))<.005)
    for f=1309,1325 do assert(berlin.angle(f)==0) end
    local at,down=berlin.pistol(1326)
    assert((down*X).y<-.85)
    return "PASS the one shot clears the edge of the van and the gun lowers before Marv appears."
end
--- Given both cuffs lowered, when the shoe crosses after six, then there is only one excursion.
function checks.test_sill(play)
    local on=false
    local count=0
    for f=387,1286 do
        local a,r=t.foot(f)
        local out=(a+r*vec(0,.034,.21)).x<0
        if out and not on then count=count+1 end
        on=out
        if f<779 then assert(t.cuffs(f)==0) end
    end
    assert(count==1 and not on)
    local denim,plaid=t.cuffs(1512)
    assert(denim==1 and plaid==0)
    return "PASS one crossing after six, black shoe back inside, only the plaid is rolled back down."
end
return checks
