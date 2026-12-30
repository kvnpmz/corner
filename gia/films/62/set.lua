local d = require("house.drawing")
local street = require("street")
local prop = require("things")
local crowd = require("crowd")
local b = require("blocking")

local set = {
    paint="night.glsl", street=true, sets={street=street.build}, pose=b.pose,
    props={switch=prop.switch},
    light={
        cool={1,1,1}, warm={0,0,0}, sun={0,1,0}, haze={.045,.058,.125,0}, far={20,60},
        sky={.040,.052,.118}, car={1,.96,1}, street=0
    }
}

function set.maps()
    local maps = {}
    street.maps(maps)
    prop.maps(maps)
    return maps
end

function set.car(f)
    return b.car(f)
end

function set.values(f)
    return b.light(f)
end

function set.details(key,m,p)
    b.wear(key,m,p)
end

function set.moving(m,f)
    b.draw(m,f)
end

return set
