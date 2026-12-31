local d=require("house.drawing")
local r=require("rites")
local set={light={cool={.66,.68,.745},warm={.65,.48,.30},sun={-.55,.63,.56},haze={.896,.703,.58,.73},far={2.9,12},sky={.96,.736,.527},car={1,1,1},street=0},pose=r.pose,details=r.details}
local b=require("brass")
local yard=require("memorial")
set.sets={cemetery=yard.fixed}
function set.maps()
    return {label=b.map(),union=yard.flag()}
end
function set.moving(m,f)
    yard.wind(m,f)
    local o,R=r.pump(f)
    m:at(o,R,function() b.draw(m,f) end)
    require("volley").draw(m,f)
end
set.paint="sunset.glsl"
function set.values(f)
    local o,R=r.pistol(f)
    local _,light=r.fire(f)
    return {pump=(r.pump(f)),volley=light,flare=o+R*r.muzzle}
end
return set
