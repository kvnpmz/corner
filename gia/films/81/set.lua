local d=require("house.drawing")
local shop=require("shop")
local mobile=require("mobile")
local lane=require("range")
local action=require("business81")
local shoplight={cool={.635,.592,.633},warm={.595,.45,.323},sun={-.51,.75,.57},haze={.44,.43,.435,.32},far={1.9,5},sky={.76,.656,.539},car={1,1,1},street=0}
local sunlight={cool={.603,.569,.665},warm={.73,.47,.305},sun={-.67,.6,.526},haze={.963,.664,.49,.62},far={2.36,12},sky={.96,.734,.467},car={1,1,1},street=0}
local set={
    sets={shop=shop.build,range=lane.build,street=require("block").street},maps=mobile.maps,
    light={shop=shoplight,range="day",street=sunlight},
    car={street={pos={.465,0,-1.46},rot=ry(-73),controls={},omit={"glass_R","glass_L"}}},
    pose=action.pose,details=action.details
}
function set.moving(m,f)
    local shot=d.shot(f)
    if shot.set=="range" then lane.draw(m,f) else action.draw(m,f,shot) end
end
set.paint="enamel.glsl"
function set.values(f)
    return {shop=d.shot(f).set=="shop" and 1 or 0,flash=({[86]=.57,[87]=.47,[88]=.22,[89]=.09})[f] or 0,
        signal=(f>=107 and f<126 or f>=435 and f<450) and 1 or 0}
end
return set
