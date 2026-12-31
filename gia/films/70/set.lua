local d=require("house.drawing")
local b=require("blocking")
local gear=require("gear")
local dog=require("daisy")
local street=require("street")
local glass=require("glass")
local r=require("sprint")
local race=require("race")
local set={sets={lane=street.lane,mirror=glass.street,track=race.track,sky=race.sky},paint="curb.glsl",pose=b.pose,details=b.details,
light={cool={.69,.674,.743},warm={.63,.41,.22},sun={-.31,.72,.61},haze={.82,.55,.44,.6},far={1.9,15},sky={.82,.65,.58},car={.985,.96,.95},street=0}}
function set.maps()
    local t={}
    gear.maps(t)
    race.maps(t)
    street.maps(t)
    glass.maps(t)
    return t
end
function set.values(f) return {memory=d.shot(f).set=="mirror" and 1 or 0} end
function set.car(f)
    if d.shot(f).set~="lane" then return nil end
    if r.before(f)>=1661 then return {pos=O,rot=ry(0),controls={},omit={"shelf"}} end
    return {pos=O,rot=ry(0),controls={door_right=64},omit={"glass_R","glass_L"}}
end
function set.moving(m,f)
    local place=d.shot(f).set
    if place=="mirror" then return glass.frame(m,f) end
    if place=="sky" then return race.starter(m,f) end
    if place=="track" then return race.runners(m,f) end
    local t=r.before(f)
    gear.draw(m,t,t>=1661)
    dog.draw(m,f,(f>=r.win and f-r.win+274 or t-1248))
    if f>=r.win then race.belt(m,f) end
    if d.shot(f).id=="stay" then race.track(m,true) end
end
function set.extra(f)
    if d.shot(f).id=="marks" then return race.shade() end
    return array{}
end
return set
