local d=require("house.drawing")
local a=require("acting")
local h=require("hall")
local s=require("stakes")
local b=require("memory")
local light={cool={.62,.605,.69},warm={.63,.42,.29},sun={-.42,.79,.58},sky={.24,.31,.46},haze={.78,.48,.27,.35},far={2.8,9},car={1,1,1},street=0}
local function moving(m,f)
    local here=d.shot(f).set
    if here=="hall" then s.move(m,f)
    elseif here=="bath" then b.crush(m,f) end
end
local function values(f)
    return {club=d.shot(f).set=="hall" and 1 or 0,bounce=ease(f,608,654)-ease(f,1184,1210)+ease(f,1361,1392)}
end
return {light=light,paint="velvet.glsl",values=values,sets={hall=h.build,bath=b.wall,street=h.road},
    car={street={pos=O,rot=ry(-28),controls={}}},
    maps=require("print").maps,pose=a.pose,moving=moving,details=s.details}
