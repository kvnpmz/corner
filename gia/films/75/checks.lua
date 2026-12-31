local c={cast=ordered{"M",{module="marv"},"G","shirt","D",{adapter="formal",seed=7511,band="1a514f",cuffs="9ec7bb"}}}
for _,id in ipairs{"B","C","F","H","J","K"} do
    c.cast[id]={adapter="formal",seed=1501,band="262231",cuffs="20202c",cloth="Mweave"}
end
local lift=require("lift")
local cuffs=require("bonds")
local kit=require("headset")
local d=require("house.drawing")
c.lands={{"foley","moment.ding"},{"foley","moment.stop"},{"foley","moment.second"},{"foley","moment.unplug"},{"foley","moment.traffic"},{"foley","moment.toss"},{"foley","moment.unlock"},{"foley","moment.off"},{"foley","moment.again"}}
c.silence={{"music",0,"shot.vacant.start"},{"music","moment.off+1"},{"dialogue","line.quit.end+1","line.what.start-1"},{"dialogue","line.me.end+1"}}
c.audible={{"music","shot.vacant.start+12","shot.vacant.end-2"},{"foley","moment.again","moment.again+20"}}
c.match={2,104,186,327,458,567,675,756,930,1074,1118,1277,1335,1368,1398,1541,1601}
--- Given a closing door, when Marv raises his palm, then the hand follows the sleeve through the catch.
function c.test_wrist(play)
    local bend,peak=0,653
    for f=653,695 do
        local p=play.pose("M",f).P
        local forearm=norm(p["wrist.R"]-p["lowerarm01.R"])
        local hand=norm(p["finger3-1.R"]-p["wrist.R"])
        local angle=deg(acos(clip(dot(forearm,hand),-1,1)))
        if angle>bend then bend,peak=angle,f end
    end
    local result=string.format("Maximum wrist bend at the door %.1f degrees on frame %d",bend,peak)
    assert(bend<30,result)
    return "PASS "..result
end
--- Given an empty lift, when Marv holds the doors, then another enters before rush hour fills the car.
function c.test_capacity(play)
    local steps={{459,0},{585,1},{749,2},{1070,7}}
    for _,p in ipairs(steps) do
        local shot=play.shot(p[1])
        assert(shot.set=="cab" and #shot.visible==p[2] and lift.width(p[1])>.73,shot.id)
    end
    assert(when("line.hold.start")<when("moment.stop") and when("line.double.start")>when("moment.second"))
    local hand=play.pose("M",674)
    local tip=hand.P["finger3-3.R"]
    local dx=math.abs(tip.x+lift.width(674))
    assert(dx<.022 and math.abs(tip.z-.404)<.034,"Keep fingers at the meeting edge of the lift door")
    return string.format("PASS empty, one, two, seven. Middle fingertip joint %.1f mm from door edge in X at contact.",dx*1000)
end
--- Given two active headsets, when the dentist removes Marv, then the crowd can only come from Gus.
function c.test_source(play)
    local unplug,off=when("moment.unplug"),when("moment.off")
    assert(kit.on("M",unplug-1) and not kit.on("M",unplug) and play.shot(unplug).set=="socket")
    assert(when("line.isolate.start")<unplug and unplug<when("line.rush.start"))
    assert(when("line.rush.end")<when("moment.traffic") and when("line.source.end")<when("line.bargain.start"))
    assert(kit.on("G",off-1) and not kit.on("G",off) and play.shot(off).set=="socket")
    assert(when("line.quit.end")<off and off<when("line.what.start"))
    return "PASS Gus alone supplies rush hour and stays plugged in through the bargain."
end
--- Given both wrists locked to one bridge, when the key turns, then the jaws spring before the wrists rise.
function c.test_release(play)
    for _,u in ipairs{{"M","R",.105},{"G","L",-.105}} do
        for _,f in ipairs{100,125,1270,1354} do
            local p=play.pose(u[1],f)
            local w=p.P["wrist."..u[2]]-cuffs.position
            assert(math.abs(w.x-u[3])<.01 and math.abs(w.y)<.01 and w.z<.052,"Wrist out of cuff at "..f)
        end
    end
    local start=cuffs.key(1228)
    local arrived=cuffs.key(1282)
    local axis,rotation=cuffs.key(1354)
    local tip=axis+rotation*vec(-.115,0,0)
    assert(start.z-arrived.z>.23 and math.abs(tip.x)<.002 and tip.y<.056 and math.abs(tip.z)<.002)
    assert(cuffs.angle(1354)==0 and cuffs.angle(1364)>95 and play.shot(1364).id=="release")
    assert(when("line.me.end")<when("moment.again") and play.events[#play.events].id=="me")
    return "PASS both cuffs share the lock, key seats before release, one last bell after me."
end
return c
