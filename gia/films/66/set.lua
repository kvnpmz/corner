local d=require("house.drawing")
local flat=require("flat")
local t=require("threshold")
local v=require("things")
local final=require("promise")
local b=require("acting66")
local berlin=require("berlin")
b.berlin=berlin
local function back(m)
    m:box({0,0,-.29},{4,4,.08},"663825","elm",1.5)
end
local warm={cool={.63,.61,.69},warm={.62,.41,.29},sun={-.4,.82,.52},haze={.88,.55,.36,.57},far={2.2,8},sky={.52,.42,.56},car={1,1,1},street=0}
local set={paint="sill.glsl",
    sets={flat=flat.build,ground=t.floor,calendar=back,insert=back,lap=back,car=berlin.city,van=berlin.van},
    light=warm,car={car={pos=O,rot=ry(0),controls={},omit={"glass_L","glass_R"}}},maps=require("paper").maps,pose=b.pose,details=b.details
}
function set.moving(m,f)
    local shot=d.shot(f)
    local place=shot.set
    if place=="flat" then
        flat.door(m,f)
        if b.props then b.props(m,f) end
    elseif place=="ground" then
        flat.door(m,f)
        t.draw(m,f)
    elseif place=="car" or place=="van" then berlin.moving(m,f)
    elseif place=="calendar" then flat.leaf(m,f)
    elseif place=="insert" then flat.time(m,f)
    elseif place=="lap" then
        if shot.id=="tomorrow" then final.final(m,f) else final.exchange(m,f) end
    end
end
function set.values(f)
    local place=d.shot(f).set
    local flash=({[1213]=.69,[1214]=.73,[1215]=.49,[1216]=.295,[1217]=.125,[1218]=.037})[f]
    return {warning=t.warning(f),hall=(place=="flat" or place=="ground") and 1 or 0,bang=flash or 0,leaf=place=="calendar" and 1 or 0}
end
function set.extra(f)
    if d.shot(f).set=="ground" then
        local a=t.foot(f)
        return {d.shadow({a.x-.058,0,a.z},{.204,.116},.64),d.shadow({-.29,0,-.014},{.183,.11},.55),d.shadow({-.422,0,.28},{.199,.11},.57),d.shadow({.38,0,-.173},{.177,.113},.54)}
    end
    return array{}
end
return set
