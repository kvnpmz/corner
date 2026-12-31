local d=require("house.drawing")
local o=require("office")
local p=require("procession")
local set={paint="noon.glsl",maps=require("stationery").maps,street=true,
    sets={room=o.room,clock=o.clock,mail=o.monitor,pay=p.pay,fraud=p.fraud,lift=p.lift,watch=p.watch,street=p.street,steps=require("flight").set,exit=p.exit,shade=o.room},
    light={cool={.615,.604,.675},warm={.641,.482,.327},sun={-.45,.65,.6},haze={.83,.67,.5,.52},far={3.74,14},sky={.67,.79,.88},car={1,1,1},street=0}
}
local motions={
    room=o.shade,shade=o.shade,steps=require("flight").move,clock=o.hands,mail=function(m,f,sh) o.mail(m,f,sh.id=="invitation") end,
    pay=p.move,fraud=p.move,lift=p.move,street=p.move,watch=p.move
}
function set.moving(m,f)
    local sh=d.shot(f)
    local draw=motions[sh.set]
    if draw and sh.id~="gone" and (sh.set~="room" or f>=1640) then draw(m,f,sh) end
end
function set.values(f)
    local a=d.shot(f).set
    return {office=(a=="room" or a=="shade") and 1 or 0,outside=a=="street" and 1 or 0,ping=ease(f,1251,1255)*(1-ease(f,1300,1325))}
end
return set
