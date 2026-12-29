local d = require("house.drawing")
local lights = require("house.lights")
local street = require("house.street")
local office = require("office")
local agency = require("agency")

local function day(sky)
    local light = {}
    for name,value in pairs(lights.day) do light[name] = value end
    light.sky = sky
    return light
end

local set = {
    paint="office.glsl", plain=false, props_first=true, shadows=false,
    sets={agency=agency.draw,office=office.draw},
    props={paper=office.paper},
    car={agency={glass=.84}},
    light={agency=day({.55,.71,.89}),office=day({.21,.24,.35})}
}

function set.maps()
    local maps = {schedule=office.schedule()}
    street.textures(maps,"SPECIAL AGENTS")
    return maps
end

function set.details(key,m,p)
    if key == "M" then m:earpiece(p) end
end

function set.move(m,f)
    if d.shot(f).set == "agency" then agency.streetlife(m,f) end
end

--- Move the cast shadows with the sheet and the two right hands.
function set.values(f)
    local shot = d.shot(f)
    if shot.set == "agency" then return {} end
    local values = {page=prop_at("paper",f),marvHand={-.32,.80,.176},gusHand={.32,.80,-.176}}
    for _,key in ipairs(shot.visible) do
        local p = d.pose(key,f)
        values[key == "M" and "marvHand" or "gusHand"] = .56*p.P["wrist.R"] + .44*p.P["finger2-2.R"]
    end
    return values
end

return set
