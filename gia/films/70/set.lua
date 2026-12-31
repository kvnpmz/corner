local d=require("house.drawing")
local b=require("blocking")
local gear=require("gear")
local dog=require("daisy")
local street=require("street")
local glass=require("glass")
local set={sets={lane=street.lane,mirror=glass.street},paint="curb.glsl",pose=b.pose,details=b.details,
light={cool={.69,.674,.743},warm={.63,.41,.22},sun={-.31,.72,.61},haze={.82,.55,.44,.6},far={1.9,15},sky={.82,.65,.58},car={.985,.96,.95},street=0}}
function set.maps()
    local t={}
    gear.maps(t)
    street.maps(t)
    glass.maps(t)
    return t
end
function set.values(f) return {memory=d.shot(f).set=="mirror" and 1 or 0} end
function set.car(f)
    if d.shot(f).set=="mirror" then return nil end
    if f>=1661 then return {pos=O,rot=ry(0),controls={},omit={"shelf"}} end
    return {pos=O,rot=ry(0),controls={door_right=64},omit={"glass_R","glass_L"}}
end
function set.moving(m,f)
    if d.shot(f).set=="mirror" then return glass.frame(m,f) end
    gear.draw(m,f,f>=1661)
    dog.draw(m,f,f-1248)
end
return set
