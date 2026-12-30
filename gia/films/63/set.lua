local b = require("blocking")
local night = require("night")
local prop = require("things")
local room = require("room")

local set = {
    paint="light.glsl", sets={room=room.build,desk=night.study,drive=night.drive,dawn=night.drive},
    light={
        room={cool={.66,.62,.60},warm={.42,.36,.26},sun={.35,.50,.90},haze={.95,.82,.60,.10},far={6,14},sky={.80,.72,.58},car={1,1,1},street=0},
        desk={cool={.26,.25,.36},warm={.44,.34,.22},sun={0,.90,.30},haze={.05,.04,.09,.55},far={2.4,6},sky={.03,.03,.07},car={1,1,1},street=0},
        drive={cool={.40,.41,.64},warm={.54,.42,.30},sun={.55,.62,.60},haze={.09,.11,.26,.72},far={5,40},sky={.03,.05,.145},car={.88,.74,1.0},street=0},
        dawn={cool={.62,.60,.60},warm={.62,.50,.32},sun={-.62,.42,.66},haze={.98,.82,.60,.45},far={6,34},sky={.95,.80,.56},car={1,.95,.92},street=0}
    },
    pose=b.pose, details=b.details, moving=b.moving, values=b.values, car=b.car
}

function set.maps()
    local maps = {}
    prop.maps(maps)
    room.maps(maps)
    night.maps(maps)
    return maps
end

return set
