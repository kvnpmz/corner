local d=require("house.drawing")
local duty=require("duty")
local c={hidden={through="The street camera needs both the moving truck and the full standing agent at the same time. His salute is in profile at this distance."},cast=ordered{"M","shirt","G","shirt"}}
function c.crossings(f,people)
    local keep={}
    if people.G then
        local o,r=duty.phone(f)
        local phone=d.shape(function(m) m:at(o,r,duty.case) end)
        keep[#keep+1]={"Gus hand",d.hand_shapes("G").R,"phone",phone,.0045}
        if people.M then keep[#keep+1]={"Marv",people.M.mesh,"Gus",people.G.mesh,.001} end
    end
    return keep
end
c.silence={{"music",0,"shot.convoy.start"},{"music","shot.question.start"},{"dialogue","line.lotion.end+1"}}
c.lands={{"foley","moment.toot"},{"foley","moment.toot+9"},{"foley","moment.thump"},{"foley","moment.thump+56"}}
c.match={0,136,374,548,688,699,710,759,996,1054,1260,1539}
--- Given his lesson, when the second horn sounds, then the same arm folds from stop into a salute before the truck passes.
function c.test_salute(play)
    local function distance(f)
        local p=play.pose("M",f)
        return length(p.P["wrist.R"]-p.H)
    end
    local start=when("moment.toot")
    local finish=when("moment.salute")
    assert(distance(383)>.375 and distance(start)>.375,"The stop hand must project in front of him.")
    assert(distance(finish)<.32 and distance(play.N-1)<.32,"Both salutes have to land.")
    assert(play.shot(start).id==play.shot(finish).id and play.shot(start).id=="change","Show the whole gesture on the recording.")
    assert(when("line.leave.end")<when("shot.camera.start") and finish<when("shot.through.start"))
    return "PASS Marv demonstrates the stop, salutes on camera, lets the truck through and salutes the cone."
end
--- Given a single hole, when both front wheels reach its middle, then the truck leads by exactly fifty six frames.
function c.test_hole(play)
    local v=require("fleet")
    local t=when("moment.thump")
    assert(play.shot(t).id=="bounce" and play.shot(t+56).id=="bounce")
    assert(math.abs(v.z(t,0)-1.49-v.hole)<.002 and math.abs(v.z(t+56,1)-1.62-v.hole)<.002)
    for f=when("shot.convoy.start"),when("shot.convoy.end")-1 do
        assert(v.z(f,1)-v.z(f,0)>6 and v.z(f,2)-v.z(f,1)>6,"Escort has to follow the van.")
    end
    assert(when("line.delivers.start")>t+80)
    return "PASS both axles on the same road before Dennis delivers, then the president follows him."
end
--- Given Marv has ceded rank, when the last sound returns, then nobody speaks after his rhyme.
function c.test_last(play)
    local last=play.events[#play.events]
    assert(last.speaker=="M" and last.id=="lotion" and play.events[#play.events-1].id=="promotion")
    assert(when("line.lotion.end")<1519 and play.N>1533)
    return "PASS room for a distant double toot after lotion."
end
return c
