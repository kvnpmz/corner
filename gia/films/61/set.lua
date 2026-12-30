local d = require("house.drawing")
local L = require("lookout")
local b = require("blocking")
local prop = require("things")

local dusk = {
    cool={.52,.58,.76}, warm={.46,.36,.34}, sun={-.32,.46,.83},
    haze={.33,.39,.55,.55}, far={6,46}, sky={.34,.40,.56}, car={.92,.90,1.04}, street=0
}
local set = {
    paint="dusk.glsl",
    sets={dusk=L.build,night=L.night,sky=L.above},
    light={
        dusk=dusk, sky=dusk,
        night={
            cool={.30,.355,.60}, warm={.22,.25,.36}, sun={-.45,.72,.52},
            haze={.055,.08,.18,.62}, far={5,34}, sky={.05,.075,.17}, car={.60,.62,.90}, street=0
        }
    }
}

function set.maps()
    local maps = {}
    L.maps(maps)
    prop.maps(maps)
    return maps
end

function set.car(f)
    if d.shot(f).set=="sky" then return end
    return {pos=L.CAR,controls={},omit={"glass_R"},glass=.84}
end

function set.values(f)
    return b.values(f)
end

function set.pose(k,f)
    return b.pose(k,f)
end

function set.details(k,m,p)
    b.details(k,m,p)
end

function set.moving(m,f)
    b.moving(m,f)
end

return set
