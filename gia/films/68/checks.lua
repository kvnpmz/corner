local checks={cast=ordered{"M","shirt","G","shirt"},hidden={drifter="The isolated pink jug is in focus in front of the hand on the bucket.",lift="Marv lifts the jug into the foreground.",closed="Close on cap, wrist and handle.",tie="Marv draws the line tight.",tide="Water laps at the rim.",catchhold="Gus grips the handle at the waterline."}}
local d=require("house.drawing")
local gear=require("gear")
checks.silence={{"dialogue","line.morning.end+2","line.hold.start-1"},{"dialogue","line.rhyme.end+2"}}
checks.audible={{"foley","shot.under.start","shot.takeit.start"},{"foley",1607*1600,1619*1600}}
checks.match={17,357,400,522,1084,1227,1316,1537,1616}

--- Given four rows of six, when the hull goes under, then the caps stay separate above the water.
function checks.test_raft(play)
    for _,f in ipairs{1084,1246,1318,1435,1619} do
        local caps={}
        local h=gear.level(f)
        for j=1,4 do
            for i=1,6 do
                local p,r=gear.grid(f,i,j)
                local cap=p+r*vec(-.071,.018,0)
                assert(cap.y>h+.045,"Cap drowned at "..f)
                for _,other in ipairs(caps) do assert(length(cap-other)>.14,"Jugs crossed at "..f) end
                caps[#caps+1]=cap
            end
        end
        assert(#caps==24)
        if f>1250 then assert(h>.76,"Hull must be underwater") end
    end
    return "PASS 24 separate caps from the overhead view through the second grip"
end

--- Given a physical handle, when the load changes hands, then use the fingertips of the posed figure to check the hold.
function checks.test_rescue(play)
    local function measure(who,side,lo,hi,target,tolerance)
        local worst,at=0,0
        for f=lo,hi do
            local o,r=target(f)
            local hand=d.grip(play.pose(who,f),side,{2,3,4})
            local a=r.T*(hand-o)
            local error=length(vec(math.max(0,math.abs(a.x)-.038),a.y,a.z))
            if error>worst then worst,at=error,f end
        end
        assert(worst<tolerance,who.."."..side.." handle at "..at.." missed by "..worst)
        return worst
    end
    local close=measure("M","R",395,534,gear.last,.016)
    local rescue=measure("G","L",1316,1619,function(f) return gear.grid(f,2,1) end,.016)
    local final=measure("G","R",1608,1619,function(f) return gear.grid(f,1,1) end,.016)
    local pail=measure("G","L",0,104,gear.pail,.019)
    return string.format("PASS jug, first hand, second hand and bucket at most %.1f mm from grips",1000*math.max(close,rescue,final,pail))
end
--- Given the reach and both grips, when the swell lifts a handle, then Gus keeps his wrist in line with his forearm.
function checks.test_wrists(play)
    local worst,frame=0,0
    local function bend(f,side)
        local p=play.pose("G",f).P
        local arm=norm(p["wrist."..side]-p["lowerarm01."..side])
        local hand=norm(p["finger3-1."..side]-p["wrist."..side])
        local a=deg(acos(clip(dot(arm,hand),-1,1)))
        if a>worst then worst,frame=a,f end
    end
    for f=1297,1619 do bend(f,"L") end
    for f=1593,1619 do bend(f,"R") end
    local report=string.format("Gus bends his wrist at most %.1f degrees at frame %d",worst,frame)
    assert(worst<39,report)
    return "PASS "..report
end

function checks.constraints(play,c)
    c.dialogue("reply",nil,{duration_frames={-2,3},lines={"rhyme"}})
end
return checks
