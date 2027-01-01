local demo=require("demo")
local w=require("laundry")
local u=require("upstairs")
local checks={
    cast=ordered{"M","shirt","G","shirt"},
    hidden={report="A tight profile of the firing hand, downward barrel and sand.",squeeze="Only the lotion pump and Marv's reaching fingers."},
    silence={{"music","shot.motor.start"},{"dialogue","shot.report.start","shot.heard.start"},{"foley","shot.quiet.start","shot.coast.start"}},
    audible={{"music",0,"shot.count.start"},{"foley","moment.bang","moment.bang+13"},{"foley","moment.ek","moment.ek+8"}},
    lands={{"foley","moment.bang"},{"foley","moment.ding"},{"foley","moment.ek"},{"foley","moment.thump"},{"foley","moment.second"}},
    match={0,54,123,188,360,516,630,742,976,977,980,1080,1148,1170,1286,1500,1540}
}
--- Given a spinning drum, when Marv tests it, then his wrist holds the grip and the bore points down into the sand ahead of both men.
function checks.test_barrel(play)
    local f=when("moment.bang")
    local at,r=demo.aim(f)
    local a=r:col(1)
    local p=at+r*demo.muzzle
    local q=demo.hit-p
    assert(play.shot(f).id=="report" and w.speed(f)>.99)
    assert(dot(q,a)>.33 and length(cross(a,q))<.001 and a.y<-.7 and a.z>.55)
    assert(p.z>.6 and demo.hit.z>1 and demo.hit.y>.69)
    for j=f-8,f+7 do
        local grip,rot=demo.aim(j)
        assert(length(grip+rot*demo.grip-play.pose("M",j).P["wrist.R"])<.004,"grip "..j)
        assert(#play.shot(j).visible==1 and play.shot(j).visible[1]=="M")
    end
    return "PASS one test at full speed, firing down the empty aisle into the sand with Marv alone in the insert."
end
--- Given the identical floor upstairs, when the motor cuts out, then only a press on the pump gets the broom moving.
function checks.test_hearing(play)
    for f=when("shot.quiet.start"),when("shot.quiet.end")-1 do
        assert(u.beat(f)==0 and u.jump(f)==0)
    end
    local ek=when("moment.ek")
    assert(w.speed(ek)==0 and w.press(ek+4)==1 and play.shot(ek).id=="squeeze")
    for _,key in ipairs{"thump","second"} do
        local f=when("moment."..key)
        assert(f>ek and u.beat(f-4)>.14 and u.beat(f)==0 and u.jump(f+3)>.02)
    end
    assert(u.land(6)<when("line.pump.start") and play.events[#play.events].id=="price")
    return "PASS still china after the gun, two bouncing cup beats after the pump and six parcels before Gus speaks."
end
return checks
