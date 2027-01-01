local lane=require("range")
local b=require("business81")
local d=require("house.drawing")
local checks={cast=ordered{"M","shirt","G","shirt","C",{adapter="women",seed=1806}},hidden={
 fire="The camera is behind Gus and looks along the empty range.",
 wrist="Read the alarm over the cuff.",again="The watch is asking him again.",silence="The watch finally tells time.",
 press="Only the clerk's hand on the key.",order="Looking over the display as Gus sends his choice.",
 first="First one case in Marv's hand.",second="Both cases in the hands.",pairing="The two portraits meet."}}
checks.match={0,19,55,86,112,183,255,407,515,744,921,1052,1134,1384,1421,1506,1644,1687,1706}
checks.silence={{"music",0,"moment.radio"},{"dialogue","line.split.end+1","line.peace.start"},{"dialogue","line.face.end+1"}}
checks.audible={{"music","moment.radio+2","line.both.start-4"},{"foley","moment.alarm","moment.alarm+10"}}
checks.lands={{"foley","moment.bang"},{"foley","moment.alarm"},{"foley","moment.repeatbeep"},{"foley","moment.key"},{"foley","moment.touch"}}
--- Given a single shooter and the phone on its stand, when the flash fires, then the ray clears Gus and meets the screen.
function checks.test_lane(play)
    local f=when("moment.bang")
    local shot=play.shot(f)
    assert(shot.id=="fire" and #shot.visible==1 and shot.visible[1]=="G")
    local o,r=lane.gun(f)
    local muzzle=o+r*lane.muzzle
    local aim=lane.target-muzzle
    assert(length(cross(aim,r*X))<.001 and dot(aim,r*X)>1.8)
    local g=play.pose("G",f)
    for _,point in ipairs{g.H,g.S,g.P["wrist.L"],g.P["wrist.R"]} do assert(dot(point-muzzle,r*X)<0) end
    assert(play.shot(f+6).id=="smash" and b.on(when("moment.alarm")))
    return "PASS empty sand lane, the shot crosses the phone centre, both hands behind muzzle, a second alarm follows."
end
--- Given the alarm and a wish for space, when Rose splits the accounts, then Gus gets a second of quiet before the offer.
function checks.test_split(play)
    assert(b.on(434) and b.on(1052) and not b.on(1115))
    assert(play.shot(1115).id=="silence" and when("line.peace.start")-when("line.split.end")>=30)
    assert(when("line.free.start")>when("line.peace.end") and when("line.love.end")<when("shot.order.start"))
    local tip=d.grip(play.pose("G",1384),"R",{2})
    local o,r=b.choose("G",1384)
    local miss=length(tip-o-r*vec(-.003,-.037,-.009))
    assert(miss<.012,"Gus must hit SEND, gap "..miss)
    return string.format("PASS separate bills, 36 quiet frames, SEND touched within %.1f mm.",miss*1000)
end
--- Given private choices, when the second print turns, then the pair is visible before Gus speaks and only Marv closes.
function checks.test_pair(play)
    local peak=when("moment.show")
    local _,start=b.print("G",1478)
    local _,finish=b.print("G",peak)
    assert((start*Z).z<.25 and (finish*Z).z>.96 and peak+16<when("line.both.start"))
    local n=#play.events
    assert(play.events[n-1].speaker=="M" and play.events[n-1].text:match("space%.$"))
    assert(play.events[n].speaker=="M" and play.events[n].text:match("face%.$"))
    local worst=0
    for f=when("shot.second.start"),play.N-1 do
        for _,k in ipairs{"G","M"} do
            local side=k=="G" and "R" or "L"
            local o,r=b.print(k,f)
            local localhand=r.T*(d.grip(play.pose(k,f),side)-o)
            local gap=length(localhand-vec(0,-.068,.006))
            worst=math.max(gap,worst)
            assert(gap<.052,k.." lost phone at "..f.." by "..gap)
        end
    end
    return string.format("PASS both prints before Gus admits it, grip centres within %.1f mm of the lower case, space and face last.",worst*1000)
end
function checks.crossings(f,people)
    if f>=1478 and people.G and people.M then
        return {{"Gus",d.hand_shapes("G").R,"Marv",d.hand_shapes("M").L,0}}
    end
    return {}
end
return checks
