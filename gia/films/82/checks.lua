local l=require("lake")
local checks={cast=ordered{"M","shirt","G","shirt"},
 hidden={wax="Macro of Marv buffing the granite. Only the hand and cloth are in the shot.",launch="Ice level on the arm leaving the handle.",shot="Gus in profile aiming down the empty lane.",circle="Marv is under the roof of the coupe in the overhead view.",proof="The roof fills the sightline to the driver."}}
function checks.floor(k,f,info)
    if k=="M" and f>=1351 then return info.car end
    return 0
end
checks.lands={{"foley","moment.bang"},{"foley","moment.down"}}
checks.audible={{"music","moment.radio+4","moment.stop"},{"foley","moment.bang","moment.bang+10"}}
checks.silence={{"music",0,"moment.radio"},{"music","shot.objection.start+2"},{"dialogue","line.drive.end+1","line.tracks.start"},{"dialogue","line.spring.end+1"}}
checks.match={0,53,391,605,647,656,697,904,905,935,1017,1036,1065,1453,1624,1697}

--- Given a clear lake, when Gus fires, then the muzzle points into snow off the stone's line and beyond both agents.
function checks.test_bank(play)
    local f=when("moment.bang")
    local o,r=l.gun(f)
    local muzzle=o+r*l.muzzle
    local ray=r*X
    local aim=l.bank-muzzle
    assert(dot(ray,aim)>33 and length(cross(ray,aim))<.001,"Barrel misses bank")
    local rock=l.stone(f)
    assert(rock.z<l.foot and (muzzle+(rock.z-muzzle.z)/ray.z*ray).x>1.0,"No clear shot")
    local people=play.shot(f).visible
    assert(play.shot(f).id=="shot" and #people==1 and people[1]=="G")
    assert(play.pose("G",f).H.z<muzzle.z and play.pose("M",f).H.z<muzzle.z)
    return "PASS muzzle on snow 33 m away, both partners behind, stone outside the line."
end

--- Given a single throw, when it clears the painted rings, then snow carries it over the parked car.
function checks.test_throw(play)
    local nearest=100
    local last=0
    local high=0
    for f=when("moment.free"),when("moment.down") do
        local p=l.stone(f)
        assert(p.z>=last and p.y>=0,"Stone reversed or went through the ice at "..f)
        if abs(p.z-l.park)<.64 then
            assert(p.y>1.428,"Granite too low over roof at "..f)
            high=math.max(high,p.y)
        end
        nearest=math.min(nearest,abs(p.z-l.goal))
        last=p.z
    end
    assert(nearest<.105 and high>1.52 and last>39.65)
    assert(play.shot(when("moment.fly")).id=="flight" and play.shot(when("moment.down")).id=="brake")
    return string.format("PASS one uninterrupted throw within %.0f mm of centre, %.2f m at the apex and clear over the car.",nearest*1000,high)
end

--- Given the stone cannot move, when the music starts, then a full circle closes before the objection and stays through the rhyme.
function checks.test_ring(play)
    local last=0
    for f=when("moment.down")+22,play.N-1 do
        local p=l.stone(f)
        assert(length(p-l.finish)<.001,"Stone moved at "..f)
        local c=l.car(f)
        assert(abs(length(c.pos-p)-4)<.0001,"Coupe changed radius")
        local a=l.lap(f)
        assert(a>=last and a-last<3.4,"Discontinuous turn")
        last=a
    end
    assert(l.lap(when("line.tracks.start"))>=360 and play.events[#play.events].id=="spring")
    return "PASS 378 degrees around an immobile stone before Gus identifies the tire marks, Marv speaks last."
end
return checks
