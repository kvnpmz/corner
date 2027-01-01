local checks={
    cast=ordered{"M","shirt","G","shirt"},
    hidden={button="Insert of Gus pressing the airbag switch with his free hand.",draw="Marv draws in profile. The lens starts below his face.",fire="The camera is behind the gun arm to show the empty aisle."},
    lands={{"foley","moment.bang"},{"foley","moment.pip"}},
    silence={{"dialogue","line.clear.end+1","line.intact.start"},{"dialogue","line.lotion.end+1"}},
    audible={{"music",1,"shot.call.end-1"}},
    match={0,46,108,233,399,608,884,936,1189,1200,1209,1230,1254,1423,1576,1599}
}
local business=require("business")
local club=require("club")
local d=require("house.drawing")
--- Given the emergency call, when Gus hits the red button, then his index follows the switch before the bag opens.
function checks.test_button(play)
    local worst=0
    for f=554,563 do
        local top=business.switch(f)
        local tip=d.grip(play.pose("G",f),"L",{2})
        worst=math.max(worst,length(tip-top))
    end
    assert(worst<.005,"button contact "..worst)
    assert(when("moment.deploy")>563 and when("moment.deploy")<when("line.cost.start"))
    return string.format("PASS ten frames of fingertip following switch within %.1f mm.",worst*1000)
end
--- Given the radio clearance, when the pistol comes up, then the hand stays with it and the muzzle points at the outer coil in a vacant aisle.
function checks.test_aisle(play)
    local f0=when("moment.bang")
    local latest=when("moment.hit")
    local worst=0
    assert(when("line.clear.end")<when("shot.draw.start")+1 and play.shot(f0).id=="fire")
    for f=when("shot.draw.start"),latest do
        for _,k in ipairs(play.shot(f).visible) do assert(k=="M","bystander at "..f) end
        if f<when("shot.spring.start") then
            local o,r=business.barrel(f)
            local p=play.pose("M",f)
            local wrist=p.P["wrist.R"]
            local err=length(wrist-(o+r*vec(-.163,.055,.03)))
            worst=math.max(err,worst)
            assert(err<.004,"draw at "..f.." wrist gap "..err)
            if f==f0 then
                local muzzle=o+r*vec(.108,.1197,0)
                local delta=vec(-.18,1.38,5.68)-muzzle
                assert(dot(delta,r*X)>4 and length(cross(delta,r*X))<.006,"aim on the spring")
                assert(muzzle.z>p.H.z and muzzle.z>p.P["wrist.L"].z,"muzzle forward")
            end
        end
    end
    return string.format("PASS empty aisle, coil on the sight line at %d, grip wrist within %.1f mm.",f0,worst*1000)
end
--- Given a whole sandwich, when the stack compresses the cushion, then the olive must leave the pick and come back before the report.
function checks.test_olive(play)
    local land,pip=when("moment.land"),when("moment.pip")
    local y,b=club.height(land)
    local endY,endB=club.height(pip)
    local _,peak=club.height(1244)
    assert(y==.79 and b==0 and endY==.79 and endB==0 and peak>.20,"olive didn't land")
    assert(play.shot(land).id=="spring" and play.shot(pip).id=="spring" and pip<when("line.intact.start"))
    assert(when("line.stuck.end")<=300 and play.events[#play.events].id=="lotion")
    return "PASS the club lands first, the olive clears the stick and the last spoken word belongs to Marv."
end
return checks
